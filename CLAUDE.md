# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **RFP (Request for Proposal) product extraction system** for Aliaxis, built using CrewAI Flow architecture. The system processes multi-language RFP documents (primarily German) to extract product specifications and match them against the Aliaxis product catalogue stored in Qdrant vector database.

**Core Workflow:**
1. Download RFP PDF from S3
2. Chunk PDF using Unstructured library with high-resolution table detection
3. Generate extraction plan for each chunk (in original document language)
4. Extract product requirements using LLM agents with Qdrant catalogue search
5. Validate and output structured product matches

## Development Commands

### Package Management (Always use uv)
```bash
# Add packages
uv add package_name

# Sync dependencies
uv sync

# Lock dependencies
uv lock
```

### Running the Flow
```bash
# Run the main RFP generation flow
crewai run

# Alternative entry points
uv run python src/aliaxis_rfp_generation/main.py
```

### Visualization
```bash
# Generate flow diagram
crewai plot
```

## Architecture

### Flow-Based Design (Not Traditional Crew)

This project uses **CrewAI Flow** architecture (defined in `main.py`), not the traditional crew-based structure. The main flow is `RFPGenerationFlow`:

```python
class RFPGenerationFlow(Flow[RfpGenerationState]):
    @start()
    def analyze_chunks(self):
        # Creates agents directly in flow steps
        # Uses Qdrant tool for catalogue search
```

**Key Pattern:** Agents are created **inside flow methods** using `Agent()` class directly, not defined in YAML files. The flow uses:
- LLM planning agent (Claude Haiku) for extraction strategy
- LLM extraction agent (Claude Sonnet) with Qdrant search tool
- Direct agent instantiation (not crew-based)

### State Management

```python
class RfpGenerationState(BaseModel):
    rfp_path_s3_uri: str  # S3 path to RFP PDF
    extraction_plan: str  # Generated extraction strategy
    extraction_results: str  # Final extraction output
```

State flows between methods via `self.state` and persists throughout execution.

### Multi-Language Processing Architecture

**Critical Design Principle:** The system preserves the original document language throughout the entire pipeline.

**Language Flow:**
1. **Language Detection**: PDF language detected using `LanguageDetector` utility
2. **Plan Generation**: Uses `PLAN_GENERATION_PROMPT` which generates the entire extraction strategy in the document's native language (e.g., German)
3. **Extraction**: Uses `EXTRACTION_TASK_PROMPT` to extract products using terminology in original language
4. **Catalogue Search**: Qdrant searches use native language queries (critical for matching German products)

**Why This Matters:**
- Technical terms don't translate well (e.g., "Muffe", "Schweißfittings")
- Catalogue is indexed in German
- Search quality degrades significantly if queries are translated
- Specifications must preserve exact original terminology

### PDF Chunking Architecture

**Component:** `ChunkPdf` class in `utils/unstructured_chunking.py`

**Processing Pipeline:**
1. Download PDF from S3 using `download_s3_file()`
2. Detect language using `LanguageDetector`
3. Partition PDF with Unstructured library:
   - Strategy: `hi_res` (high-resolution OCR)
   - Table detection: `infer_table_structure=True`
   - Image extraction: Enabled for tables and images
4. Chunk using `chunk_by_title()`:
   - Max chars: 3500
   - New chunk after: 2500
   - Combine under: 500
   - Overlap: 600 chars
5. Convert HTML tables to Markdown using `markdownify`
6. Save chunks as JSON files in `tmp/chunks/`

**Chunk Metadata Structure:**
```json
{
  "chunk_text": "...",
  "chunk_index": 0,
  "document_name": "...",
  "chunk_metadata": {
    "filename": "...",
    "page_number": 1,
    "languages": ["deu"],
    "text_as_markdown": "..."  // If chunk contains table
  }
}
```

**Important:** Base64 images are excluded from saved chunks to reduce storage size.

### Qdrant Vector Database Integration

**Client:** `QdrantVectorClient` in `clients/qdrant_client.py`

**Search Architecture:**
- Embeddings: OpenAI `text-embedding-3-large` (3072 dimensions)
- Collection: Set via `QDRANT_COLLECTION_NAME` environment variable
- Metadata Filters: Supports filtering by document name, page range, product families, material types, section type, content type

**Tool for Agents:** `QdrantSearchTool` in `tools/qdrant_search_tool.py`
- Used by extraction agents to search Aliaxis catalogue
- Supports semantic search with extensive metadata filtering
- Returns formatted results with scores and metadata

**Search Pattern in Flow:**
```python
qdrant_tool = QdrantVectorSearchTool(
    qdrant_config=QdrantConfig(
        qdrant_url=os.getenv("QDRANT_URL"),
        qdrant_api_key=os.getenv("QDRANT_KEY"),
        collection_name=os.getenv("QDRANT_COLLECTION_NAME"),
    )
)

agent = Agent(
    role="...",
    tools=[qdrant_tool],
    llm=llm_extraction
)
```

### Prompt Template Architecture

**Location:** `prompt_templates.py`

**Two Main Prompts:**

1. **`PLAN_GENERATION_PROMPT`**: Generates a detailed extraction strategy
   - Analyzes chunk structure and content
   - Creates language-specific extraction rules
   - Defines search query patterns in native language
   - **Must output entire plan in document's language**
   - 10 sections covering: overview, item identification, extraction strategy, requirement interpretation, normalization, search approach, validation, workflow, special considerations, output format

