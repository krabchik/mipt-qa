# Тестовые данные

VALID_ADDRESS = {
    "city": "Amsterdam",
    "street": "Damrak",
    "house": "1",
    "apartment": "12",
    "postcode": "1012AB", # зона CENTER начинется с 10
}

OUTSKIRTS_ADDRESS = {**VALID_ADDRESS, "postcode": "3050AA"} # вторая зона

VALID_ITEMS = [
    {"name": "Margarita", "size": "MEDIUM", "qty": 2},
    {"name": "Pepperoni", "size": "LARGE", "qty": 1},
]

# Цены из доменной политики OrderPricingPolicy
UNIT_PRICES = {"SMALL": 8.00, "MEDIUM": 10.00, "LARGE": 12.00}

ORDER_STATUSES = ["CREATED", "PAID", "COOKING", "OUT_FOR_DELIVERY", "DELIVERED", "CANCELLED"]

# Чтоб довести заказ до нужного статуса
PATH_TO_STATUS = {
    "CREATED": (),
    "PAID": ("PAID",),
    "COOKING": ("PAID", "COOKING"),
    "OUT_FOR_DELIVERY": ("PAID", "COOKING", "OUT_FOR_DELIVERY"),
    "DELIVERED": ("PAID", "COOKING", "OUT_FOR_DELIVERY", "DELIVERED"),
}

# Причина отмены/удаления заказа
CANCEL_REASON = "Пользователь сообщил об ошибочном заказе"

# Допустимые переходы из OrderStatusTransitionPolicy
ALLOWED_TRANSITIONS = {
    "CREATED": {"PAID", "CANCELLED"},
    "PAID": {"COOKING", "CANCELLED"},
    "COOKING": {"OUT_FOR_DELIVERY", "CANCELLED"},
    "OUT_FOR_DELIVERY": {"DELIVERED"},
    "DELIVERED": set(),
    "CANCELLED": set(),
}


def expected_total(items) -> float:
    return round(sum(UNIT_PRICES[i["size"]] * i["qty"] for i in items), 2)


def build_order_payload(address=None, items=None) -> dict:
    return {
        "address": dict(VALID_ADDRESS) if address is None else address,
        "items": [dict(i) for i in VALID_ITEMS] if items is None else items,
    }
