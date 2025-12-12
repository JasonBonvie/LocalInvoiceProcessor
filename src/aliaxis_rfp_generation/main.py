#!/usr/bin/env python
"""Main entry point for CrewAI run command."""

import os
from pathlib import Path
from aliaxis_rfp_generation.flows.reconciliation_flow import ReconciliationFlow
from aliaxis_rfp_generation.reconciliation_types import ReconciliationState


def kickoff():
    """Entry point for crewai run command."""

    # Check for sample files or use defaults
    samples_dir = Path("samples")

    # Default to sample PNG files if they exist
    po_sample = samples_dir / "Example Data PO.png"
    invoice_sample = samples_dir / "Example Invoice.png"

    if po_sample.exists() and invoice_sample.exists():
        po_path = str(po_sample)
        invoice_path = str(invoice_sample)
        print("\n📄 Using sample documents from samples/ directory")
    else:
        # Look for any PO and Invoice in the current directory
        print("\n⚠️ Sample files not found. Looking for documents...")

        # You can customize these paths
        po_path = os.getenv("PO_PATH", "purchase_order.pdf")
        invoice_path = os.getenv("INVOICE_PATH", "invoice.pdf")

    # Create initial state
    initial_state = ReconciliationState(
        po_path=po_path,
        invoice_path=invoice_path,
        tolerance_percentage=float(os.getenv("TOLERANCE_PERCENTAGE", "0.05")),
        tolerance_absolute=float(os.getenv("TOLERANCE_ABSOLUTE", "100.0")),
        tolerance_rule=os.getenv("TOLERANCE_RULE", "whichever_is_lower")
    )

    print(f"\n📋 Configuration:")
    print(f"   PO Document: {po_path}")
    print(f"   Invoice Document: {invoice_path}")
    print(f"   Tolerance: {initial_state.tolerance_percentage*100}% or ${initial_state.tolerance_absolute}")
    print(f"   Rule: {initial_state.tolerance_rule}")

    # Create and run flow
    print(f"\n🚀 Starting reconciliation flow...")
    flow = ReconciliationFlow(initial_state=initial_state)
    result = flow.kickoff()

    print("\n✅ Flow completed successfully!")

    return result


def run():
    """Alias for kickoff - for backward compatibility."""
    return kickoff()


def plot():
    """Plot the flow structure."""
    from aliaxis_rfp_generation.flows.reconciliation_flow import ReconciliationFlow
    from aliaxis_rfp_generation.reconciliation_types import ReconciliationState

    # Create a minimal state for plotting
    initial_state = ReconciliationState(
        po_path="samples/Example Data PO.png",
        invoice_path="samples/Example Invoice.png"
    )

    flow = ReconciliationFlow(initial_state=initial_state)
    flow.plot()


if __name__ == "__main__":
    kickoff()
