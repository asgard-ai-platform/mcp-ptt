import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from connectors import pyptt_client


class FakeRequireLogin(Exception):
    pass


def _build_fake_pyptt(*, api_factory):
    return SimpleNamespace(
        API=api_factory,
        NewIndex=SimpleNamespace(BOARD="BOARD"),
        SearchType=SimpleNamespace(KEYWORD="KEYWORD"),
    )


def test_list_latest_posts_guest_mode_without_login(monkeypatch):
    calls = {"login": 0}

    class FakeAPI:
        def get_post_list(self, board, limit, offset):
            return [{"board": board, "limit": limit, "offset": offset}]

        def login(self, **kwargs):
            calls["login"] += 1

    monkeypatch.setattr(pyptt_client, "should_login", lambda: False)
    monkeypatch.setattr(
        pyptt_client.importlib,
        "import_module",
        lambda name: _build_fake_pyptt(api_factory=FakeAPI),
    )

    result = pyptt_client.list_latest_posts("Python", limit=5, offset=0)
    assert result["board"] == "Python"
    assert calls["login"] == 0


def test_search_keyword_maps_require_login(monkeypatch):
    class FakeAPI:
        def get_newest_index(self, *args, **kwargs):
            raise FakeRequireLogin("need auth")

    monkeypatch.setattr(pyptt_client, "should_login", lambda: False)
    monkeypatch.setattr(
        pyptt_client.importlib,
        "import_module",
        lambda name: _build_fake_pyptt(api_factory=FakeAPI),
    )

    with pytest.raises(RuntimeError, match="Set PTT_USERNAME/PTT_PASSWORD"):
        pyptt_client.search_latest_by_keyword("Python", "PyPtt")
