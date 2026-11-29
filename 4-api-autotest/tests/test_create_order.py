import allure
import pytest
from jsonschema import validate

from test_data import OUTSKIRTS_ADDRESS, build_order_payload, expected_total

ORDER_RESPONSE_SCHEMA = {
    "type": "object",
    "required": ["id", "address", "items", "status", "totalAmount", "currency", "deliveryZone"],
    "properties": {
        "id": {"type": "string", "format": "uuid"},
        "address": {
            "type": "object",
            "required": ["city", "street", "house", "postcode"],
            "properties": {
                "city": {"type": "string"},
                "street": {"type": "string"},
                "house": {"type": "string"},
                "apartment": {"type": ["string", "null"]},
                "postcode": {"type": "string"},
            },
        },
        "items": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name", "size", "qty"],
                "properties": {
                    "name": {"type": "string"},
                    "size": {"type": "string", "enum": ["SMALL", "MEDIUM", "LARGE"]},
                    "qty": {"type": "integer", "minimum": 1},
                },
            },
        },
        "status": {"type": "string"},
        "totalAmount": {"type": "number"},
        "currency": {"type": "string"},
        "deliveryZone": {"type": "string"},
        "cancellationReason": {"type": ["string", "null"]},
    },
}

API_ERROR_SCHEMA = {
    "type": "object",
    "required": ["timestamp", "status", "error", "message", "path"],
    "properties": {
        "timestamp": {"type": "string"},
        "status": {"type": "integer"},
        "error": {"type": "string"},
        "message": {"type": "string"},
        "path": {"type": "string"},
    },
}


@allure.epic("Orders API")
@allure.feature("Создание заказа")
class TestCreateOrder:

    @allure.title("Позитивный сценарий: 201, структура ответа, статус CREATED и корректная цена")
    @pytest.mark.smoke
    def test_create_order_success(self, api):
        payload = build_order_payload()
        with allure.step("POST /orders с валидным payload"):
            response = api.create_order(payload)

        assert response.status_code == 201
        assert response.headers["Location"].startswith("/orders/")

        body = response.json()
        with allure.step("Проверка структуры ответа по JSON Schema"):
            validate(body, ORDER_RESPONSE_SCHEMA)

        with allure.step("Проверка бизнес-данных"):
            assert body["status"] == "CREATED"
            assert body["currency"] == "EUR"
            assert body["totalAmount"] == pytest.approx(expected_total(payload["items"]))
            assert body["cancellationReason"] is None
            assert body["address"]["city"] == payload["address"]["city"]
            assert len(body["items"]) == len(payload["items"])

    @allure.title("Позитивный сценарий: зона доставки определяется по индексу ({postcode} -> {zone})")
    @pytest.mark.parametrize(
        "address,zone",
        [
            pytest.param({"postcode": "1012AB"}, "CENTER", id="center-10xx"),
            pytest.param({"postcode": "1100XY"}, "CENTER", id="center-11xx"),
            pytest.param({"postcode": "3050AA"}, "OUTSKIRTS", id="outskirts"),
        ],
    )
    def test_delivery_zone_by_postcode(self, api, address, zone):
        payload = build_order_payload(address={**OUTSKIRTS_ADDRESS, **address})
        response = api.create_order(payload)
        assert response.status_code == 201
        assert response.json()["deliveryZone"] == zone

    @allure.title("Негативный сценарий: валидация payload -> 400 ({title})")
    @pytest.mark.parametrize(
        "payload_patch,title",
        [
            pytest.param({"items": []}, "пустой список items", id="empty-items"),
            pytest.param({"address": None}, "address = null", id="null-address"),
            pytest.param(
                {"items": [{"name": "", "size": "MEDIUM", "qty": 1}]},
                "пустое имя пиццы",
                id="blank-item-name",
            ),
            pytest.param(
                {"items": [{"name": "Margarita", "size": "GIANT", "qty": 1}]},
                "неизвестный размер пиццы",
                id="unknown-size",
            ),
            pytest.param(
                {"items": [{"name": "Margarita", "size": "MEDIUM", "qty": 0}]},
                "qty = 0",
                id="zero-qty",
            ),
            pytest.param(
                {"items": [{"name": "Margarita", "size": "MEDIUM", "qty": -2}]},
                "отрицательный qty",
                id="negative-qty",
            ),
            pytest.param(
                {"address": {**OUTSKIRTS_ADDRESS, "city": "  "}},
                "пустой city",
                id="blank-city",
            ),
            pytest.param(
                {"address": {**OUTSKIRTS_ADDRESS, "postcode": ""}},
                "пустой postcode",
                id="blank-postcode",
            ),
        ],
    )
    def test_create_order_validation_errors(self, api, payload_patch, title):
        payload = build_order_payload()
        payload.update(payload_patch)

        response = api.create_order(payload)

        assert response.status_code == 400
        body = response.json()
        validate(body, API_ERROR_SCHEMA)
        assert body["status"] == 400
        assert body["message"]

    @allure.title("Негативный сценарий: некорректный JSON в теле -> 400")
    def test_create_order_malformed_json(self, api):
        response = api.session.post(
            f"{api.base_url}/orders", data="{not a json", timeout=api.timeout
        )
        assert response.status_code == 400

    @allure.title("Границы qty: {qty} -> {expected}")
    @pytest.mark.parametrize(
        "qty,expected",
        [
            pytest.param(-1, 400, id="qty=-1"),
            pytest.param(1, 201, id="qty=1 (минимум)"),
            pytest.param(10000, 201, id="qty=10000 (большое значение)"),
        ],
    )
    def test_qty_boundaries(self, api, qty, expected):
        payload = build_order_payload(items=[{"name": "Margarita", "size": "SMALL", "qty": qty}])

        response = api.create_order(payload)

        assert response.status_code == expected
        if expected == 201:
            assert response.json()["totalAmount"] == pytest.approx(8.00 * qty)

    @allure.title("Границы длины строк: {field} длиной {length} -> {expected}")
    @pytest.mark.parametrize(
        "field,length,expected",
        [
            # лимиты колонок БД: order_items.name VARCHAR(120), orders.city VARCHAR(100)
            pytest.param("name", 120, 201, id="name=120 (максимум)"),
            pytest.param("name", 121, 400, id="name=121 (за границей)"),
            pytest.param("city", 100, 201, id="city=100 (максимум)"),
            pytest.param("city", 101, 400, id="city=101 (за границей)"),
        ],
    )
    def test_string_length_boundaries(self, api, field, length, expected):
        payload = build_order_payload()
        if field == "name":
            payload["items"] = [{"name": "n" * length, "size": "SMALL", "qty": 1}]
        else:
            payload["address"][field] = "c" * length

        response = api.create_order(payload)

        assert response.status_code == expected
