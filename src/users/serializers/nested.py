# -*- coding: utf-8 -*-
# Copyright (C) 2024-2026 BIRU
#
# This file is part of Tenzu.
#
# Tenzu is free software: you can redistribute it and/or modify it
# under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
#
# You can contact BIRU at ask@biru.sh

from pydantic import EmailStr, model_serializer

from base.serializers import UUIDB64, BaseSchema

# contract:user-serialization canonical output whitelist (camelCase names)
USER_OUTPUT_WHITELIST = frozenset(
    {"id", "username", "fullName", "color", "email", "lang"}
)
# Credential fields that must never appear in serialized user output.
FORBIDDEN_USER_OUTPUT_FIELDS = frozenset(
    {"password", "passwordHash", "hashedPassword", "password_hash", "hashed_password"}
)


class UserOutputSchema(BaseSchema):
    """Canonical user serialization schema (contract:user-serialization).

    Declares the shared whitelist fields and rejects credential fields in
    serialized user output. ``UserSerializer`` adds ``lang`` to complete the
    whitelist; ``UserNestedSerializer`` intentionally omits ``lang``.
    """

    id: UUIDB64
    username: str
    full_name: str
    color: int
    email: EmailStr

    @model_serializer(mode="wrap")
    def _reject_credential_fields(self, handler, info):
        result = handler(self)
        if isinstance(result, dict):
            leaked = FORBIDDEN_USER_OUTPUT_FIELDS & set(result)
            if leaked:
                raise ValueError(
                    "Credential fields must not be serialized: "
                    + ", ".join(sorted(leaked))
                )
        return result


class UserNestedSerializer(UserOutputSchema):
    """Nested user projection reusing the canonical schema (no lang)."""
