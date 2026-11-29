import allure
import pytest
from jsonschema import validate

from conftest import move_order_to
from test_data import CANCEL_REASON, PATH_TO_STATUS
from tests.test_create_order import API_ERROR_SCHEMA


@allure.epic("Orders API")
@allure.feature("Отмена заказа (DELETE /orders/{id})")
class TestCancelOrder:

    @allure.title("Позитивный сценарий: отмена заказа в статусе {status} -> 204, статус CANCELLED и причина сохраняются")
    @pytest.mark.smoke
    @pytest.mark.parametrize("status", ["CREATED", "PAID", "COOKING"])
    def test_cancel_allowed_statuses(self, api, order_id, status):
        move_order_to(api, order_id, *PATH_TO_STATUS[status])

        response = api.cancel_order(order_id, reason=CANCEL_REASON)

        assert response.status_code == 204
        assert response.content == b""

        order = api.get_order(order_id).json()
        assert order["status"] == "CANCELLED"
        assert order["cancellationReason"] == CANCEL_REASON

    @allure.title("Идемпотентность: повторная отмена с той же причиной -> 204, с другой -> 409")
    def test_repeated_cancel(self, api, order_id):
        assert api.cancel_order(order_id, reason=CANCEL_REASON).status_code == 204

        assert api.cancel_order(order_id, reason=CANCEL_REASON).status_code == 204

        response = api.cancel_order(order_id, reason="Другая причина")
        assert response.status_code == 409
        validate(response.json(), API_ERROR_SCHEMA)

        assert api.get_order(order_id).json()["cancellationReason"] == CANCEL_REASON

    @allure.title("Негативный сценарий: отмена заказа в статусе {status} запрещена -> 409")
    @pytest.mark.parametrize("status", ["OUT_FOR_DELIVERY", "DELIVERED"])
    def test_cancel_forbidden_statuses(self, api, order_id, status):
        move_order_to(api, order_id, *PATH_TO_STATUS[status])

        response = api.cancel_order(order_id, reason=CANCEL_REASON)

        assert response.status_code == 409
        validate(response.json(), API_ERROR_SCHEMA)
        assert api.get_order(order_id).json()["status"] == status

    @allure.title("Негативный сценарий: некорректная причина -> 400 ({title})")
    @pytest.mark.parametrize(
        "reason,title",
        [
            pytest.param(None, "причина не передана", id="missing-reason"),
            pytest.param("   ", "причина из пробелов", id="blank-reason"),
            pytest.param("x" * 1001, "причина длиннее 1000 символов", id="too-long-reason"),
        ],
    )
    def test_cancel_invalid_reason(self, api, order_id, reason, title):
        response = api.cancel_order(order_id, reason=reason)

        assert response.status_code == 400
        validate(response.json(), API_ERROR_SCHEMA)

    @allure.title("Границы длины причины отмены: {title} -> {expected}")
    @pytest.mark.parametrize(
        "reason,expected,title",
        [
            pytest.param("x", 204, "1 символ (минимум)", id="len=1"),
            pytest.param("x" * 1000, 204, "1000 символов (максимум)", id="len=1000"),
            pytest.param("  " + "x" * 1000 + "  ", 204, "1000 символов + пробелы по краям (trim до проверки)", id="len=1000+spaces"),
        ],
    )
    def test_cancel_reason_boundaries(self, api, order_id, reason, expected, title):
        response = api.cancel_order(order_id, reason=reason)

        assert response.status_code == expected

    @allure.title("Негативный сценарий: отмена несуществующего заказа -> 404")
    def test_cancel_unknown_order(self, api, unknown_order_id):
        response = api.cancel_order(unknown_order_id, reason=CANCEL_REASON)

        assert response.status_code == 404
        validate(response.json(), API_ERROR_SCHEMA)

    @allure.title("Негативный сценарий: невалидный UUID в пути -> 400")
    def test_cancel_invalid_uuid(self, api):
        response = api.cancel_order("not-a-uuid", reason=CANCEL_REASON)
        assert response.status_code == 400


@allure.epic("Orders API")
@allure.feature("Полное удаление заказа (DELETE /orders/{id}/remove)")
class TestRemoveOrder:

    @allure.title("Позитивный сценарий: удаление заказа -> 204, после удаления GET -> 404")
    @pytest.mark.smoke
    def test_remove_order(self, api, order_id):
        response = api.remove_order(order_id, reason=CANCEL_REASON)

        assert response.status_code == 204

        assert api.get_order(order_id).status_code == 404
        orders = api.list_orders().json()
        assert all(o["id"] != order_id for o in orders)

    @allure.title("Негативный сценарий: повтогное удаление -> 404")
    def test_remove_twice(self, api, order_id):
        assert api.remove_order(order_id, reason=CANCEL_REASON).status_code == 204

        response = api.remove_order(order_id, reason=CANCEL_REASON)
        assert response.status_code == 404
        validate(response.json(), API_ERROR_SCHEMA)

    @allure.title("Негативный сценарий: удаление заказа в статусе OUT_FOR_DELIVERY -> 409")
    def test_remove_forbidden_status(self, api, order_id):
        move_order_to(api, order_id, *PATH_TO_STATUS["OUT_FOR_DELIVERY"])

        response = api.remove_order(order_id, reason=CANCEL_REASON)

        assert response.status_code == 409
        validate(response.json(), API_ERROR_SCHEMA)

    @allure.title("Негативный сценарий: удаление без причины -> 400")
    def test_remove_without_reason(self, api, order_id):
        response = api.remove_order(order_id, reason=None)
        assert response.status_code == 400
