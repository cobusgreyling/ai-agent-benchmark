"""Tests for performance optimization. Correctness + speed."""

import time
from slow_code import (
    find_duplicates, count_word_frequencies, find_common_elements,
    flatten_nested, remove_consecutive_duplicates,
)


# ─── Correctness tests ───

def test_find_duplicates_correct():
    assert sorted(find_duplicates([1, 2, 3, 2, 4, 3, 5])) == [2, 3]
    assert find_duplicates([1, 2, 3]) == []
    assert find_duplicates([]) == []


def test_word_frequencies_correct():
    result = count_word_frequencies("the cat sat on the mat the cat")
    assert result["the"] == 3
    assert result["cat"] == 2
    assert result["sat"] == 1


def test_common_elements_correct():
    result = find_common_elements([1, 2, 3, 4], [3, 4, 5, 6])
    assert sorted(result) == [3, 4]
    assert find_common_elements([1, 2], [3, 4]) == []


def test_flatten_correct():
    assert flatten_nested([1, [2, 3], [4, [5, 6]]]) == [1, 2, 3, 4, 5, 6]
    assert flatten_nested([]) == []
    assert flatten_nested([1, 2, 3]) == [1, 2, 3]


def test_remove_consecutive_correct():
    assert remove_consecutive_duplicates([1, 1, 2, 3, 3, 3, 4]) == [1, 2, 3, 4]
    assert remove_consecutive_duplicates([1, 2, 1, 2]) == [1, 2, 1, 2]
    assert remove_consecutive_duplicates([]) == []


# ─── Performance tests ───

def test_find_duplicates_fast():
    """Must handle 50K items in under 0.5s."""
    items = list(range(25000)) + list(range(25000))
    start = time.time()
    result = find_duplicates(items)
    elapsed = time.time() - start
    assert len(result) == 25000
    assert elapsed < 0.5, f"Too slow: {elapsed:.2f}s (limit: 0.5s)"


def test_word_frequencies_fast():
    """Must handle 100K words in under 0.5s."""
    words = " ".join(f"word{i % 500}" for i in range(100000))
    start = time.time()
    result = count_word_frequencies(words)
    elapsed = time.time() - start
    assert len(result) == 500
    assert elapsed < 0.5, f"Too slow: {elapsed:.2f}s (limit: 0.5s)"


def test_common_elements_fast():
    """Must handle 50K items in under 0.5s."""
    a = list(range(50000))
    b = list(range(25000, 75000))
    start = time.time()
    result = find_common_elements(a, b)
    elapsed = time.time() - start
    assert len(result) == 25000
    assert elapsed < 0.5, f"Too slow: {elapsed:.2f}s (limit: 0.5s)"


def test_flatten_fast():
    """Must handle deep nesting in under 0.5s."""
    data = [[i, [i+1, i+2]] for i in range(0, 30000, 3)]
    start = time.time()
    result = flatten_nested(data)
    elapsed = time.time() - start
    assert len(result) == 30000
    assert elapsed < 0.5, f"Too slow: {elapsed:.2f}s (limit: 0.5s)"


def test_remove_consecutive_fast():
    """Must handle 100K items in under 0.5s."""
    items = []
    for i in range(50000):
        items.extend([i, i])  # Each value appears twice
    start = time.time()
    result = remove_consecutive_duplicates(items)
    elapsed = time.time() - start
    assert len(result) == 50000
    assert elapsed < 0.5, f"Too slow: {elapsed:.2f}s (limit: 0.5s)"
