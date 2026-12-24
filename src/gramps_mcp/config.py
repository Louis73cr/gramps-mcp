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

"""
Configuration management for Gramps MCP Server.
"""

import os
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel, Field, HttpUrl, ValidationError, model_validator

# Load environment variables from .env file
load_dotenv()


class Settings(BaseModel):
    """Application settings loaded from environment variables."""

    # Gramps Web API Configuration
    gramps_api_url: HttpUrl = Field(..., description="Base URL for Gramps Web API")
    gramps_username: Optional[str] = Field(
        None, description="Username for Gramps Web API"
    )
    gramps_password: Optional[str] = Field(
        None, repr=False, description="Password for Gramps Web API"
    )
    gramps_refresh_token: Optional[str] = Field(
        None,
        repr=False,
        description="Refresh token, for servers where password login is disabled",
    )
    gramps_tree_id: str = Field(..., description="Family tree identifier")

    @model_validator(mode="after")
    def check_credentials(self) -> "Settings":
        """Require either a refresh token or a username and password."""
        if not self.gramps_refresh_token and not (
            self.gramps_username and self.gramps_password
        ):
            raise ValueError(
                "Set GRAMPS_REFRESH_TOKEN, or GRAMPS_USERNAME and GRAMPS_PASSWORD"
            )
        return self


def get_settings() -> Settings:
    """Get settings from environment variables."""
    try:
        return Settings(
            gramps_api_url=HttpUrl(os.environ["GRAMPS_API_URL"]),
            gramps_username=os.environ.get("GRAMPS_USERNAME"),
            gramps_password=os.environ.get("GRAMPS_PASSWORD"),
            gramps_refresh_token=os.environ.get("GRAMPS_REFRESH_TOKEN"),
            gramps_tree_id=os.environ["GRAMPS_TREE_ID"],
        )
    except KeyError as e:
        raise ValueError(f"Missing required environment variable: {e}")
    except ValidationError as e:
        errors = "; ".join(err["msg"] for err in e.errors(include_input=False))
        raise ValueError(f"Invalid configuration: {errors}") from None
