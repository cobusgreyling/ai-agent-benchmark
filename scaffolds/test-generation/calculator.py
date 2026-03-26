"""Calculator module — tests need to be written by the agent."""

import math


class Calculator:
    """A calculator with history tracking."""

    def __init__(self):
        self.history: list[dict] = []

    def add(self, a: float, b: float) -> float:
        result = a + b
        self._record("add", a, b, result)
        return result

    def subtract(self, a: float, b: float) -> float:
        result = a - b
        self._record("subtract", a, b, result)
        return result

    def multiply(self, a: float, b: float) -> float:
        result = a * b
        self._record("multiply", a, b, result)
        return result

    def divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        result = a / b
        self._record("divide", a, b, result)
        return result

    def power(self, base: float, exponent: float) -> float:
        result = math.pow(base, exponent)
        self._record("power", base, exponent, result)
        return result

    def sqrt(self, value: float) -> float:
        if value < 0:
            raise ValueError("Cannot take square root of negative number")
        result = math.sqrt(value)
        self._record("sqrt", value, None, result)
        return result

    def get_history(self) -> list[dict]:
        return list(self.history)

    def clear_history(self) -> None:
        self.history.clear()

    def last_result(self) -> float | None:
        if not self.history:
            return None
        return self.history[-1]["result"]

    def _record(self, operation: str, a: float, b: float | None, result: float):
        self.history.append({
            "operation": operation,
            "operands": [a] if b is None else [a, b],
            "result": result,
        })
