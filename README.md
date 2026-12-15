# MCP PTT

[![PyPI version](https://img.shields.io/pypi/v/mcp-ptt)](https://pypi.org/project/mcp-ptt/)
[![Python versions](https://img.shields.io/pypi/pyversions/mcp-ptt)](https://pypi.org/project/mcp-ptt/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-ptt)](https://github.com/asgard-ai-platform/mcp-ptt/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-ptt)](https://github.com/asgard-ai-platform/mcp-ptt/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-ptt)](https://github.com/asgard-ai-platform/mcp-ptt/commits/main)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)

[繁體中文](README.zh-TW.md)

MCP server for PTT read-only workflows with two selectable connectors.

## What This Does

- `boards_latest`: list latest posts from a board
- `article_detail`: fetch one article by `aid` or `index`
- `search_keyword`: find latest matching post by keyword and return article detail
- Default connector `web` (no-login scraping path)
- Optional connector `pyptt` (requires login for many operations)
- Guest defaults (`PTT_USERNAME=guest`, `PTT_PASSWORD=""`) with env override support

## Quick Start

### Install

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-ptt.git
```

This package is not published on PyPI yet, so install it from GitHub. The `mcp-ptt` console script is declared in `pyproject.toml`, but the built package does not currently bundle `mcp_server.py`; to run the server, use a source checkout:

```bash
git clone https://github.com/asgard-ai-platform/mcp-ptt.git
cd mcp-ptt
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

### Use with Claude Code

From the cloned repo, add the server via the Claude CLI:

```bash
claude mcp add --transport stdio ptt -e PYTHONPATH=. -e PTT_CONNECTOR=web -- python mcp_server.py
```

Claude Code also auto-detects the `.mcp.json` in the repo root when you open the cloned folder.

### Use with Claude Desktop

Add to your `claude_desktop_config.json` (replace the path with your clone location):

```json
{
  "mcpServers": {
    "ptt": {
      "command": "python",
      "args": ["/path/to/mcp-ptt/mcp_server.py"],
      "env": {
        "PYTHONPATH": "/path/to/mcp-ptt",
        "PTT_CONNECTOR": "web",
        "PTT_USERNAME": "guest",
        "PTT_PASSWORD": ""
      }
    }
  }
}
```

To use the `pyptt` connector with a real account, set `PTT_CONNECTOR` to `pyptt` and fill `PTT_USERNAME` / `PTT_PASSWORD` with your own credentials (for example `your-ptt-id` / `your-password`).

## Tools (3)

| Tool | Description |
|------|-------------|
| `boards_latest` | Read the latest post list from a board |
| `article_detail` | Fetch one article by `aid` or `index`, optionally with push messages |
| `search_keyword` | Find the latest post matching a keyword and return its article detail |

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

## License

MIT
