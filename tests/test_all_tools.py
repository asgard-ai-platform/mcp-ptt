"""Smoke tests for mcp-ptt tools."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import ptt_tools


def test_boards_latest_smoke(monkeypatch):
    monkeypatch.setattr(
        "tools.ptt_tools.list_latest_posts",
        lambda board, limit, offset: {"board": board, "posts": [{"id": "A1"}]},
    )
    result = ptt_tools.boards_latest("Python", limit=5, offset=0)
    assert result["response"]["board"] == "Python"
    assert len(result["response"]["posts"]) == 1


def test_article_detail_smoke(monkeypatch):
    monkeypatch.setattr(
        "tools.ptt_tools.fetch_article",
        lambda board, aid=None, index=None, include_messages=True: {
            "board": board,
            "article": {"aid": aid, "index": index, "messages_included": include_messages},
        },
    )
    result = ptt_tools.article_detail("Python", aid="1ABCDEF", include_messages=False)
    assert result["response"]["article"]["aid"] == "1ABCDEF"
    assert result["response"]["article"]["messages_included"] is False


def test_search_keyword_smoke(monkeypatch):
    monkeypatch.setattr(
        "tools.ptt_tools.search_latest_by_keyword",
        lambda board, keyword: {
            "board": board,
            "keyword": keyword,
            "newest_index": 100,
            "article": {"title": "PyPtt"},
        },
    )
    result = ptt_tools.search_keyword("Python", "PyPtt")
    assert result["response"]["newest_index"] == 100
