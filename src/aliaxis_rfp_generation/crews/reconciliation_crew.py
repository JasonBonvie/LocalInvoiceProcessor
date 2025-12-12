"""Reconciliation Crew for extracting and reconciling PO and Invoice data."""

from crewai import Agent, Crew, Task, Process, LLM
from crewai.project import CrewBase, agent, task, crew


@CrewBase
class ReconciliationCrew:
    """Crew for extracting and reconciling PO and Invoice documents."""

    def __init__(self, llm: LLM = None):
        """Initialize the crew with an optional LLM."""
        self.llm = llm

    @agent
    def financial_document_analyst(self) -> Agent:
        return Agent(
            role="Financial Document Analyst",
            goal="Extract and structure all financial data from POs and Invoices with 100% accuracy, ensuring every line item, amount, and reference number is captured correctly",
            backstory="""You are a senior financial analyst with 15+ years of experience in accounts payable and procurement.
            You have processed thousands of purchase orders and invoices across various industries.
            Your expertise includes:
            - Understanding different invoice and PO formats from various ERP systems
            - Identifying line items, SKUs, and product descriptions accurately
            - Extracting financial totals, taxes, and shipping charges
            - Recognizing vendor information and payment terms
            - Catching discrepancies and unusual patterns in financial documents

            You are meticulous about accuracy and never miss important details.""",
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
        )

    @agent
    def financial_reconciliation_specialist(self) -> Agent:
        return Agent(
            role="Financial Reconciliation Specialist",
            goal="Identify discrepancies between PO and Invoice data, apply tolerance rules accurately, and suggest practical remediation strategies that balance vendor relationships with financial controls",
            backstory="""You are a senior accounts payable specialist with 20+ years of experience in financial reconciliation.
            You have handled complex vendor disputes, pricing discrepancies, and invoice reconciliation for Fortune 500 companies.

            Your expertise includes:
            - Identifying and categorizing financial discrepancies
            - Understanding common causes of PO/Invoice mismatches
            - Applying appropriate tolerance thresholds based on business rules
            - Recommending practical remediation actions that consider:
              * Vendor relationships
              * Compliance requirements
              * Cost-benefit analysis
              * Audit trail requirements
            - Escalating high-risk discrepancies appropriately

            You are thorough, fair, and always provide actionable recommendations.""",
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def extract_po_data_task(self) -> Task:
        return Task(
            description="""Extract all Purchase Order information from the provided document elements.

Document elements:
{po_document_elements}

You must return a JSON object that matches this exact schema:
{po_schema}

Important:
- All field names must match the schema exactly (use snake_case)
- All monetary values must be numeric (remove $ and commas)
- Extract data from tables if present
- Calculate line item totals (quantity * unit_price) if not provided
- Calculate subtotal (sum of line items) if not explicitly provided

Return ONLY valid JSON, no additional text or markdown formatting.""",
            expected_output="A valid JSON object matching the POData schema with all required fields",
            agent=self.financial_document_analyst(),
        )

    @task
    def extract_invoice_data_task(self) -> Task:
        return Task(
            description="""Extract all Invoice information from the provided document elements.

Document elements:
{invoice_document_elements}

You must return a JSON object that matches this exact schema:
{invoice_schema}

Important:
- All field names must match the schema exactly (use snake_case)
- All monetary values must be numeric (remove $ and commas)
- Extract data from tables if present
- Calculate line item totals (quantity * unit_price) if not provided
- Calculate subtotal (sum of line items) if not explicitly provided
- Do NOT include fields not in the schema (like contact_information, billing_address, etc.)

Return ONLY valid JSON, no additional text or markdown formatting.""",
            expected_output="A valid JSON object matching the InvoiceData schema with all required fields",
            agent=self.financial_document_analyst(),
            context=[self.extract_po_data_task()],
        )

    @task
    def reconcile_documents_task(self) -> Task:
        return Task(
            description="""Compare the extracted PO and Invoice data to identify discrepancies.

Use the PO data and Invoice data from the previous extraction tasks.

Tolerance Configuration:
- Percentage: {tolerance_percentage}%
- Absolute: ${tolerance_absolute}
- Rule: {tolerance_rule}

Analyze:
- Line item matches (by description or SKU)
- Quantity differences
- Unit price differences
- Line total differences
- Financial totals (subtotal, tax, shipping, total)
- Missing items in invoice
- New items in invoice not in PO

Apply tolerance rules to determine if discrepancies are acceptable.
Generate remediation suggestions based on the severity and type of discrepancies found.

Return a JSON object with:
- discrepancies: List of all discrepancies found with fields: field, po_value, invoice_value, difference, percentage_diff, severity, within_tolerance
- remediation_suggestions: List of suggested actions with fields: action, reasoning, priority, steps, alternative_actions""",
            expected_output="A JSON object with discrepancies and remediation_suggestions arrays",
            agent=self.financial_reconciliation_specialist(),
            context=[self.extract_po_data_task(), self.extract_invoice_data_task()],
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Reconciliation Crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
