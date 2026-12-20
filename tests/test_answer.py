from src.generation import answer as ans


def test_declines_when_nothing_retrieved(monkeypatch):
    monkeypatch.setattr(ans, "search", lambda q: [])
    out = ans.answer_question("anything")
    assert out["declined"] is True
    assert out["sources"] == []


def test_declines_below_min_score(monkeypatch):
    monkeypatch.setattr(ans, "search", lambda q: [
        {"score": 0.1, "source_type": "docs", "title": "t", "url": "u", "text": "x"}
    ])
    monkeypatch.setattr(ans.settings, "min_score", 0.5)
    assert ans.answer_question("anything")["declined"] is True