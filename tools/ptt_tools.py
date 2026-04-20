"""PTT read-only tools backed by selectable connectors."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from app import mcp
from connectors.client import fetch_article, list_latest_posts, search_latest_by_keyword


@mcp.tool()
def boards_latest(
    board: Annotated[str, Field(description="PTT board name, e.g. Gossiping")],
    limit: Annotated[int, Field(default=20, ge=1, le=100, description="Number of posts to return")] = 20,
    offset: Annotated[int, Field(default=0, ge=0, description="Offset from latest posts")] = 0,
) -> dict[str, Any]:
    """Read latest post list from a board."""
    board_name = board.strip()
    if not board_name:
        raise ValueError("board is required")

    data = list_latest_posts(board=board_name, limit=limit, offset=offset)
    return {
        "request": {"board": board_name, "limit": limit, "offset": offset},
        "response": data,
    }


@mcp.tool()
def article_detail(
    board: Annotated[str, Field(description="PTT board name, e.g. Python")],
    aid: Annotated[str | None, Field(default=None, description="Article AID")] = None,
    index: Annotated[int | None, Field(default=None, ge=1, description="Article index in board")] = None,
    include_messages: Annotated[
        bool,
        Field(default=True, description="Whether to include push messages in response"),
    ] = True,
) -> dict[str, Any]:
    """Read article detail by aid or index."""
    board_name = board.strip()
    if not board_name:
        raise ValueError("board is required")

    if (aid is None and index is None) or (aid is not None and index is not None):
        raise ValueError("Provide exactly one of aid or index")

    aid_value = aid.strip() if aid is not None else None
    if aid is not None and not aid_value:
        raise ValueError("aid cannot be empty")

    data = fetch_article(
        board=board_name,
        aid=aid_value,
        index=index,
        include_messages=include_messages,
    )
    return {
        "request": {
            "board": board_name,
            "aid": aid_value,
            "index": index,
            "include_messages": include_messages,
        },
        "response": data,
    }


@mcp.tool()
def search_keyword(
    board: Annotated[str, Field(description="PTT board name, e.g. Stock")],
    keyword: Annotated[str, Field(description="Keyword for searching latest matching post")],
) -> dict[str, Any]:
    """Search latest article by keyword and return article detail."""
    board_name = board.strip()
    if not board_name:
        raise ValueError("board is required")

    keyword_value = keyword.strip()
    if not keyword_value:
        raise ValueError("keyword is required")

    data = search_latest_by_keyword(board=board_name, keyword=keyword_value)
    return {
        "request": {"board": board_name, "keyword": keyword_value},
        "response": data,
    }
