# mcp-ptt

MCP server for PTT read-only workflows with two selectable connectors.

## Features

- `boards_latest`: list latest posts from a board
- `article_detail`: fetch one article by `aid` or `index`
- `search_keyword`: find latest matching post by keyword and return article detail
- Default connector `web` (no-login scraping path)
- Optional connector `pyptt` (requires login for many operations)
- Guest defaults (`PTT_USERNAME=guest`, `PTT_PASSWORD=""`) with env override support

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Connector env:

- `PTT_CONNECTOR=web` (default) or `PTT_CONNECTOR=pyptt`

Default env:

- `PTT_USERNAME=guest`
- `PTT_PASSWORD=`
- `PTT_KICK_OTHER_SESSION=false`
- `PTT_HTTP_TIMEOUT_SECONDS=10`
- `PTT_RETRY_COUNT=1`
- `PTT_RETRY_BACKOFF_SECONDS=0.5`
- `PTT_BOARD_POST_LIMIT_MAX=100`

## Tool Contracts

### `boards_latest(board, limit=20, offset=0)`

- Input:
  - `board` required
  - `limit` range `1..100`
  - `offset` >= `0`
- Output:
  - `request`: normalized inputs
  - `response`: `{"board": str, "posts": list[dict]}`

### `article_detail(board, aid=None, index=None, include_messages=True)`

- Input:
  - `board` required
  - exactly one of `aid` or `index`
  - `include_messages` controls push message payload
- Note:
  - `web` connector currently supports `aid` path only
  - `pyptt` connector supports `aid` or `index`
- Output:
  - `request`: normalized inputs
  - `response`: `{"board": str, "article": dict}`

### `search_keyword(board, keyword)`

- Input:
  - `board` required
  - `keyword` required
- Output:
  - `request`: normalized inputs
  - `response`: `{"board": str, "keyword": str, "newest_index": int, "article": dict}`

## Guest Behavior

- In guest defaults + `web` connector, tools run without login.
- In guest defaults + `pyptt` connector, connector does not call login first.
- If `pyptt` rejects an operation with login requirement, tool raises a clear error asking for `PTT_USERNAME` and `PTT_PASSWORD`.

## Verify

Run in strict order:

```bash
python scripts/auth/test_connection.py
python tests/test_all_tools.py
python mcp_server.py
```

## Quick Manual Check (Web Mode)

```bash
PTT_CONNECTOR=web python - <<'PY'
from tools.ptt_tools import article_detail, boards_latest, search_keyword

print(boards_latest("Python", limit=2, offset=0)["response"]["source"])
print(search_keyword("Python", "PyPtt")["response"]["source"])
print(article_detail("Python", aid="M.1641089386.A.AF3")["response"]["source"])
PY
```

Expected output: three lines of `web`.
