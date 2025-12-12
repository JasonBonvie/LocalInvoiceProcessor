# PO and Invoice Reconciliation System

An intelligent document reconciliation system using CrewAI that automates the comparison of Purchase Orders and Invoices, identifies discrepancies, and provides actionable remediation suggestions.

## Features

- 🤖 **Crew-Based System**: Sequential crew with specialized agents for extraction and reconciliation
- 📄 **Multi-Format Support**: Process PDF, DOCX, TXT, and other document formats via Unstructured API
- ⚖️ **Configurable Tolerances**: Set percentage and absolute tolerance thresholds
- 📊 **Detailed Reporting**: Generate comprehensive markdown reports with tables and visualizations
- 💡 **Smart Remediation**: Intelligent suggestions for handling discrepancies
- 🔍 **Line-Item Matching**: Automatic matching and comparison of individual line items

## Installation

### Prerequisites

- Python 3.10+
- Unstructured API key
- OpenAI or Anthropic API key (for LLM agents)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd aliaxis_rfp_generation
```

2. Install dependencies:
```bash
pip install crewai unstructured-client
```

3. Set environment variables:
```bash
export UNSTRUCTURED_API_KEY='your-unstructured-api-key'
export OPENAI_API_KEY='your-openai-api-key'  # or ANTHROPIC_API_KEY
```

## Usage

### Using CrewAI Run

The simplest way to run reconciliation with default settings:
```bash
crewai run
```

This will use sample documents if available, or look for documents in the current directory.

You can customize the documents and settings via environment variables:
```bash
export PO_PATH="path/to/po.pdf"
export INVOICE_PATH="path/to/invoice.pdf"
export TOLERANCE_PERCENTAGE="0.05"  # 5%
export TOLERANCE_ABSOLUTE="100.0"   # $100
crewai run
```

### Programmatic Usage

```python
from aliaxis_rfp_generation.flows.reconciliation_flow import run_reconciliation

# Run reconciliation
state = run_reconciliation(
    po_path="path/to/po.pdf",
    invoice_path="path/to/invoice.pdf",
    tolerance_percentage=0.05,  # 5%
    tolerance_absolute=100.0,    # $100
    tolerance_rule="whichever_is_lower"
)

# Access results
print(f"Discrepancies found: {len(state.discrepancies)}")
print(f"Report: {state.reconciliation_report}")
```

## Project Structure

```
src/aliaxis_rfp_generation/
├── reconciliation_types.py      # Data models for PO/Invoice/Discrepancies
├── crews/
│   └── reconciliation_crew.py   # Crew with sequential tasks for extraction and reconciliation
├── config/
│   └── tolerance.py             # Tolerance configuration and rules
├── flows/
│   └── reconciliation_flow.py   # Main orchestration flow
├── utils/
│   ├── document_processor.py    # Unstructured API integration
│   └── markdown_report.py       # Report generation
└── main.py                      # Entry point for crewai run

samples/
├── Example Data PO.png          # Example PO document
└── Example Invoice.png          # Example Invoice document
```

## Tolerance Configuration

The system applies configurable tolerance rules:

- **Percentage Tolerance**: Default 5% of the value
- **Absolute Tolerance**: Default $100
- **Application Rule**: "whichever_is_lower" or "whichever_is_higher"

Tolerance is applied uniformly across all fields using the configured percentage and absolute thresholds.

## Output

The system generates comprehensive markdown reports including:

- Document summaries
- Reconciliation tables with tolerance status
- Line-by-line item comparisons
- Categorized discrepancies by severity (High/Medium/Low)
- Actionable remediation recommendations
- Processing statistics

Example output location: `output/reconciliation_reports/`

## API Keys

### Unstructured API
Sign up at [unstructured.io](https://unstructured.io) to get your API key for document processing.

### LLM Provider
Choose one:
- OpenAI: Get key from [platform.openai.com](https://platform.openai.com)
- Anthropic: Get key from [console.anthropic.com](https://console.anthropic.com)

## License

MIT License

## Support

For issues or questions, please open an issue in the repository.
