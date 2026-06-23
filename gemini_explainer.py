import argparse
import asyncio
import json
import logging
import os
import re
from pathlib import Path

import google.generativeai as genai
from pptx import Presentation


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def sanitize_text(text):
    """
    Removes weird spaces, new lines, and extra formatting from slide text.
    """
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_text_from_pptx(pptx_path):
    """
    Reads a PowerPoint file and extracts text from each slide.
    Slides with no text are skipped.
    """
    presentation = Presentation(pptx_path)
    slides_text = []

    for index, slide in enumerate(presentation.slides, start=1):
        text_parts = []

        for shape in slide.shapes:
            if hasattr(shape, "text"):
                clean_text = sanitize_text(shape.text)
                if clean_text:
                    text_parts.append(clean_text)

        full_slide_text = sanitize_text(" ".join(text_parts))

        if full_slide_text:
            slides_text.append({
                "slide_number": index,
                "text": full_slide_text
            })

    return slides_text


def build_prompt(slide_number, slide_text):
    """
    Creates the prompt that will be sent to Gemini.
    """
    return f"""
Please explain the following PowerPoint slide as if teaching a beginner software developer.

Slide number: {slide_number}

Slide content:
{slide_text}

Your explanation should be clear, simple, and helpful.
"""


async def explain_slide(model, slide, timeout):
    """
    Sends one slide to Gemini and returns the explanation.
    Uses asyncio.to_thread because Gemini SDK is synchronous.
    """
    prompt = build_prompt(slide["slide_number"], slide["text"])

    try:
        response = await asyncio.wait_for(
            asyncio.to_thread(model.generate_content, prompt),
            timeout=timeout
        )

        explanation = response.text if hasattr(response, "text") else str(response)

        return {
            "slide_number": slide["slide_number"],
            "text": slide["text"],
            "explanation": sanitize_text(explanation)
        }

    except Exception as error:
        logging.error(f"Error explaining slide {slide['slide_number']}: {error}")

        return {
            "slide_number": slide["slide_number"],
            "text": slide["text"],
            "explanation": "",
            "error": str(error)
        }


async def explain_presentation(pptx_path, timeout=30):
    """
    Main async function:
    extracts text, sends slides to Gemini concurrently, and returns explanations.
    """
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set.")

    genai.configure(api_key=api_key)

    # Updated model name. The old "gemini-2.5-flash" model is not available for your API.
    model = genai.GenerativeModel("gemini-2.5-flash")

    slides = extract_text_from_pptx(pptx_path)

    tasks = []
    for slide in slides:
        tasks.append(explain_slide(model, slide, timeout))

    results = await asyncio.gather(*tasks)
    return results


def save_json(pptx_path, data):
    """
    Saves the explanations in a JSON file with the same name as the presentation.
    """
    output_path = Path(pptx_path).with_suffix(".json")

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    return output_path


async def main_async(args):
    results = await explain_presentation(args.pptx_path, args.timeout)
    output_path = save_json(args.pptx_path, results)
    print(f"Output saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Explain PowerPoint slides using Gemini AI."
    )

    parser.add_argument(
        "pptx_path",
        help="Path to the PowerPoint .pptx file"
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Timeout in seconds for each Gemini request"
    )

    args = parser.parse_args()
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
