"""PTT web connector for no-login read-only operations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

from config.settings import (
    PTT_BOARD_POST_LIMIT_MAX,
    PTT_HTTP_TIMEOUT_SECONDS,
    PTT_RETRY_BACKOFF_SECONDS,
    PTT_RETRY_COUNT,
)

PTT_WEB_BASE_URL = "https://www.ptt.cc"
OVER18_COOKIE = {"over18": "1"}
DEFAULT_HEADERS = {"User-Agent": "mcp-ptt-web-connector/0.1"}


@dataclass(frozen=True)
class BoardEntry:
    article_id: str | None
    author: str
    date: str
    href: str | None
    nrec: str
    title: str


def list_latest_posts(board: str, limit: int, offset: int) -> dict[str, Any]:
    """Fetch latest board posts from PTT web board pages."""
    safe_limit = max(1, min(limit, PTT_BOARD_POST_LIMIT_MAX))
    safe_offset = max(0, offset)
    target = safe_offset + safe_limit
    entries: list[BoardEntry] = []
    next_path = f"/bbs/{board}/index.html"

    while next_path and len(entries) < target:
        soup = _get_soup(f"{PTT_WEB_BASE_URL}{next_path}")
        entries.extend(_parse_board_entries(soup))
        next_path = _parse_prev_link(soup)

    selected = entries[safe_offset : safe_offset + safe_limit]
    return {
        "board": board,
        "posts": [
            {
                "article_id": item.article_id,
                "author": item.author,
                "date": item.date,
                "href": item.href,
                "nrec": item.nrec,
                "title": item.title,
            }
            for item in selected
        ],
        "source": "web",
    }


def fetch_article(
    board: str,
    *,
    aid: str | None = None,
    index: int | None = None,
    include_messages: bool = True,
) -> dict[str, Any]:
    """Fetch one article by aid from PTT web pages."""
    if aid is None and index is None:
        raise ValueError("Provide one of aid or index")
    if aid is not None and index is not None:
        raise ValueError("Provide only one of aid or index")
    if index is not None:
        raise ValueError("web connector supports aid only for article_detail")

    soup = _get_soup(f"{PTT_WEB_BASE_URL}/bbs/{board}/{aid}.html")
    main_content = soup.find(id="main-content")
    if main_content is None:
        raise RuntimeError("Article page missing main-content")

    author, title, date = _parse_article_meta(main_content)

    push_nodes = list(main_content.select("div.push"))
    messages, message_count = _parse_push_messages(push_nodes)

    # remove meta/push blocks before assembling content
    for node in main_content.select("div.article-metaline"):
        node.extract()
    for node in main_content.select("div.article-metaline-right"):
        node.extract()
    for node in push_nodes:
        node.extract()

    text_parts = [chunk.strip() for chunk in main_content.stripped_strings if chunk.strip()]
    content = "\n".join(text_parts)
    article: dict[str, Any] = {
        "aid": aid,
        "author": author,
        "content": content,
        "date": date,
        "title": title,
        "url": f"{PTT_WEB_BASE_URL}/bbs/{board}/{aid}.html",
    }
    if include_messages:
        article["message_count"] = message_count
        article["messages"] = messages

    return {
        "board": board,
        "article": article,
        "source": "web",
    }


def search_latest_by_keyword(board: str, keyword: str) -> dict[str, Any]:
    """Search latest matching article title and fetch article detail."""
    search_url = f"{PTT_WEB_BASE_URL}/bbs/{board}/search?q={quote(keyword)}"
    soup = _get_soup(search_url)
    entries = _parse_board_entries(soup)
    candidate = next((item for item in entries if item.article_id), None)
    if candidate is None or candidate.article_id is None:
        raise RuntimeError(f"No article matched keyword '{keyword}' on board '{board}'")

    detail = fetch_article(board, aid=candidate.article_id, include_messages=False)
    return {
        "board": board,
        "keyword": keyword,
        "newest_index": None,
        "article": detail["article"],
        "source": "web",
    }


def _get_soup(url: str) -> BeautifulSoup:
    retries = max(0, PTT_RETRY_COUNT)
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            response = requests.get(
                url,
                cookies=OVER18_COOKIE,
                headers=DEFAULT_HEADERS,
                timeout=PTT_HTTP_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as exc:
            last_error = exc
            if attempt >= retries:
                break
            import time

            time.sleep(PTT_RETRY_BACKOFF_SECONDS * (attempt + 1))

    raise RuntimeError(f"PTT web request failed after retries: {last_error}")


def _parse_prev_link(soup: BeautifulSoup) -> str | None:
    links = soup.select("div.btn-group-paging a")
    if len(links) < 2:
        return None
    return links[1].get("href")


def _parse_board_entries(soup: BeautifulSoup) -> list[BoardEntry]:
    entries: list[BoardEntry] = []
    for row in soup.select("div.r-ent"):
        anchor = row.select_one("div.title a")
        href = anchor.get("href") if anchor else None
        article_id = None
        if href and href.endswith(".html"):
            article_id = href.rsplit("/", 1)[-1].replace(".html", "")
        entries.append(
            BoardEntry(
                article_id=article_id,
                author=_safe_text(row.select_one("div.author")),
                date=_safe_text(row.select_one("div.date")),
                href=href,
                nrec=_safe_text(row.select_one("div.nrec")),
                title=_safe_text(anchor) if anchor else _safe_text(row.select_one("div.title")),
            )
        )
    return entries


def _safe_text(node: Any) -> str:
    if node is None:
        return ""
    return node.get_text(strip=True)


def _parse_article_meta(main_content: BeautifulSoup) -> tuple[str, str, str]:
    author = ""
    title = ""
    date = ""
    for meta in main_content.select("div.article-metaline"):
        tag_node = meta.select_one("span.article-meta-tag")
        value_node = meta.select_one("span.article-meta-value")
        if tag_node is None or value_node is None:
            continue
        tag = tag_node.get_text(strip=True)
        value = value_node.get_text(strip=True)
        if tag == "作者":
            author = value
        elif tag == "標題":
            title = value
        elif tag == "時間":
            date = value
    return author, title, date


def _parse_push_messages(push_nodes: list[Any]) -> tuple[list[dict[str, str]], dict[str, int]]:
    pushes: list[dict[str, str]] = []
    push_count = 0
    boo_count = 0
    neutral_count = 0

    for node in push_nodes:
        tag = _safe_text(node.select_one("span.push-tag"))
        user_id = _safe_text(node.select_one("span.push-userid"))
        content = _safe_text(node.select_one("span.push-content"))
        if content.startswith(":"):
            content = content[1:].strip()
        ip_datetime = _safe_text(node.select_one("span.push-ipdatetime"))

        if tag == "推":
            push_count += 1
        elif tag == "噓":
            boo_count += 1
        else:
            neutral_count += 1

        pushes.append(
            {
                "push_tag": tag,
                "push_userid": user_id,
                "push_content": content,
                "push_ipdatetime": ip_datetime,
            }
        )

    return pushes, {
        "all": len(pushes),
        "count": push_count - boo_count,
        "push": push_count,
        "boo": boo_count,
        "neutral": neutral_count,
    }
