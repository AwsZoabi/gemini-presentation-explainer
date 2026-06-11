import json
import subprocess
import sys
from pathlib import Path

from pptx import Presentation


def create_demo_pptx(path):
    presentation = Presentation()

    slide_layout = presentation.slide_layouts[1]
    slide = presentation.slides.add_slide(slide_layout)

    slide.shapes.title.text = "Introduction to Recursion"
    slide.placeholders[1].text = "A recursive function is a function that calls itself."

    presentation.save(path)


def test_output_json_is_created(monkeypatch, tmp_path):
    demo_path = tmp_path / "demo.pptx"
    output_path = tmp_path / "demo.json"

    create_demo_pptx(demo_path)

    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")

    import gemini_explainer

    async def fake_explain_presentation(pptx_path, timeout=30):
        return [
            {
                "slide_number": 1,
                "text": "Introduction to Recursion",
                "explanation": "This slide explains recursion."
            }
        ]

    monkeypatch.setattr(
        gemini_explainer,
        "explain_presentation",
        fake_explain_presentation
    )

    results = gemini_explainer.asyncio.run(
        gemini_explainer.explain_presentation(str(demo_path))
    )

    gemini_explainer.save_json(str(demo_path), results)

    assert output_path.exists()

    with open(output_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert isinstance(data, list)
    assert data[0]["slide_number"] == 1