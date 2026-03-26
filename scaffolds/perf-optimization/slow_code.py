"""Functions with performance problems. Optimize without changing behaviour."""


def find_duplicates(items: list) -> list:
    """Find duplicate items in a list. O(n²) — should be O(n)."""
    duplicates = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j] and items[i] not in duplicates:
                duplicates.append(items[i])
    return duplicates


def count_word_frequencies(text: str) -> dict[str, int]:
    """Count word frequencies. Rebuilds list every lookup — should use dict."""
    words = text.lower().split()
    unique_words = []
    counts = []
    for word in words:
        found = False
        for i, uw in enumerate(unique_words):
            if uw == word:
                counts[i] += 1
                found = True
                break
        if not found:
            unique_words.append(word)
            counts.append(1)
    return dict(zip(unique_words, counts))


def find_common_elements(list_a: list, list_b: list) -> list:
    """Find elements in both lists. O(n*m) — should use sets."""
    common = []
    for item in list_a:
        for other in list_b:
            if item == other and item not in common:
                common.append(item)
    return common


def flatten_nested(data: list) -> list:
    """Flatten nested lists. Uses repeated concatenation — should use extend."""
    result = []
    for item in data:
        if isinstance(item, list):
            result = result + flatten_nested(item)  # Creates new list each time
        else:
            result = result + [item]  # Creates new list for single item
    return result


def remove_consecutive_duplicates(items: list) -> list:
    """Remove consecutive duplicates. Pops from front — O(n²)."""
    if not items:
        return []
    result = list(items)  # copy
    i = 1
    while i < len(result):
        if result[i] == result[i - 1]:
            result.pop(i)  # O(n) operation inside O(n) loop
        else:
            i += 1
    return result
