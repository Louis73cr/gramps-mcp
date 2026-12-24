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

"""Tests for GOQL support on newer Gramps Web API versions."""

import json

import pytest

from src.gramps_mcp.client import _error_messages, _gql_to_rules


@pytest.mark.parametrize(
    "gql, expected",
    [
        ('gramps_id="I1"', 'gramps_id=="I1"'),
        ("gramps_id == 'I1'", "gramps_id == 'I1'"),
        ("a != 1 and b >= 2 and c <= 3", "a != 1 and b >= 2 and c <= 3"),
        ("title = 'x=y'", "title == 'x=y'"),
    ],
)
def test_gql_to_rules(gql, expected):
    rule = json.loads(_gql_to_rules(gql))["rules"][0]
    assert rule == {"name": "MatchesQuery", "values": [expected]}


def test_error_messages_are_flattened():
    assert _error_messages({"query": {"rules": {"0": ["bad", "worse"]}}}) == [
        "bad",
        "worse",
    ]
