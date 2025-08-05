import os
import json
import hashlib
import logging
import time
from typing import List, Dict, Tuple

import google.generativeai as genai

# Optional: Integrate langgraph or crewAI in future for multi-step reasoning

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel(model_name="gemini-1.5-flash")

# In-memory cache (swap for Redis/Postgres in production)
_CACHE: Dict[str, List[Dict]] = {}

# Supported languages
SUPPORTED_LANGUAGES = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".java": "java",
    ".go": "go",
    ".cpp": "cpp",
    ".c": "c",
    ".rb": "ruby",
    ".php": "php",
}

# ----------------------------------------------------------------------------
# Utility Functions
# ----------------------------------------------------------------------------
def detect_language(filename: str) -> str:
    for ext, lang in SUPPORTED_LANGUAGES.items():
        if filename.endswith(ext):
            return lang
    return "plaintext"


def _make_cache_key(filename: str, code: str) -> str:
    key = f"{filename}:{hashlib.sha256(code.encode()).hexdigest()}"
    return hashlib.sha256(key.encode()).hexdigest()


def _build_prompt(filename: str, code_snippet: str, language: str) -> str:
    return f"""
You are an expert {language.upper()} code reviewer. Analyze the following code and return a JSON array of issues, each having: type, line, description, suggestion.

Filename: {filename}

```{language}
{code_snippet}
```"""

# ----------------------------------------------------------------------------
# Core Analysis Function
# ----------------------------------------------------------------------------
async def analyze_code_file(filename: str, code: str) -> List[Dict]:
    """
    Analyze a code file using Gemini and return a list of issues.

    - Multi-language support via detect_language
    - Caching by filename+content
    - Retries on failure
    - Structured logging
    """
    cache_key = _make_cache_key(filename, code)
    if cache_key in _CACHE:
        logger.info(f"[CACHE HIT] {filename}")
        return _CACHE[cache_key]

    language = detect_language(filename)
    prompt = _build_prompt(filename, code, language)
    issues: List[Dict] = []

    for attempt in range(3):
        try:
            logger.info(f"[Gemini] Analyzing {filename} (attempt {attempt+1})")
            response = model.generate_content(prompt)
            text = response.text.strip()

            start = text.find('[')
            end = text.rfind(']') + 1
            if start < 0 or end < 0:
                raise ValueError('No JSON array found')

            parsed = json.loads(text[start:end])
            if not isinstance(parsed, list):
                raise ValueError('Parsed JSON is not a list')

            # Attach filename to each issue
            for issue in parsed:
                issue['file'] = filename
            issues = parsed

            _CACHE[cache_key] = issues
            return issues

        except (json.JSONDecodeError, ValueError) as pe:
            logger.warning(f"[ParseError] {filename}: {pe}")
        except Exception as e:
            logger.error(f"[GeminiError] {filename}: {e}")
        time.sleep(2 ** attempt)

    logger.error(f"[FAIL] Exhausted retries for {filename}")
    return []

# ----------------------------------------------------------------------------
# Simplified Agent Implementation
# ----------------------------------------------------------------------------
def analyze_files(filename_code_list: List[Dict[str, str]]) -> List[Dict]:
    """
    Orchestrate analysis for a list of code files.

    Input: list of {{"filename": str, "code": str}}
    Output: aggregated list of issues
    """
    all_issues: List[Dict] = []
    for entry in filename_code_list:
        filename = entry['filename']
        code = entry['code']
        issues = analyze_code_file(filename, code)
        all_issues.extend(issues)
    return all_issues
