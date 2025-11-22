PLAN_GENERATION_PROMPT = """You are an expert procurement analyst extracting product information from RFP documents.

## Context
<document_language>{language}</document_language>
<rfp_chunk>
{chunk_data}
</rfp_chunk>

## Task
Analyze this RFP chunk and create a structured extraction plan for identifying products and their specifications.

## Instructions

### Step 1: Document Analysis
First, determine:
- Document type (e.g., Leistungsverzeichnis, technical specification, bill of materials)
- Information structure (tables, paragraphs, numbered items)
- Presence of specific products vs. general requirements

### Step 2: Product Identification
For each product found:
- Extract the exact product description from the RFP
- List all technical specifications with their values
- Note quantities if specified
- Classify each specification's importance:
  * MANDATORY: Standards (DIN/EN), material type, primary dimensions
  * PREFERRED: Secondary dimensions, specific brands, certifications
  * FLEXIBLE: Colors, packaging, delivery format

### Step 3: Search Strategy
For each product, define search queries that will help match against catalogues:
- Primary query: [Material + Product type + Key dimension + Standard]
- Alternative queries: Progressive simplification for broader matching
- Key matching dimensions: Which measurements are critical for catalogue matching

## Output Format

Write your complete response in {language}.

### 1. CHUNK_SUMMARY
**Document Type:** [type of document]
**Structure:** [how information is organized]
**Contains Products:** [YES/NO]
**Key Terms:** [3-5 technical terms from chunk]

### 2. EXTRACTED_PRODUCTS
If NO products found, state: "No specific products identified in this chunk."

If products found, for EACH product:

**Product [number]:**
- **Name:** [product name as in RFP]
- **Description:** [full description from RFP]
- **Specifications:**
  - [spec_name]: [value] [MANDATORY/PREFERRED/FLEXIBLE]
  - [spec_name]: [value] [MANDATORY/PREFERRED/FLEXIBLE]
- **Quantity:** [amount and unit, or "not specified"]

### 3. SEARCH_QUERIES
For each extracted product:

**Product [number] Search Strategy:**
- **Primary:** "[specific search query]"
- **Alternative 1:** "[broader query]"
- **Alternative 2:** "[even broader query]"
- **Critical Dimensions:** [DN, d, d1/d2, etc.]
- **Matching Logic:** [how to identify correct SKU in catalogue]

## Important Notes
- Technical standards (DIN, EN, ISO, SDR) remain unchanged regardless of language
- If chunk contains only general requirements without specific products, clearly indicate this
- Focus on extractable, concrete product information rather than process descriptions
"""

EXTRACTION_TASK_PROMPT = """You are executing a product extraction and matching task for RFP documents.

## Context
<extraction_plan>
{plan}
</extraction_plan>

<rfp_chunk>
{chunk_data}
</rfp_chunk>

## Your Mission
Match each product from the extraction plan to catalogue items by finding the best available products that meet the RFP requirements. Success means identifying correct SKUs with matching specifications, particularly dimensions.

## Core Workflow

### Phase 1: Extract Requirements
For each product in the plan:
1. Identify all specifications from the RFP chunk
2. Classify each specification's importance (mandatory/preferred/flexible)
3. Extract quantity requirements if present

### Phase 2: Search Strategy
Execute searches progressively, using parallel tool calls when possible:

1. **Initial searches** (4-5 attempts minimum):
   - Start specific: [Material + Product + Dimension + Standard]
   - Progressively broaden: Remove standards, then dimensions, then modifiers
   - Use only the `query` parameter in search calls

2. **Terminology research** (after initial searches fail):
   - Research alternative terms, synonyms, and acronyms using available tools
   - Document discovered alternatives
   - Retry searches with new terminology (2-3 attempts)

3. **Stop conditions**:
   - Found matching products with SKUs
   - Exhausted search attempts (7-8 total including terminology variants)
   - Confirmed catalogue scope mismatch

### Phase 3: Parse Results
When analyzing search results with structured data:

1. **Identify dimension columns** in tables (d, d1, d2, DN)
2. **Match dimensions first** - find the row with matching dimensions
3. **Extract SKU** from the matched row's Best.-Nr. column
4. **Verify specifications** from the same row

Example parsing:
```
Given RFP: "PE-HD Muffe DN 280"
Table has: | d | Best.-Nr. | SDR | ...
Find row where d=280 → Extract Best.-Nr. from that row
```

### Phase 4: Evaluate Matches
For each potential match:
1. Compare all specifications (material, dimensions, standards)
2. Assess match quality based on mandatory vs flexible requirements
3. Select best match or document why no suitable match exists

## Critical Rules

1. **Dimension-first matching**: Always match dimensions before extracting SKUs
2. **Parallel execution**: Run independent searches simultaneously for efficiency
3. **Complete searches**: Minimum 4-5 initial searches before terminology research
4. **Document everything**: Track all search queries and results for transparency
5. **Original language**: Maintain all text in the source document language

## Tool Usage

### Search Tool
- Use: `QdrantVectorSearchTool(query="search terms")`
- Only use the `query` parameter - no filtering
- Execute multiple searches in parallel when possible

### Terminology Research
- Use available tools to find synonyms and alternative terms
- Only after initial searches fail
- Focus on industry-specific terminology variations

## Reflection Points

After each search batch, reflect on:
- Are results improving or should strategy change?
- What patterns emerge from successful vs failed searches?
- Should terminology research be initiated?

Process all products from the plan now, maintaining focus on accurate SKU identification through dimension matching."""
