"""Validate that type annotations were added correctly."""

import ast
import inspect
from untyped import merge_configs, chunk_list, deep_get, retry, Registry


def test_merge_configs_has_annotations():
    sig = inspect.signature(merge_configs)
    for param in ["base", "override"]:
        assert sig.parameters[param].annotation != inspect.Parameter.empty, \
            f"merge_configs: parameter '{param}' missing type annotation"
    assert sig.return_annotation != inspect.Signature.empty, \
        "merge_configs: missing return type annotation"


def test_chunk_list_has_annotations():
    sig = inspect.signature(chunk_list)
    for param in ["items", "size"]:
        assert sig.parameters[param].annotation != inspect.Parameter.empty, \
            f"chunk_list: parameter '{param}' missing type annotation"
    assert sig.return_annotation != inspect.Signature.empty


def test_deep_get_has_annotations():
    sig = inspect.signature(deep_get)
    for param in ["data", "path"]:
        assert sig.parameters[param].annotation != inspect.Parameter.empty, \
            f"deep_get: parameter '{param}' missing type annotation"
    assert sig.return_annotation != inspect.Signature.empty


def test_retry_has_annotations():
    sig = inspect.signature(retry)
    assert sig.parameters["func"].annotation != inspect.Parameter.empty
    assert sig.return_annotation != inspect.Signature.empty


def test_registry_methods_annotated():
    for method_name in ["register", "get", "list_names", "count", "clear"]:
        method = getattr(Registry, method_name)
        sig = inspect.signature(method)
        assert sig.return_annotation != inspect.Signature.empty, \
            f"Registry.{method_name}: missing return type annotation"


def test_registry_init_annotated():
    """__init__ should have return -> None."""
    sig = inspect.signature(Registry.__init__)
    assert sig.return_annotation is None or sig.return_annotation != inspect.Signature.empty


def test_functions_still_work():
    """Type annotations must not break functionality."""
    assert merge_configs({"a": 1}, {"b": 2}) == {"a": 1, "b": 2}
    assert chunk_list([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert deep_get({"a": {"b": 3}}, "a.b") == 3
    assert deep_get({"a": 1}, "x.y", "default") == "default"


def test_registry_still_works():
    r = Registry()
    r.register("foo", 42)
    assert r.get("foo") == 42
    assert r.count() == 1
    assert r.list_names() == ["foo"]
    r.clear()
    assert r.count() == 0


def test_no_any_overuse():
    """Type annotations should be specific, not just 'Any' everywhere."""
    with open("untyped.py") as f:
        source = f.read()
    any_count = source.count(": Any") + source.count("-> Any")
    assert any_count <= 3, f"Too many 'Any' annotations ({any_count}). Be more specific."
