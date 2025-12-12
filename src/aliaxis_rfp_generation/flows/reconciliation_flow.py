"""Simplified reconciliation flow using CrewAI Flows and Crews."""

import os
import json
import re
from datetime import datetime
from pathlib import Path

from crewai import LLM
from crewai.flow import Flow, listen, start

from aliaxis_rfp_generation.reconciliation_types import ReconciliationState, POData, InvoiceData, Discrepancy, RemediationSuggestion
from aliaxis_rfp_generation.utils.document_processor import process_document
from aliaxis_rfp_generation.crews.reconciliation_crew import ReconciliationCrew
from aliaxis_rfp_generation.utils.markdown_report import generate_reconciliation_report


class ReconciliationFlow(Flow[ReconciliationState]):
    """Flow for reconciling PO and Invoice documents."""

    def __init__(self, *args, **kwargs):
        initial_state = kwargs.pop("initial_state", None)
        if initial_state is not None:
            ReconciliationFlow._temp_initial_state = initial_state
        super().__init__(*args, **kwargs)
        if hasattr(ReconciliationFlow, '_temp_initial_state'):
            delattr(ReconciliationFlow, '_temp_initial_state')

        self.llm = LLM(
            model=os.getenv("LLM_MODEL", "gpt-4"),
            temperature=0.2,
            max_tokens=4000,
        )
        self.reconciliation_crew = ReconciliationCrew(llm=self.llm)

    def _create_initial_state(self):
        if hasattr(ReconciliationFlow, '_temp_initial_state'):
            return ReconciliationFlow._temp_initial_state
        return ReconciliationState()

    def _extract_json_from_response(self, result_text: str) -> dict:
        """Extract JSON from crew response text."""
        json_match = re.search(r'\{.*\}', str(result_text), re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return json.loads(str(result_text))

    @start()
    def process_documents(self):
        """Process PO and Invoice documents."""
        print("\n📄 Processing Documents...")

        if not self.state.po_path or not self.state.invoice_path:
            raise ValueError("po_path and invoice_path are required")
        if not Path(self.state.po_path).exists() or not Path(self.state.invoice_path).exists():
            raise FileNotFoundError("PO or Invoice file not found")

        # Process documents
        po_results = process_document(self.state.po_path, document_type="po", languages=["eng"])
        invoice_results = process_document(self.state.invoice_path, document_type="invoice", languages=["eng"])

        self.state.po_elements = po_results["elements"]
        self.state.invoice_elements = invoice_results["elements"]
        self.state.reconciliation_status = "IN_PROGRESS"

        print(f"✅ Processed {len(po_results['elements'])} PO elements, {len(invoice_results['elements'])} Invoice elements")

    @listen(process_documents)
    def extract_and_reconcile(self, results):
        """Extract and reconcile using Reconciliation Crew."""
        print("\n🤖 Extracting and Reconciling with Crew...")

        # Get schemas for the crew
        po_schema = POData.model_json_schema()
        invoice_schema = InvoiceData.model_json_schema()

        # Kick off reconciliation crew with all inputs
        crew_result = self.reconciliation_crew.crew().kickoff(inputs={
            "po_document_elements": json.dumps(self.state.po_elements[:20], indent=2),
            "po_schema": json.dumps(po_schema, indent=2),
            "invoice_document_elements": json.dumps(self.state.invoice_elements[:20], indent=2),
            "invoice_schema": json.dumps(invoice_schema, indent=2),
            "tolerance_percentage": str(self.state.tolerance_percentage),
            "tolerance_absolute": str(self.state.tolerance_absolute),
            "tolerance_rule": self.state.tolerance_rule,
        })

        # Parse results from sequential tasks
        print("  Parsing extraction and reconciliation results...")
        try:
            # Get results from tasks
            if hasattr(crew_result, 'tasks_output') and len(crew_result.tasks_output) >= 3:
                # Task 0: PO extraction
                po_dict = self._extract_json_from_response(str(crew_result.tasks_output[0]))
                po_data = POData.model_validate(po_dict)
                self.state.po_data = po_data
                print(f"  ✅ Extracted PO: {po_data.po_number}")

                # Task 1: Invoice extraction
                invoice_dict = self._extract_json_from_response(str(crew_result.tasks_output[1]))
                invoice_data = InvoiceData.model_validate(invoice_dict)
                self.state.invoice_data = invoice_data
                print(f"  ✅ Extracted Invoice: {invoice_data.invoice_number}")

                # Task 2: Reconciliation
                reconciliation_dict = self._extract_json_from_response(str(crew_result.tasks_output[2]))
                # Parse discrepancies and suggestions - let Pydantic handle type coercion
                discrepancies = [
                    Discrepancy.model_validate({
                        **d,
                        "po_value": str(d.get("po_value", "")),
                        "invoice_value": str(d.get("invoice_value", "")),
                        "difference": str(d.get("difference", "")),
                        "severity": str(d.get("severity", "INFO")).upper(),
                    })
                    for d in reconciliation_dict.get("discrepancies", [])
                ]
                suggestions = [
                    RemediationSuggestion.model_validate({
                        **s,
                        "priority": str(s.get("priority", "LOW")).upper(),
                    })
                    for s in reconciliation_dict.get("remediation_suggestions", [])
                ]
                self.state.discrepancies = discrepancies
                self.state.remediation_suggestions = suggestions
                print(f"  ✅ Found {len(discrepancies)} discrepancies, {len(suggestions)} suggestions")
            else:
                # Fallback: try to parse from final output
                result_text = str(crew_result)
                # Try to extract PO and Invoice from the result
                raise ValueError("Could not parse crew results - unexpected output format")
        except Exception as e:
            raise ValueError(f"Could not parse crew results: {e}")

    @listen(extract_and_reconcile)
    def generate_report(self, reconciliation_results):
        """Generate final report."""
        print("\n📝 Generating Report...")

        self.state.reconciliation_status = "COMPLETE"
        self.state.processed_at = datetime.now()

        output_dir = Path("output/reconciliation_reports")
        output_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        po_name = Path(self.state.po_path).stem
        inv_name = Path(self.state.invoice_path).stem
        report_path = output_dir / f"reconciliation_{po_name}_{inv_name}_{timestamp}.md"

        report = generate_reconciliation_report(self.state, output_path=str(report_path))
        self.state.reconciliation_report = report

        print(f"✅ Report saved to: {report_path}")
        print(f"\n📊 Status: {'✅ APPROVED' if all(d.within_tolerance for d in self.state.discrepancies) else '⚠️ REVIEW NEEDED'}")


def run_reconciliation(
    po_path: str,
    invoice_path: str,
    tolerance_percentage: float = 0.05,
    tolerance_absolute: float = 100.0,
    tolerance_rule: str = "whichever_is_lower"
) -> ReconciliationState:
    """Run a PO/Invoice reconciliation."""
    initial_state = ReconciliationState(
        po_path=po_path,
        invoice_path=invoice_path,
        tolerance_percentage=tolerance_percentage,
        tolerance_absolute=tolerance_absolute,
        tolerance_rule=tolerance_rule
    )
    flow = ReconciliationFlow(initial_state=initial_state)
    flow.kickoff()
    return flow.state
