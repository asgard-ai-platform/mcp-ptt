"""Runtime configuration for mcp-ptt server."""

import os

from dotenv import load_dotenv

load_dotenv()

PTT_USERNAME = os.environ.get("PTT_USERNAME", "guest").strip()
PTT_PASSWORD = os.environ.get("PTT_PASSWORD", "")
PTT_CONNECTOR = os.environ.get("PTT_CONNECTOR", "web").strip().lower()
PTT_KICK_OTHER_SESSION = os.environ.get("PTT_KICK_OTHER_SESSION", "false").strip().lower() in {
    "1",
    "true",
    "yes",
}
PTT_HTTP_TIMEOUT_SECONDS = int(os.environ.get("PTT_HTTP_TIMEOUT_SECONDS", "10"))
PTT_RETRY_COUNT = int(os.environ.get("PTT_RETRY_COUNT", "1"))
PTT_RETRY_BACKOFF_SECONDS = float(os.environ.get("PTT_RETRY_BACKOFF_SECONDS", "0.5"))
PTT_BOARD_POST_LIMIT_MAX = int(os.environ.get("PTT_BOARD_POST_LIMIT_MAX", "100"))

if PTT_CONNECTOR not in {"web", "pyptt"}:
    raise RuntimeError("PTT_CONNECTOR must be one of: web, pyptt")

ACTIONS = {
    "boards_latest": "get_post_list",
    "article_detail": "get_post",
    "search_keyword": "get_newest_index_then_get_post",
}
