import allure
import pytest
from jsonschema import validate

from conftest import move_order_to
from test_data import ALLOWED_TRANSITIONS, CANCEL_REASON, ORDER_STATUSES, PATH_TO_STATUS
from tests.test_create_order import API_ERROR_SCHEMA, ORDER_RESPONSE_SCHEMA


@allure.epic("Orders API")
@allure.feature("Смена статуса заказа")
class TestChangeOrderStatus:

    @allure.title("Позитивный сценарий: полный жизненный цикл CREATED -> ... -> DELIVERED")
    @pytest.mark.smoke
    def test_full_happy_path(self, api, order_id):
        for status in ("PAID", "COOKING", "OUT_FOR_DELIVERY", "DELIVERED"):
            response = api.change_status(order_id, {"status": status})
            assert response.status_code == 200, response.text
            body = response.json()
            validate(body, ORDER_RESPONSE_SCHEMA)
            assert body["status"] == status
            assert body["id"] == order_id

    @allure.title("Позитивный сценарий: переход {frm} -> {to} разрешён")
    @pytest.mark.parametrize(
        "frm,to",
        [
            pytest.param(frm, to, id=f"{frm}->{to}")
            for frm, targets in ALLOWED_TRANSITIONS.items()
            for to in sorted(targets)
        ],
    )
    def test_allowed_transitions(self, api, order_id, frm, to):
        move_order_to(api, order_id, *PATH_TO_STATUS[frm])

        response = api.change_status(order_id, {"status": to})

        assert response.status_code == 200
        assert response.json()["status"] == to

    @allure.title("Негативный сценарий: переход {frm} -> {to} запрещён -> 409")
    @pytest.mark.parametrize(
        "frm,to",
        [
            pytest.param(frm, to, id=f"{frm}->{to}")
            for frm, targets in ALLOWED_TRANSITIONS.items()
            for to in ORDER_STATUSES
            if to not in targets and to != frm
        ],
    )
    def test_forbidden_transitions(self, api, order_id, frm, to):
        if frm == "CANCELLED":
            assert api.cancel_order(order_id, reason=CANCEL_REASON).status_code == 204
        else:
            move_order_to(api, order_id, *PATH_TO_STATUS[frm])

        response = api.change_status(order_id, {"status": to})

        assert response.status_code == 409
        body = response.json()
        validate(body, API_ERROR_SCHEMA)
        assert body["status"] == 409

        # статус заказа не изменился
        assert api.get_order(order_id).json()["status"] == frm

    @allure.title("Негативный сценарий: неизвестный статус -> 400")
    @pytest.mark.parametrize("status", ["FLYING", "", None])
    def test_unknown_status(self, api, order_id, status):
        response = api.change_status(order_id, {"status": status})

        assert response.status_code == 400
        validate(response.json(), API_ERROR_SCHEMA)

    @allure.title("Негативный сценарий: смена статуса несуществующего заказа -> 404")
    def test_change_status_unknown_order(self, api, unknown_order_id):
        response = api.change_status(unknown_order_id, {"status": "PAID"})

        assert response.status_code == 404
        validate(response.json(), API_ERROR_SCHEMA)

    @allure.title("Негативный сценарий: невалидный UUID в пути -> 400")
    def test_change_status_invalid_uuid(self, api):
        response = api.change_status("not-a-uuid", {"status": "PAID"})
        assert response.status_code == 400
