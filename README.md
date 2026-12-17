# 📰 NewsDesk AI: Research and Content Creation Crew

![CI](https://github.com/sumairanooruddin786-droid/research-content-crew/actions/workflows/ci.yml/badge.svg)

An AI content platform built with **CrewAI**. Enter a topic such as *Impact of Artificial Intelligence in Healthcare* and five agents research it, plan, write, fact-check and optimise an article. GitHub Actions tests every code update.

## 👥 The Crew
| # | Agent | Job |
|---|---|---|
| 1 | Research Agent | Searches the web and collects findings with sources |
| 2 | Content Strategist | Audience and article outline |
| 3 | Content Writer | Writes the structured article |
| 4 | Editor and Fact-Checker | Improves clarity, checks claims against research and web search |
| 5 | SEO Agent | SEO title, meta description, keywords, headings |

```mermaid
flowchart LR
    T[Topic] --> R[Research] --> S[Strategist] --> W[Writer] --> E[Editor and Fact-Checker] --> O[SEO] --> F[Final Report]
    R -. web search .-> W3((Web))
    E -. web search .-> W3
```

## 🔄 CI/CD
`.github/workflows/ci.yml` runs on every push and pull request: it installs dependencies and runs all tests. A change is merged only when the pipeline is green. The tests need no API key and no internet.

## ✨ Features
CrewAI sequential process, free web search (no key), live progress per agent, final report with copy and download, input validation, error handling, one crew run at a time.

## 🚀 Setup
    git clone https://github.com/YOUR_USERNAME/research-content-crew.git
    cd research-content-crew
    python -m venv venv
    venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env         # Mac/Linux: cp, then add your Groq key
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000. A full run takes a few minutes.

## 🧪 Tests
    pytest -v

## 📁 Structure
    app/crew.py     agents, tasks, report
    app/tools.py    web search tool
    app/main.py     FastAPI streaming API
    frontend/       HTML, CSS, JavaScript
    tests/          pytest tests
    .github/workflows/ci.yml

## ⚠️ Limitations
Articles are AI-written. Web search can fail or return weak sources, so verify important facts. The Groq free tier can rate-limit long runs.

## 👩‍💻 Author
Sumaira Noor
