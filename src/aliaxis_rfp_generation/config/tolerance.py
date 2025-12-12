"""Simple tolerance configuration for PO and Invoice reconciliation."""

from typing import Literal


def is_within_tolerance(
    po_value: float,
    invoice_value: float,
    tolerance_percentage: float = 0.05,
    tolerance_absolute: float = 100.0,
    rule: str = "whichever_is_lower"
) -> tuple[bool, float]:
    """Check if difference is within tolerance.

    Returns:
        Tuple of (within_tolerance, difference)
    """
    difference = abs(invoice_value - po_value)
    percentage_tolerance = abs(po_value * tolerance_percentage)

    if rule == "whichever_is_lower":
        tolerance = min(percentage_tolerance, tolerance_absolute)
    else:
        tolerance = max(percentage_tolerance, tolerance_absolute)

    return difference <= tolerance, difference


def get_severity(percentage_diff: float) -> Literal["HIGH", "MEDIUM", "LOW", "INFO"]:
    """Determine severity based on percentage difference."""
    abs_diff = abs(percentage_diff)
    if abs_diff > 0.10:
        return "HIGH"
    elif abs_diff > 0.05:
        return "MEDIUM"
    elif abs_diff > 0.02:
        return "LOW"
    return "INFO"


def format_currency(amount: float) -> str:
    """Format amount as currency."""
    return f"${amount:,.2f}"


def format_percentage(value: float) -> str:
    """Format decimal as percentage."""
    return f"{value * 100:.1f}%"


def calculate_percentage_difference(original: float, new: float) -> float:
    """Calculate percentage difference."""
    if original == 0:
        return 0.0 if new == 0 else 1.0
    return (new - original) / original
