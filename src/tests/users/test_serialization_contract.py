import uuid

import pytest
from pydantic_core import PydanticSerializationError

from tests.utils import factories as f
from users.serializers.nested import UserOutputSchema

pytestmark = pytest.mark.django_db

EXPECTED_FIELDS = {"id", "username", "fullName", "color", "email", "lang"}
FORBIDDEN_FIELDS = {"password", "passwordHash", "hashedPassword", "isSuperuser", "isStaff"}


async def test_get_me_serialization_contract(client):
    user = await f.create_user()
    client.login(user)

    response = await client.get("/users/me")

    assert response.status_code == 200
    data = response.data["data"]
    assert set(data.keys()) == EXPECTED_FIELDS
    assert not (FORBIDDEN_FIELDS & set(data.keys()))
    assert data["email"] == user.email


def test_user_output_schema_rejects_credential_fields():
    class LeakyUserSchema(UserOutputSchema):
        password_hash: str | None = None

    leaky = LeakyUserSchema(
        id=uuid.UUID("12345678-1234-5678-1234-567812345678"),
        username="leaky",
        full_name="Leaky User",
        color=1,
        email="leaky@example.com",
        password_hash="secret",
    )
    with pytest.raises(PydanticSerializationError, match="passwordHash"):
        leaky.model_dump(by_alias=True)
