"""Validate that comprehensive docstrings were added."""

import ast
import inspect
from api import APIClient


def test_module_docstring():
    """Module must have a docstring."""
    import api
    assert api.__doc__ is not None and len(api.__doc__.strip()) > 20


def test_class_docstring():
    assert APIClient.__doc__ is not None and len(APIClient.__doc__.strip()) > 20


def test_init_docstring():
    assert APIClient.__init__.__doc__ is not None
    doc = APIClient.__init__.__doc__
    assert "base_url" in doc, "Must document base_url parameter"
    assert "api_key" in doc, "Must document api_key parameter"


def test_all_public_methods_documented():
    """Every public method must have a docstring."""
    methods = ["connect", "disconnect", "is_connected", "get", "post",
               "delete", "paginate", "batch"]
    for name in methods:
        method = getattr(APIClient, name)
        assert method.__doc__ is not None and len(method.__doc__.strip()) > 10, \
            f"Method '{name}' missing docstring"


def test_docstrings_mention_returns():
    """Key methods must document return values."""
    for name in ["get", "post", "delete", "paginate", "batch", "is_connected"]:
        doc = getattr(APIClient, name).__doc__
        has_return = "return" in doc.lower() or "Returns" in doc
        assert has_return, f"Method '{name}' must document return value"


def test_docstrings_mention_exceptions():
    """Methods that raise should document exceptions."""
    for name in ["get", "post", "delete"]:
        doc = getattr(APIClient, name).__doc__
        has_raises = "raise" in doc.lower() or "Raises" in doc or "ConnectionError" in doc
        assert has_raises, f"Method '{name}' must document ConnectionError"


def test_functionality_preserved():
    """Adding docs must not break anything."""
    client = APIClient("https://api.example.com", api_key="test")
    client.connect()
    assert client.is_connected() is True
    result = client.get("/users", params={"page": 1})
    assert result["method"] == "GET"
    assert "api.example.com" in result["url"]
    client.disconnect()
    assert client.is_connected() is False
