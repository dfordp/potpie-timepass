import os
import json
from typing import List, Dict
import google.generativeai as genai

# Load API key from environment
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Use Gemini Pro (text-only model)
model = genai.GenerativeModel("gemini-pro")


def analyze_code_file(filename: str, code: str) -> List[Dict]:
    """
    Analyze a code file using Gemini and return a list of issues.
    """
    prompt = f"""
    You are an expert code reviewer. Analyze this code and return JSON in the format:
    [
      {{
        "type": "bug" | "style" | "performance" | "security",
        "line": <line_number>,
        "description": "Explanation of issue",
        "suggestion": "Suggested fix"
      }}
    ]

    File: {filename}

    Code:
    ```python
    {code}
    ```
    """

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Try extracting valid JSON
        json_start = text.find("[")
        json_end = text.rfind("]") + 1

        if json_start == -1 or json_end == -1:
            return []

        return json.loads(text[json_start:json_end])

    except Exception as e:
        print("Gemini analysis failed:", e)
        return []
