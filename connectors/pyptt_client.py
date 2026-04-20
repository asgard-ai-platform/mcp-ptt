"""PyPtt connector helpers for read-only operations."""

from __future__ import annotations

import importlib
import time
from collections.abc import Callable
from typing import Any

from auth.none import should_login
from config.settings import (
    PTT_BOARD_POST_LIMIT_MAX,
    PTT_KICK_OTHER_SESSION,
    PTT_PASSWORD,
    PTT_RETRY_BACKOFF_SECONDS,
    PTT_RETRY_COUNT,
    PTT_USERNAME,
)


def list_latest_posts(board: str, limit: int, offset: int) -> dict[str, Any]:
    """Fetch latest board posts using get_post_list."""
    safe_limit = max(1, min(limit, PTT_BOARD_POST_LIMIT_MAX))
    safe_offset = max(0, offset)
    return _run_with_client(
        lambda api, _: {
            "board": board,
            "posts": api.get_post_list(board=board, limit=safe_limit, offset=safe_offset),
        }
    )


def fetch_article(
    board: str,
    *,
    aid: str | None = None,
    index: int | None = None,
    include_messages: bool = True,
) -> dict[str, Any]:
    """Fetch a single article by aid or index."""
    _ = include_messages
    return _run_with_client(
        lambda api, _: {
            "board": board,
            "article": api.get_post(board=board, aid=aid, index=index),
        }
    )


def search_latest_by_keyword(board: str, keyword: str) -> dict[str, Any]:
    """Fetch latest matching article for a keyword."""
    def operation(api: Any, pyptt: Any) -> dict[str, Any]:
        newest_index = api.get_newest_index(
            pyptt.NewIndex.BOARD,
            board,
            search_list=[(pyptt.SearchType.KEYWORD, keyword)],
        )
        article = api.get_post(board=board, index=newest_index)
        return {
            "board": board,
            "keyword": keyword,
            "newest_index": newest_index,
            "article": article,
        }

    return _run_with_client(operation)


def _run_with_client(operation: Callable[[Any, Any], dict[str, Any]]) -> dict[str, Any]:
    pyptt = importlib.import_module("PyPtt")
    retries = max(0, PTT_RETRY_COUNT)
    last_error: Exception | None = None

    for attempt in range(retries + 1):
        api = pyptt.API()
        logged_in = False
        try:
            if should_login():
                api.login(
                    ptt_id=PTT_USERNAME,
                    ptt_pw=PTT_PASSWORD,
                    kick_other_session=PTT_KICK_OTHER_SESSION,
                )
                logged_in = True
            return operation(api, pyptt)
        except Exception as exc:  # pragma: no cover - mapped and re-raised
            last_error = exc
            if _is_require_login_error(exc):
                raise RuntimeError(
                    "PyPtt requires login for this operation. "
                    "Set PTT_USERNAME/PTT_PASSWORD in env to use this tool."
                ) from exc
            if attempt >= retries:
                break
            time.sleep(PTT_RETRY_BACKOFF_SECONDS * (attempt + 1))
        finally:
            if logged_in:
                try:
                    api.logout()
                except Exception:
                    # Ignore logout errors to preserve primary error.
                    pass

    raise RuntimeError(f"PyPtt request failed after retries: {last_error}")


def _is_require_login_error(exc: Exception) -> bool:
    error_name = exc.__class__.__name__.lower()
    message = str(exc).lower()
    return "requirelogin" in error_name or "require login" in message
