# MCP PTT

[![PyPI version](https://img.shields.io/pypi/v/mcp-ptt)](https://pypi.org/project/mcp-ptt/)
[![Python versions](https://img.shields.io/pypi/pyversions/mcp-ptt)](https://pypi.org/project/mcp-ptt/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-ptt)](https://github.com/asgard-ai-platform/mcp-ptt/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-ptt)](https://github.com/asgard-ai-platform/mcp-ptt/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-ptt)](https://github.com/asgard-ai-platform/mcp-ptt/commits/main)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)

[English](README.md)

適用於 PTT 唯讀工作流程的 MCP 伺服器，提供兩種可切換的連接器。

## 功能特色

- `boards_latest`：列出看板的最新文章
- `article_detail`：以 `aid` 或 `index` 取得單篇文章
- `search_keyword`：依關鍵字找出最新的相符文章並回傳文章內容
- 預設連接器 `web`（免登入的網頁爬取路徑）
- 選用連接器 `pyptt`（許多操作需要登入）
- 預設為訪客身分（`PTT_USERNAME=guest`、`PTT_PASSWORD=""`），可透過環境變數覆寫

## 快速開始

### 安裝

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-ptt.git
```

本套件尚未發布至 PyPI，請從 GitHub 安裝。`pyproject.toml` 已宣告 `mcp-ptt` 命令列指令，但目前打包後的套件並未包含 `mcp_server.py`；若要執行伺服器，請使用原始碼 checkout：

```bash
git clone https://github.com/asgard-ai-platform/mcp-ptt.git
cd mcp-ptt
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

連接器環境變數：

- `PTT_CONNECTOR=web`（預設）或 `PTT_CONNECTOR=pyptt`

預設環境變數：

- `PTT_USERNAME=guest`
- `PTT_PASSWORD=`
- `PTT_KICK_OTHER_SESSION=false`
- `PTT_HTTP_TIMEOUT_SECONDS=10`
- `PTT_RETRY_COUNT=1`
- `PTT_RETRY_BACKOFF_SECONDS=0.5`
- `PTT_BOARD_POST_LIMIT_MAX=100`

### 搭配 Claude Code 使用

在 clone 下來的專案目錄中，透過 Claude CLI 加入伺服器：

```bash
claude mcp add --transport stdio ptt -e PYTHONPATH=. -e PTT_CONNECTOR=web -- python mcp_server.py
```

開啟 clone 下來的資料夾時，Claude Code 也會自動偵測專案根目錄的 `.mcp.json`。

### 搭配 Claude Desktop 使用

在 `claude_desktop_config.json` 中加入以下設定（請將路徑換成您的 clone 位置）：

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

若要以真實帳號使用 `pyptt` 連接器，請將 `PTT_CONNECTOR` 設為 `pyptt`，並在 `PTT_USERNAME` / `PTT_PASSWORD` 填入您自己的帳號密碼（例如 `your-ptt-id` / `your-password`）。

## 工具清單（3 個）

| 工具 | 說明 |
|------|------|
| `boards_latest` | 讀取看板的最新文章列表 |
| `article_detail` | 以 `aid` 或 `index` 取得單篇文章，可選擇是否包含推文 |
| `search_keyword` | 找出符合關鍵字的最新文章並回傳文章內容 |

### `boards_latest(board, limit=20, offset=0)`

- 輸入：
  - `board` 必填
  - `limit` 範圍 `1..100`
  - `offset` >= `0`
- 輸出：
  - `request`：正規化後的輸入
  - `response`：`{"board": str, "posts": list[dict]}`

### `article_detail(board, aid=None, index=None, include_messages=True)`

- 輸入：
  - `board` 必填
  - `aid` 與 `index` 擇一提供
  - `include_messages` 控制是否回傳推文內容
- 備註：
  - `web` 連接器目前僅支援 `aid` 路徑
  - `pyptt` 連接器支援 `aid` 或 `index`
- 輸出：
  - `request`：正規化後的輸入
  - `response`：`{"board": str, "article": dict}`

### `search_keyword(board, keyword)`

- 輸入：
  - `board` 必填
  - `keyword` 必填
- 輸出：
  - `request`：正規化後的輸入
  - `response`：`{"board": str, "keyword": str, "newest_index": int, "article": dict}`

## 訪客行為

- 訪客預設值搭配 `web` 連接器時，工具不需登入即可執行。
- 訪客預設值搭配 `pyptt` 連接器時，連接器不會先呼叫登入。
- 若 `pyptt` 因需要登入而拒絕操作，工具會拋出明確的錯誤，要求提供 `PTT_USERNAME` 與 `PTT_PASSWORD`。

## 驗證

請依序執行：

```bash
python scripts/auth/test_connection.py
python tests/test_all_tools.py
python mcp_server.py
```

## 快速手動檢查（Web 模式）

```bash
PTT_CONNECTOR=web python - <<'PY'
from tools.ptt_tools import article_detail, boards_latest, search_keyword

print(boards_latest("Python", limit=2, offset=0)["response"]["source"])
print(search_keyword("Python", "PyPtt")["response"]["source"])
print(article_detail("Python", aid="M.1641089386.A.AF3")["response"]["source"])
PY
```

預期輸出：三行 `web`。

## 授權

MIT
