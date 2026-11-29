import uuid

import pytest

from api_client import OrdersApiClient
from test_data import build_order_payload


@pytest.fixture(scope="session")
def api() -> OrdersApiClient:
    return OrdersApiClient()


@pytest.fixture()
def created_order(api) -> dict:
    response = api.create_order(build_order_payload())
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture()
def order_id(created_order) -> str:
    return created_order["id"]


@pytest.fixture()
def unknown_order_id() -> str:
    return str(uuid.uuid4())


def move_order_to(api, order_id: str, *statuses: str) -> None:
    for status in statuses:
        response = api.change_status(order_id, {"status": status})
        assert response.status_code == 200, f"{status}: {response.text}"
