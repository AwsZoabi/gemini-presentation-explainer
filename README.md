# The Gemini-Explainer Project

## Introduction

Learning Software Development is hard. Especially when you can't understand the lecturer's presentations. Wouldn't it be nice to have someone explain them for you?

You are going to implement a Python script that explains PowerPoint presentations using Google's **Gemini** AI model. The script will take a `.pptx` file as input, extract the text from each slide, send it to Gemini, and save the explanations in a structured output  JSON file.

Cool, right?

---

## Requirements

### Flow of Operation

Your script should do the following:

1. Take the path of a `.pptx` file.
2. [Parse the presentation](#parsing-powerpoint-files) to extract the text.
3. For each slide:
    1. Extract all text from all text boxes.
    2. Construct a prompt suitable for Gemini.
    3. Send the prompt to the [Gemini API](#integration-with-gemini).
    4. Parse the AI’s reply.
4. Collect all explanations in a list.
5. Save the list in a `.json` file with the same name as the presentation.

---

### Asynchronous Execution

Since API calls are slow, sending them one-by-one would be inefficient. Use asynchronous execution with `asyncio` to send multiple prompts concurrently.

> Tip: [Here](https://realpython.com/async-io-python/) is a good guide to get started.

---

### Extra Specifications

- Skip slides that contain no text.
- Sanitize weird whitespace and formatting.
- Output file should have the same base name as the presentation but with a `.json` extension.
- Include a basic "system test" using `pytest` that:
    - Runs the script with a demo `.pptx` file (include this file in your repo).
    - Verifies the output JSON is created (use relative paths).

---

### Bonus Requirements

- Add a request timeout.
- Use `argparse` python package to build a simple [CLI](https://www.w3schools.com/whatis/whatis_cli.asp). Notice, CLI is not GUI - it's a command line interface. 
- Catch and log errors per slide without crashing the full run.

---

## Parsing PowerPoint Files

Use [`python-pptx`](https://pypi.org/project/python-pptx/) to extract text from `.pptx` files.

> Note: The documentation is a bit verbose—focus only on how to get the text from shapes in each slide.

---

## Integration with Gemini

### Setting Up the Gemini API

To use Gemini Pro:

1. Create a free account on [Google AI Studio](https://makersuite.google.com/).
2. Enable the **Gemini API** in a Google Cloud project.
3. Create an API key under **Credentials**.
4. Set it in your environment using:

```bash
export GEMINI_API_KEY="your-api-key"
```

> **Never** hardcode the API key in your script.

---

### Making Requests

You’ll need to install the `google-generativeai` package:

```bash
pip install google-generativeai
```

Use the official Gemini Python SDK. Example usage:

```python
import google.generativeai as genai

genai.configure(api_key="your-key")

model = genai.GenerativeModel('gemini-pro')
response = model.generate_content("Explain this concept...")
```

Remember to use this package in an asynchronous behavior.

---

### Prompt Design

Ask yourself:

- What exactly do I want the AI to do?
- What context does it need?
- How can I guide the tone or depth of the explanation?

Example prompt format:

```text
Please explain the following slide as if teaching a beginner software developer:

"Slide Title: Introduction to Recursion

Content:
A function that calls itself.
Base case and recursive case."
```

---

### API Limits

Most of the LLM's API's have different kinds of rate limits that vary according to the amount you pay and the duration of using the service.  

- Gemini is offering a free tier - search for its limitations. 
- Be mindful of your quota and handle throttling (429 errors) gracefully.

---

## Grading

You’ll be graded based on:

- **Functionality** (meeting all required specs).
- **Code quality**:
    - Clear structure and function names
    - No duplication
    - Good modular design
    - Proper documentation
- **Git hygiene**:
    - Descriptive commits
    - Logical branches
    - Clean `.gitignore`
- **Bonus features**: CLI, error handling, timeout, etc.

---

## Some Extra Tips

- Before coding:
    - Outline the architecture.
    - Identify key modules and functions.
    - Break down features into branches.
- While coding:
    - Group related changes into single commits.
    - Refactor repeated logic into helper functions.
- Before submitting:
    - Do a self-review.
    - Test edge cases.

---

## Good Luck!

May your tests pass and your JSONs be valid!

![Hunger Games](https://img.memegenerator.net/instances/47706789.jpg)
