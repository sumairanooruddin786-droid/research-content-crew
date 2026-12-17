import json

from fastapi.testclient import TestClient

from app import main
from app.crew import assemble_report, build_crew

client = TestClient(main.app)


def test_home_page():
    assert client.get("/").status_code == 200
    assert client.get("/style.css").status_code == 200


def test_rejects_bad_topic():
    assert client.post("/api/run", json={"topic": "ab"}).status_code == 422
    assert client.post("/api/run", json={}).status_code == 422


def test_missing_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    res = client.post("/api/run", json={"topic": "AI in healthcare"})
    assert res.status_code == 500 and "GROQ_API_KEY" in res.json()["error"]


def test_streams_events(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")
    monkeypatch.setattr(main, "stream_run", lambda topic: iter(
        [{"agent": "research", "label": "Research Agent", "text": "notes"}, {"report": "# done"}]))
    res = client.post("/api/run", json={"topic": "AI in healthcare"})
    lines = [json.loads(line) for line in res.text.splitlines()]
    assert lines[0]["agent"] == "research" and lines[1]["report"] == "# done"
    assert main.busy.acquire(blocking=False)  # lock was released
    main.busy.release()


def test_crew_has_five_agents_and_tasks(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")
    crew, tasks = build_crew()
    assert len(crew.agents) == 5 and len(tasks) == 5
    assert [a.role for a in crew.agents][0] == "Research Agent"


def test_report_assembly():
    report = assemble_report("Topic", {"editor": "Article", "seo": "Title", "research": "R",
                                       "strategy": "S"})
    assert report.startswith("# Topic") and "## SEO" in report and "Article" in report


def test_rate_limit_message(monkeypatch):
    from app import crew

    def boom(self):
        raise RuntimeError("Error code: 413 rate_limit_exceeded")

    monkeypatch.setenv("GROQ_API_KEY", "test")
    monkeypatch.setattr(crew.Crew, "kickoff", lambda self, inputs=None: boom(self))
    events = list(crew.stream_run("AI in healthcare"))
    assert "free token limit" in events[-1]["error"]


def test_tasks_use_small_context(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")
    _, tasks = build_crew()
    assert len(tasks[4].context) == 1 and len(tasks[0].context) == 0