import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from connectors import web_client


def test_list_latest_posts_parses_entries(monkeypatch):
    board_html = """
    <html><body>
      <div class="btn-group-paging">
        <a>最舊</a><a href="/bbs/Python/index999.html">‹ 上頁</a><a>下頁 ›</a>
      </div>
      <div class="r-ent">
        <div class="nrec">10</div>
        <div class="title"><a href="/bbs/Python/M.1.AAA.html">[公告] Hello</a></div>
        <div class="meta"><div class="author">alice</div><div class="date"> 4/13</div></div>
      </div>
    </body></html>
    """

    monkeypatch.setattr(
        web_client.requests,
        "get",
        lambda *args, **kwargs: SimpleNamespace(
            text=board_html,
            raise_for_status=lambda: None,
        ),
    )

    result = web_client.list_latest_posts("Python", limit=1, offset=0)
    assert result["source"] == "web"
    assert result["posts"][0]["article_id"] == "M.1.AAA"
    assert result["posts"][0]["author"] == "alice"


def test_search_latest_by_keyword_when_empty(monkeypatch):
    empty_html = "<html><body><div>No results</div></body></html>"
    monkeypatch.setattr(
        web_client.requests,
        "get",
        lambda *args, **kwargs: SimpleNamespace(
            text=empty_html,
            raise_for_status=lambda: None,
        ),
    )

    with pytest.raises(RuntimeError, match="No article matched keyword"):
        web_client.search_latest_by_keyword("Python", "not-found")


def test_fetch_article_rejects_index_for_web():
    with pytest.raises(ValueError, match="supports aid only"):
        web_client.fetch_article("Python", index=123)


def test_fetch_article_includes_push_messages(monkeypatch):
    article_html = """
    <html><body>
      <div id="main-content">
        <div class="article-metaline">
          <span class="article-meta-tag">作者</span>
          <span class="article-meta-value">alice</span>
        </div>
        <div class="article-metaline">
          <span class="article-meta-tag">標題</span>
          <span class="article-meta-value">[測試] title</span>
        </div>
        <div class="article-metaline">
          <span class="article-meta-tag">時間</span>
          <span class="article-meta-value">Mon Apr 14 00:00:00 2026</span>
        </div>
        內文一
        <div class="push">
          <span class="push-tag">推 </span>
          <span class="push-userid">bob</span>
          <span class="push-content">: 好文</span>
          <span class="push-ipdatetime">04/14 00:01</span>
        </div>
      </div>
    </body></html>
    """
    monkeypatch.setattr(
        web_client.requests,
        "get",
        lambda *args, **kwargs: SimpleNamespace(
            text=article_html,
            raise_for_status=lambda: None,
        ),
    )

    result = web_client.fetch_article("Python", aid="M.1.AAA", include_messages=True)
    assert result["article"]["message_count"]["all"] == 1
    assert result["article"]["messages"][0]["push_userid"] == "bob"


def test_fetch_article_excludes_messages_when_disabled(monkeypatch):
    article_html = """
    <html><body>
      <div id="main-content">
        <div class="article-metaline">
          <span class="article-meta-tag">作者</span>
          <span class="article-meta-value">alice</span>
        </div>
        <div class="article-metaline">
          <span class="article-meta-tag">標題</span>
          <span class="article-meta-value">[測試] title</span>
        </div>
        <div class="article-metaline">
          <span class="article-meta-tag">時間</span>
          <span class="article-meta-value">Mon Apr 14 00:00:00 2026</span>
        </div>
        內文二
      </div>
    </body></html>
    """
    monkeypatch.setattr(
        web_client.requests,
        "get",
        lambda *args, **kwargs: SimpleNamespace(
            text=article_html,
            raise_for_status=lambda: None,
        ),
    )

    result = web_client.fetch_article("Python", aid="M.1.BBB", include_messages=False)
    assert "messages" not in result["article"]
    assert "message_count" not in result["article"]
