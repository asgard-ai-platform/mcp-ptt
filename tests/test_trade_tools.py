import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

from tools import ptt_tools


def test_article_detail_requires_exactly_one_selector():
    with pytest.raises(ValueError, match="Provide exactly one of aid or index"):
        ptt_tools.article_detail("Python")
    with pytest.raises(ValueError, match="Provide exactly one of aid or index"):
        ptt_tools.article_detail("Python", aid="1ABC", index=1)


def test_boards_latest_validates_board():
    with pytest.raises(ValueError, match="board is required"):
        ptt_tools.boards_latest("   ")


def test_search_keyword_validates_keyword():
    with pytest.raises(ValueError, match="keyword is required"):
        ptt_tools.search_keyword("Python", "   ")


def test_article_detail_by_index(monkeypatch):
    monkeypatch.setattr(
        "tools.ptt_tools.fetch_article",
        lambda board, aid=None, index=None, include_messages=True: {
            "board": board,
            "article": {"index": index, "messages_included": include_messages},
        },
    )
    result = ptt_tools.article_detail("Python", index=88, include_messages=False)
    assert result["response"]["article"]["index"] == 88
    assert result["response"]["article"]["messages_included"] is False
