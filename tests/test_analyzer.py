import pytest
from unittest.mock import patch
from app.ai_agent import analyze_code_file
from app.tasks import analyze_pr_task


@pytest.fixture
def dummy_code():
    return """
    import os  # unused
    def add(a, b):
        return a + b
    """


def test_analyze_code_file_detects_issues(dummy_code):
    with patch("app.gemini.model.generate_content") as mock_generate:
        mock_generate.return_value.text = """
        [
          {
            "type": "style",
            "line": 1,
            "description": "Unused import",
            "suggestion": "Remove unused import"
          }
        ]
        """
        results = analyze_code_file("test.py", dummy_code)
        assert isinstance(results, list)
        assert len(results) == 1
        assert results[0]["type"] == "style"
        assert results[0]["line"] == 1


def test_analyze_code_file_no_issues():
    with patch("app.gemini.model.generate_content") as mock_generate:
        mock_generate.return_value.text = "[]"
        results = analyze_code_file("clean.py", "def foo(): return 42")
        assert results == []


def test_analyze_pr_with_gemini_schema():
    dummy_changed_files = ["foo.py", "bar.py"]
    dummy_code_map = {
        "foo.py": "def a(): return 1",
        "bar.py": "def b(): return 2"
    }

    with patch("app.github_utils.get_changed_files", return_value=dummy_changed_files), \
         patch("app.github_utils.get_file_content", side_effect=lambda repo, f, pr, token: dummy_code_map[f]), \
         patch("app.gemini.analyze_code_file") as mock_analyze:

        mock_analyze.side_effect = lambda f, c: [
            {
                "type": "bug",
                "line": 1,
                "description": f"Dummy bug in {f}",
                "suggestion": "Fix it"
            }
        ]

        result = analyze_pr_task("https://github.com/example/repo", 123, "ghp_dummy")

        assert "summary" in result
        assert result["summary"] == "Gemini-powered code review completed."
        assert isinstance(result["issues"], list)
        assert all("file" in i and "type" in i and "line" in i for i in result["issues"])
