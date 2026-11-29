import requests

import config


# HTTP-клиент API пиццы
class OrdersApiClient:
    def __init__(self, base_url: str = config.BASE_URL, timeout: float = config.TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        kwargs.setdefault("timeout", self.timeout)
        return self.session.request(method, f"{self.base_url}{path}", **kwargs)

    def create_order(self, payload) -> requests.Response:
        return self._request("POST", "/orders", json=payload)

    def get_order(self, order_id: str) -> requests.Response:
        return self._request("GET", f"/orders/{order_id}")

    def list_orders(self) -> requests.Response:
        return self._request("GET", "/orders")

    def change_status(self, order_id: str, payload) -> requests.Response:
        return self._request("PATCH", f"/orders/{order_id}/status", json=payload)

    def cancel_order(self, order_id: str, reason=None) -> requests.Response:
        params = {} if reason is None else {"reason": reason}
        return self._request("DELETE", f"/orders/{order_id}", params=params)

    def remove_order(self, order_id: str, reason=None) -> requests.Response:
        params = {} if reason is None else {"reason": reason}
        return self._request("DELETE", f"/orders/{order_id}/remove", params=params)
