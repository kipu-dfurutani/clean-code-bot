"""Calculator module demonstrating clean SOLID-compliant design.

This module provides a set of arithmetic operations accessed through a
unified ``calculate`` function.  Each operation is encapsulated behind
the ``Operation`` protocol, following the Open/Closed Principle — new
operations can be added without modifying existing code.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Protocol


class OperationError(Exception):
    """Raised when an arithmetic operation cannot be completed."""


class Operation(Protocol):
    """Strategy interface for a single arithmetic operation."""

    def execute(self, a: float, b: float) -> float: ...


class Add:
    """Return the sum of two numbers."""

    def execute(self, a: float, b: float) -> float:
        return a + b


class Subtract:
    """Return the difference of two numbers."""

    def execute(self, a: float, b: float) -> float:
        return a - b


class Multiply:
    """Return the product of two numbers."""

    def execute(self, a: float, b: float) -> float:
        return a * b


class Divide:
    """Return the quotient of two numbers.

    Raises
    ------
    OperationError
        If the divisor is zero.
    """

    def execute(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Division by zero")
        return a / b


class Power:
    """Return *a* raised to the power of *b*."""

    def execute(self, a: float, b: float) -> float:
        return a ** b


class SquareRoot:
    """Return the square root of *a*.

    Raises
    ------
    OperationError
        If *a* is negative.
    """

    def execute(self, a: float, b: float) -> float:
        if a < 0:
            raise OperationError("Square root of a negative number")
        return math.sqrt(a)


class Modulo:
    """Return the remainder of *a* divided by *b*.

    Raises
    ------
    OperationError
        If *b* is zero.
    """

    def execute(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Modulo by zero")
        return a % b


OPERATIONS: dict[str, Operation] = {
    "add": Add(),
    "sub": Subtract(),
    "mul": Multiply(),
    "div": Divide(),
    "pow": Power(),
    "sqrt": SquareRoot(),
    "mod": Modulo(),
}


def calculate(a: float, b: float, op_name: str) -> float:
    """Perform the named arithmetic operation on *a* and *b*.

    Parameters
    ----------
    a, b:
        Numeric operands.
    op_name:
        Key identifying the operation (e.g. ``"add"``, ``"div"``).

    Returns
    -------
    float
        The result of the operation.

    Raises
    ------
    ValueError
        If *op_name* is not a recognised operation.
    OperationError
        If the operation's preconditions are violated (e.g. division by zero).
    """
    operation = OPERATIONS.get(op_name)
    if operation is None:
        raise ValueError(f"Unknown operation: {op_name!r}")
    return operation.execute(a, b)


@dataclass(frozen=True)
class CalculationRequest:
    """Immutable value object representing a single calculation."""

    a: float
    b: float
    operation: str


def process_batch(requests: list[CalculationRequest]) -> list[float]:
    """Execute a batch of calculations, logging errors to stderr.

    Parameters
    ----------
    requests:
        Ordered list of calculation requests.

    Returns
    -------
    list[float]
        Results for all *successful* calculations (failed ones are skipped).
    """
    results: list[float] = []
    for req in requests:
        try:
            results.append(calculate(req.a, req.b, req.operation))
        except (ValueError, OperationError) as exc:
            import sys

            print(f"Skipping {req}: {exc}", file=sys.stderr)
    return results


if __name__ == "__main__":
    sample_requests = [
        CalculationRequest(10, 5, "add"),
        CalculationRequest(10, 0, "div"),
        CalculationRequest(-4, 0, "sqrt"),
        CalculationRequest(7, 3, "mod"),
        CalculationRequest(2, 8, "pow"),
    ]

    results = process_batch(sample_requests)
    print(results)