2. **`EXTRACTION_TASK_PROMPT`**: Executes extraction following the plan
   - Takes plan + chunk as input
   - Uses Qdrant search tool for catalogue matching
   - Outputs structured product matches with confidence scores
   - Format: ITEM / DESCRIPTION / REQUIREMENTS / CRITICALITY / SEARCHES / MATCH_STATUS / CONFIDENCE / MATCHED_PRODUCT / COMPARISON / GAPS / REASONING / RECOMMENDATION

**Design Pattern:** Two-phase approach (plan then execute) ensures consistent, thorough extraction across varying document structures.

### Guardrails (Validation)

**Component:** `guardrail.py`

**Function:** `validate_pydantic_output(expected_model)`
- Creates validators for Pydantic model outputs
- Validates agent results against expected schemas
- Returns `(is_valid, data_or_error_message)` tuple
- Used to ensure structured outputs match expected formats

**Usage Pattern:**
```python
validator = validate_pydantic_output(RFPExtraction)
is_valid, result = validator(agent_output)
```

## Crew Structure (Legacy/Reference)

**Note:** The `crews/extraction_agent/` directory contains a hierarchical crew setup that is **not currently used** in the main flow. This uses the traditional CrewAI pattern with:
- YAML-based agent definitions (`config/agents.yaml`)
- YAML-based task definitions (`config/tasks.yaml`)
- Three agents: planner, extractor, validator
- Hierarchical process with manager agent
- Planning enabled

This crew could be integrated into the flow but is currently dormant.

## Key Utilities

### S3 Integration
**Module:** `utils/s3.py`
- Downloads files from S3 to local filesystem
- Required for RFP PDF access

### Language Detection
**Module:** `utils/detect_language.py`
- Detects language from PDF content
- Returns language codes for Unstructured processing

### OpenAI Clients
**Modules:** `clients/openai_client.py`, `clients/openai_embedding_client.py`
- Wrappers for OpenAI API interactions
- Used for embeddings and completions

## Environment Variables Required

```bash
# Anthropic (for LLM agents)
ANTHROPIC_API_KEY=...

# OpenAI (for embeddings)
OPENAI_API_KEY=...

# Qdrant Vector Database
QDRANT_URL=...
QDRANT_KEY=...
QDRANT_COLLECTION_NAME=...

# AWS S3 (for PDF downloads)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_DEFAULT_REGION=...
```

Store these in `.env` file at project root.

## Output Artifacts

### Chunks
**Location:** `tmp/chunks/`
- Format: `{document_name}_chunk_{index}.json`
- Contains chunk text, metadata, and markdown tables

### Extraction Plans
**Location:** `tmp/extraction_plan.md`
- Markdown document with extraction strategy
- Written in document's native language
- Generated by plan generation LLM

### Validation Results
**Location:** `validated_products.md` (if using extraction crew)
- Structured product matches
- Validation status and confidence scores

## Project Structure Notes

```
src/aliaxis_rfp_generation/
├── main.py                    # Flow orchestration (ENTRY POINT)
├── prompt_templates.py        # Plan + extraction prompts
├── guardrail.py              # Pydantic validation
├── crews/
│   ├── extraction_agent/     # Hierarchical crew (not currently used)
│   └── poem_crew/            # Example crew (boilerplate)
├── tools/
│   ├── qdrant_search_tool.py # Catalogue search tool
│   ├── chunk_reader_tool.py  # Reads saved chunks
│   └── semantic_analysis_tool.py
├── clients/
│   ├── qdrant_client.py      # Qdrant operations
│   └── openai_*.py           # OpenAI wrappers
└── utils/
    ├── unstructured_chunking.py  # PDF chunking
    ├── s3.py                     # S3 downloads
    └── detect_language.py        # Language detection
```

## Development Workflow

1. **Modify PDF source:** Update `rfp_path_s3_uri` in `RfpGenerationState`
2. **Adjust chunking:** Modify parameters in `ChunkPdf.chunk_pdf()`
3. **Refine prompts:** Edit `PLAN_GENERATION_PROMPT` or `EXTRACTION_TASK_PROMPT`
4. **Change LLM models:** Update model names in `main.py` flow steps
5. **Add metadata filters:** Extend `QdrantSearchInput` in `qdrant_search_tool.py`
6. **Run flow:** `crewai run` or `uv run python src/aliaxis_rfp_generation/main.py`
7. **Check outputs:** Review `tmp/chunks/` and `tmp/extraction_plan.md`

## Important Patterns

### LLM Initialization in Flow
```python
llm_planning = LLM(
    model="anthropic/claude-haiku-4-5",
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    temperature=0.3,
    max_tokens=4096,
)
```

### Agent Creation in Flow
```python
agent = Agent(
    role="...",
    goal="...",
    backstory="...",
    verbose=True,
    tools=[self.qdrant_tool],
    llm=llm_extraction,
)
result = agent.kickoff(task_prompt)
```

### Accessing Flow State
```python
self.state.extraction_plan = response
chunk_data = self.state.some_field
return self.state.model_dump()  # Return state as dict
```

## Testing Strategy

The project includes a `tests/` directory but no active test files. When adding tests:
- Add test dependencies via `uv add --dev pytest`
- Test chunking independently from flow
- Test Qdrant search tool with mock responses
- Validate prompt outputs against expected schemas
- Run via `uv run pytest`
