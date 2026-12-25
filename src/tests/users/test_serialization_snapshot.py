import json
import os
from pathlib import Path

import pytest

from tests.utils import factories as f

pytestmark = pytest.mark.django_db

SNAPSHOT_FILE = Path(__file__).resolve().parent / "serialization_snapshot.json"


def _clean(payload):
    data = dict(payload)
    if "id" in data:
        data["id"] = "<user-id>"
    return data


async def _collect(client):
    user = await f.create_user(
        username="snapshot_user",
        email="snapshot@example.com",
        full_name="Snapshot User",
        color=2,
        lang="en-us",
    )
    client.login(user)

    get_resp = await client.get("/users/me")
    put_resp = await client.put(
        "/users/me", json={"fullName": "Snapshot User", "lang": "en-us"}
    )

    return {
        "GET /users/me": {
            "status": get_resp.status_code,
            "data": _clean(get_resp.data["data"]),
        },
        "PUT /users/me": {
            "status": put_resp.status_code,
            "data": _clean(put_resp.data["data"]),
        },
    }


async def test_user_serialization_snapshot(client):
    current = await _collect(client)

    if os.environ.get("UPDATE_SNAPSHOT") == "1":
        SNAPSHOT_FILE.write_text(
            json.dumps(current, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        return

    assert SNAPSHOT_FILE.exists(), "先跑一次 UPDATE_SNAPSHOT=1 生成基线快照"
    expected = json.loads(SNAPSHOT_FILE.read_text(encoding="utf-8"))
    assert current == expected
