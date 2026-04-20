"""Connector dispatcher for tool data providers."""

from __future__ import annotations

from typing import Any

from config.settings import PTT_CONNECTOR
from connectors import pyptt_client, web_client

_CONNECTOR_MAP = {
    "pyptt": pyptt_client,
    "web": web_client,
}


def list_latest_posts(board: str, limit: int, offset: int) -> dict[str, Any]:
    connector = _get_connector()
    return connector.list_latest_posts(board=board, limit=limit, offset=offset)


def fetch_article(
    board: str,
    *,
    aid: str | None = None,
    index: int | None = None,
    include_messages: bool = True,
) -> dict[str, Any]:
    connector = _get_connector()
    return connector.fetch_article(
        board=board,
        aid=aid,
        index=index,
        include_messages=include_messages,
    )


def search_latest_by_keyword(board: str, keyword: str) -> dict[str, Any]:
    connector = _get_connector()
    return connector.search_latest_by_keyword(board=board, keyword=keyword)


def _get_connector():
    if PTT_CONNECTOR not in _CONNECTOR_MAP:
        raise RuntimeError("PTT_CONNECTOR must be one of: web, pyptt")
    return _CONNECTOR_MAP[PTT_CONNECTOR]
