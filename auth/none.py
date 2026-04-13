"""No-auth helpers for read-only mcp-ptt tools."""

from config.settings import PTT_PASSWORD, PTT_USERNAME


def should_login() -> bool:
    """Return True when configured credentials are not guest defaults."""
    return not (PTT_USERNAME == "guest" and PTT_PASSWORD == "")
