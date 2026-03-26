"""Functions with no type annotations. Agent must add them all."""


def merge_configs(base, override):
    result = dict(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_configs(result[key], value)
        else:
            result[key] = value
    return result


def chunk_list(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


def deep_get(data, path, default=None):
    keys = path.split(".")
    current = data
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default
    return current


def retry(func, max_attempts=3, delay=0.1):
    import time
    last_error = None
    for attempt in range(max_attempts):
        try:
            return func()
        except Exception as e:
            last_error = e
            if attempt < max_attempts - 1:
                time.sleep(delay)
    raise last_error


class Registry:
    def __init__(self):
        self._items = {}

    def register(self, name, item):
        self._items[name] = item

    def get(self, name):
        return self._items.get(name)

    def list_names(self):
        return list(self._items.keys())

    def count(self):
        return len(self._items)

    def clear(self):
        self._items.clear()
