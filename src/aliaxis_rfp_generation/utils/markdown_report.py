"""Simple markdown report generation for PO/Invoice reconciliation."""

from datetime import datetime
from typing import Optional
from pathlib import Path

from aliaxis_rfp_generation.reconciliation_types import ReconciliationState
from aliaxis_rfp_generation.config.tolerance import format_currency, format_percentage


def generate_reconciliation_report(
    state: ReconciliationState,
    output_path: Optional[str] = None
) -> str:
    """Generate a simple markdown reconciliation report."""
    lines = []

    # Header
    lines.append("# PO and Invoice Reconciliation Report")
    lines.append("")
    lines.append(f"**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")

    # Document Summary
    if state.po_data and state.invoice_data:
        lines.append("## Document Summary")
        lines.append(f"- **PO Number**: {state.po_data.po_number}")
        lines.append(f"- **Invoice Number**: {state.invoice_data.invoice_number}")
        lines.append(f"- **Vendor**: {state.po_data.vendor}")
        lines.append("")

        # Financial Summary
        lines.append("## Financial Summary")
        lines.append("| Item | PO | Invoice | Difference |")
        lines.append("|------|----|---------|------------|")
        lines.append(f"| Total | {format_currency(state.po_data.total)} | {format_currency(state.invoice_data.total)} | {format_currency(abs(state.invoice_data.total - state.po_data.total))} |")
        lines.append("")

        # Discrepancies
        if state.discrepancies:
            lines.append("## Discrepancies")
            lines.append("")
            for disc in state.discrepancies:
                status = "✅" if disc.within_tolerance else "❌"
                lines.append(f"### {status} {disc.field}")
                lines.append(f"- **PO Value**: {disc.po_value}")
                lines.append(f"- **Invoice Value**: {disc.invoice_value}")
                lines.append(f"- **Difference**: {disc.difference}")
                if disc.percentage_diff:
                    lines.append(f"- **Percentage**: {format_percentage(disc.percentage_diff)}")
                lines.append(f"- **Severity**: {disc.severity}")
                lines.append("")
        else:
            lines.append("## Discrepancies")
            lines.append("✅ No discrepancies found - Perfect match!")
            lines.append("")

        # Remediation
        if state.remediation_suggestions:
            lines.append("## Remediation Suggestions")
            lines.append("")
            for suggestion in state.remediation_suggestions:
                lines.append(f"### {suggestion.action} ({suggestion.priority} Priority)")
                lines.append(f"**Reasoning**: {suggestion.reasoning}")
                if suggestion.steps:
                    lines.append("**Steps**:")
                    for step in suggestion.steps:
                        lines.append(f"- {step}")
                lines.append("")

        # Tolerance
        lines.append("## Tolerance Configuration")
        lines.append(f"- **Percentage**: {format_percentage(state.tolerance_percentage)}")
        lines.append(f"- **Absolute**: {format_currency(state.tolerance_absolute)}")
        lines.append(f"- **Rule**: {state.tolerance_rule.replace('_', ' ').title()}")

    report = "\n".join(lines)

    # Save if path provided
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(report)

    return report
