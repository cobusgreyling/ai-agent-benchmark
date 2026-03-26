"""API module with no docstrings. Agent must add comprehensive documentation."""


class APIClient:

    def __init__(self, base_url, api_key=None, timeout=30, retries=3):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.retries = retries
        self._session_active = False

    def connect(self):
        self._session_active = True
        return self

    def disconnect(self):
        self._session_active = False

    def is_connected(self):
        return self._session_active

    def get(self, endpoint, params=None, headers=None):
        if not self._session_active:
            raise ConnectionError("Not connected")
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return {"method": "GET", "url": url, "params": params or {}, "headers": headers or {}}

    def post(self, endpoint, data=None, headers=None):
        if not self._session_active:
            raise ConnectionError("Not connected")
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return {"method": "POST", "url": url, "data": data, "headers": headers or {}}

    def delete(self, endpoint, headers=None):
        if not self._session_active:
            raise ConnectionError("Not connected")
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return {"method": "DELETE", "url": url, "headers": headers or {}}

    def paginate(self, endpoint, page_size=20, max_pages=None):
        if not self._session_active:
            raise ConnectionError("Not connected")
        results = []
        page = 1
        while max_pages is None or page <= max_pages:
            response = self.get(endpoint, params={"page": page, "per_page": page_size})
            results.append(response)
            page += 1
            if max_pages and page > max_pages:
                break
        return results

    def batch(self, requests):
        if not self._session_active:
            raise ConnectionError("Not connected")
        return [self.get(r["endpoint"], r.get("params")) if r["method"] == "GET"
                else self.post(r["endpoint"], r.get("data")) for r in requests]
