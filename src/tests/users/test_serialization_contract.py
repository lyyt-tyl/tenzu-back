import pytest
from tests.utils import factories as f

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
