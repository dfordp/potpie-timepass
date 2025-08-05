# Autonomous Code Review Agent

An asynchronous AI-powered system to analyze GitHub pull requests and provide structured code review feedback. Built with FastAPI, Celery, Redis, and Gemini (Google’s LLM).

---

## Project Setup Instructions

### Prerequisites

* Python 3.10+
* Docker & Docker Compose (recommended)
* GitHub personal access token (for API access)
* Google Gemini API key

### Steps

1. **Clone the repository:**

   ```bash
   git clone https://github.com/dfordp/potpie-timepass.git
   cd autocode-reviewer
   ```

2. **Create a `.env` file** (see `.env.example`):

   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   GITHUB_TOKEN=your_github_personal_access_token
   REDIS_URL=redis://redis:6379/0
   ```

3. **Install dependencies:**

   Using Docker Compose (recommended):

   ```bash
   docker-compose up --build
   ```

   Or manually:

   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   celery -A app.celery_app.celery_app worker --loglevel=info
   redis-server
   ```

4. **Run tests:**

   ```bash
   pytest
   ```

---

## API Documentation

### 1. Analyze a Pull Request

`POST /analyze-pr`

**Request JSON:**

```json
{
  "repo_url": "https://github.com/user/repo",
  "pr_number": 123,
  "github_token": "optional_github_token"
}
```

* `repo_url` (string): GitHub repository URL
* `pr_number` (int): Pull request number
* `github_token` (string, optional): GitHub token for private repos or higher rate limits

**Response:**

```json
{
  "task_id": "uuid-task-id"
}
```

---

### 2. Check Task Status

`GET /status/{task_id}`

**Response:**

```json
{
  "task_id": "uuid-task-id",
  "status": "PENDING|STARTED|SUCCESS|FAILURE"
}
```

---

### 3. Get Task Results

`GET /results/{task_id}`

* If complete, returns structured code review:

```json
{
  "summary": "Code review completed.",
  "issues": [
    {
      "file": "filename.py",
      "line": 42,
      "type": "style|bug|performance|security",
      "description": "Issue description",
      "suggestion": "Fix suggestion"
    }
  ]
}
```

* If task is still running, returns HTTP 202 Accepted

---

## Design Decisions

* **FastAPI** chosen for its speed, async support, and easy API definition
* **Celery + Redis** for robust asynchronous task management and scaling
* **Gemini Pro** used as the AI LLM for code analysis to leverage advanced code understanding capabilities
* Tasks are idempotent and stateless to improve reliability
* Results cached in Redis for quick retrieval
* Modular design: GitHub API utilities, Celery tasks, AI agent logic separated for maintainability
* Logging at each step for observability and debugging

---

## Future Improvements

* Implement **GitHub webhook** support for automated PR triggers
* Implement **rate limiting** and **authentication** on the API endpoints
* Add **frontend UI** or Slack integration for developer-friendly notifications
* Containerize with improved **Kubernetes** deployment manifests

---

## Requirements

* `requirements.txt` contains all Python dependencies
* Example file: `.env.example` (see below)

---

## `.env.example`

```env
GEMINI_API_KEY=your_google_gemini_api_key
GITHUB_TOKEN=your_github_personal_access_token
REDIS_URL=redis://redis:6379/0
```
