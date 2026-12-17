from app import tools


class FakeSearch:
    def __init__(self, hits=None, fail=False):
        self.hits, self.fail = hits, fail

    def text(self, query, max_results=5):
        if self.fail:
            raise RuntimeError("network down")
        return self.hits


def test_search_formats_results(monkeypatch):
    hits = [{"title": "T", "href": "https://x.test", "body": "B"}]
    monkeypatch.setattr(tools, "DDGS", lambda: FakeSearch(hits))
    assert "https://x.test" in tools.search("q")


def test_search_failure_is_handled(monkeypatch):
    monkeypatch.setattr(tools, "DDGS", lambda: FakeSearch(fail=True))
    assert "unavailable" in tools.search("q")


def test_search_no_results(monkeypatch):
    monkeypatch.setattr(tools, "DDGS", lambda: FakeSearch([]))
    assert tools.search("q") == "No results found."
