# gramps-mcp - AI-Powered Genealogy Research & Management
# Copyright (C) 2025 cabout.me
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Tests for refresh token authentication."""

import os

import pytest

from src.gramps_mcp.auth import AuthManager
from src.gramps_mcp.config import get_settings


def set_env(monkeypatch, **values):
    """Replace all credential variables with the given ones."""
    for name in ("USERNAME", "PASSWORD", "REFRESH_TOKEN"):
        monkeypatch.delenv(f"GRAMPS_{name}", raising=False)
    monkeypatch.setenv("GRAMPS_API_URL", "https://example.org")
    monkeypatch.setenv("GRAMPS_TREE_ID", "tree")
    for name, value in values.items():
        monkeypatch.setenv(f"GRAMPS_{name}", value)


@pytest.mark.parametrize(
    "values",
    [{"REFRESH_TOKEN": "token"}, {"USERNAME": "user", "PASSWORD": "secret"}],
)
def test_either_credential_is_enough(monkeypatch, values):
    set_env(monkeypatch, **values)
    get_settings()


@pytest.mark.parametrize("values", [{}, {"USERNAME": "user"}, {"PASSWORD": "secret"}])
def test_incomplete_credentials_are_rejected(monkeypatch, values):
    set_env(monkeypatch, **values)
    with pytest.raises(ValueError, match="GRAMPS_REFRESH_TOKEN") as error:
        get_settings()
    assert "secret" not in str(error.value)


@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.environ.get("GRAMPS_REFRESH_TOKEN"), reason="needs GRAMPS_REFRESH_TOKEN"
)
async def test_refresh_token_login():
    AuthManager.reset_instance()
    auth = AuthManager()
    try:
        assert await auth.get_token()
    finally:
        await auth.close()
        AuthManager.reset_instance()
