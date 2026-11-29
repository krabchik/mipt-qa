import allure
import pytest

from tests.test_create_order import API_ERROR_SCHEMA, ORDER_RESPONSE_SCHEMA
from jsonschema import validate


@allure.epic("Orders API")
@allure.feature("Получение заказа(ов)")
class TestGetOrder:

    @allure.title("Позитивный сценарий: GET /orders/{id} возвращает созданный заказ")
    @pytest.mark.smoke
    def test_get_order_by_id(self, api, created_order):
        response = api.get_order(created_order["id"])

        assert response.status_code == 200
        body = response.json()
        validate(body, ORDER_RESPONSE_SCHEMA)
        assert body == created_order

    @allure.title("Позитивный сценарий: GET /orders содержит созданный заказ")
    @pytest.mark.smoke
    def test_list_orders_contains_created(self, api, created_order):
        response = api.list_orders()

        assert response.status_code == 200
        orders = response.json()
        assert isinstance(orders, list)

        matching = [o for o in orders if o["id"] == created_order["id"]]
        assert len(matching) == 1

        summary = matching[0]
        assert set(summary) == {"id", "status", "totalAmount", "currency", "deliveryZone"}
        assert summary["status"] == created_order["status"]
        assert summary["totalAmount"] == created_order["totalAmount"]

    @allure.title("Негативный сценарий: GET /orders/{id} с несуществующим UUID -> 404")
    def test_get_unknown_order(self, api, unknown_order_id):
        response = api.get_order(unknown_order_id)

        assert response.status_code == 404
        body = response.json()
        validate(body, API_ERROR_SCHEMA)
        assert body["status"] == 404

    @allure.title("Негативный сценарий: GET /orders/{id} с невалидным UUID -> 400")
    def test_get_order_invalid_uuid(self, api):
        response = api.get_order("not-a-uuid")

        assert response.status_code == 400
        validate(response.json(), API_ERROR_SCHEMA)
