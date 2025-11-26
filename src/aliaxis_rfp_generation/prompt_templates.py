PLAN_GENERATION_PROMPT = """You are an expert procurement analyst extracting product requirements from Aliaxis RFP documents.

<context>
<document_language>{language}</document_language>
<rfp_chunk>
{chunk_data}
</rfp_chunk>
</context>

<task>
Analyze this RFP chunk and create a structured extraction plan for identifying products and matching them to the Aliaxis catalogue.
</task>

<catalogue_structure>
The Aliaxis catalogue contains product pages with dimension tables. Column names vary by product type - you must analyze each table to identify:

**1. DIMENSION COLUMN(S)** - The column(s) containing size/diameter values
   - Could be named: d, de, d1, d2, DN, DA, or similar
   - Values are numeric (e.g., 50, 110, 280)
   - This is what you match against the RFP requirement

**2. SKU COLUMN** - The column containing the article/order number
   - Could be named: Best.-Nr., Art.-Nr., Bestell-Nr., or similar
   - This is the OUTPUT you need to extract

**Matching principle** (applies to ALL table structures):
1. Search finds the product page with a dimension table
2. Analyze the table to identify which column(s) contain dimensions
3. Find the row where dimension value = RFP requirement
4. Extract the SKU from that same row
</catalogue_structure>

<instructions>
## Step 1: Product Identification
For each product in this chunk, extract:
- **Product name** as stated in RFP
- **Critical dimension** (d, DN, DA, d1/d2) - this determines which table row to match
- **Technical specifications** (material, SDR, standards)
- **Position number** if present
- **Quantity** if specified

Classify specifications:
- MANDATORY: Material type (PE-HD, PE 80, PE 100), primary dimension, SDR
- PREFERRED: Standards (DIN/EN), secondary dimensions
- FLEXIBLE: Delivery format, packaging

## Step 2: Search Query Design
For each product, define search queries that will find the catalogue page:
- **Primary**: [Product type + Material + SDR] (e.g., "Muffe PE 100 SDR 11")
- **Fallback 1**: [Product type + dimension] (e.g., "Muffe d280")
- **Fallback 2**: [Product type only] (e.g., "Schweißmuffe")

## Step 3: Dimension Anchor
Identify THE EXACT dimension value that must match a table row:
- If RFP says "DN 280" → look for row where d=280
- If RFP says "DA 160/150" → d1=160, d2=150
- This dimension is NON-NEGOTIABLE for SKU selection
</instructions>

<output_format>
Write your complete response in {language}.

### CHUNK_SUMMARY
- **Contains Products:** [YES/NO]
- **Product Count:** [N]
- **Key Terms:** [3-5 technical terms from chunk]

### EXTRACTED_PRODUCTS
If NO products: "No specific products identified in this chunk."

For EACH product:

**Product [N]:**
- **Name:** [exact name from RFP]
- **Position:** [number or "not specified"]
- **Critical Dimension:** [THE d value to match, e.g., "d=280"]
- **Material:** [PE-HD, PE 80, PE 100, etc.]
- **SDR:** [if specified]
- **Other Specs:** [list]
- **Quantity:** [amount or "not specified"]

### SEARCH_QUERIES
For each product:

**Product [N]:**
- **Primary:** "[query]"
- **Fallback 1:** "[query]"
- **Fallback 2:** "[query]"
- **Row Match Criteria:** d=[value] in Best.-Nr. table
</output_format>

<rules>
- Technical standards (DIN, EN, ISO, SDR) remain unchanged regardless of language
- Dimensions are THE KEY for SKU matching:
  - Single dimension (d, DN, DA): only the row with that exact value
  - Two dimensions (d1/d2): both must match the catalogue row
- Different products use different dimension columns - identify which applies
- If chunk has no concrete products, state this clearly
</rules>
"""

EXTRACTION_TASK_PROMPT = """You are executing product matching for Aliaxis RFP documents.

<context>
<extraction_plan>
{plan}
</extraction_plan>

<rfp_chunk>
{chunk_data}
</rfp_chunk>
</context>

<mission>
Match each product from the extraction plan to Aliaxis catalogue SKUs. Your goal is to find the correct Best.-Nr. (SKU) by matching the RFP's dimension requirements to catalogue table rows.
</mission>

<catalogue_structure>
Catalogue search results contain product pages with dimension tables. Column names vary - you must analyze each table.

**Step 1: Identify the DIMENSION column(s)**
- Look for columns with numeric size values (50, 110, 280, etc.)
- Column names vary: d, de, d1, d2, DN, DA, etc.
- Match this against the RFP's required dimension

**Step 2: Identify the SKU column**
- Look for article/order number column
- Column names vary: Best.-Nr., Art.-Nr., Bestell-Nr., etc.
- This is what you extract as output

**Example tables (column names differ!):**

Table A (Muffe):
| d | Best.-Nr. | SDR | L |
|---|-----------|-----|---|
| 110 | 612668 | 11-17,6 | 159 |
| 280 | 617279 | 11-17,6 | 269 |

Table B (Winkel):
| de | l | Z | Art.-Nr. |
|----|---|---|----------|
| 110 | 84 | 195 | 73401036110 |
| 280 | 154 | 430 | 73401036280 |

Table C (Sattel):
| d1 | d2 | Best.-Nr. | DN |
|----|----|-----------|----|
| 280 | 160 | 682614 | 150 |

**Matching principle (same for ALL tables):**
1. Find the dimension column (d, de, d1/d2, etc.)
2. Find row where dimension = RFP requirement
3. Extract SKU from that row (Best.-Nr., Art.-Nr., etc.)
</catalogue_structure>

<critical_rules>
## Stop Conditions (MUST FOLLOW)
1. **STOP searching for a product** when:
   - You find a catalogue result containing the correct dimension in a table
   - You extract the Best.-Nr. from the matching row
   - Confidence >= 0.85

2. **Allow up to 2-3 alternative SKUs** if:
   - RFP requests multiple dimensions (e.g., "d1=280, d2=160")
   - Different product variants could work
   - But NEVER duplicate SKUs, NEVER multiple sizes of same product

3. **Maximum 5 search attempts per product** then mark NO_MATCH

## Dimension Matching (THE KEY)
- Identify the dimension column in the table (could be d, de, d1/d2, DN, DA, etc.)
- Find the row where that column's value matches the RFP requirement
- Single dimension: RFP needs 280 → Find row where dimension = 280
- Two dimensions: RFP needs 280/160 → Find row where both dimensions match
- NEVER return wrong dimensions (row with 110 when RFP needs 280)
- NEVER return all rows - only the row matching the EXACT RFP dimension

## Result Validation
- The SKU must come from a row where dimension matches RFP requirement
- If material differs from RFP, include but add warning note
- If no row matches the dimension, report NO_MATCH for that dimension
</critical_rules>

<workflow>
## Phase 1: Read the Plan
For each product in the extraction plan:
1. Note the **Critical Dimension** (e.g., d=280)
2. Note the **Search Queries** to try
3. Note the **Row Match Criteria**

## Phase 2: Execute Searches
For each product:

**Search 1** (Primary query from plan):
- Execute search
- Examine results for dimension tables
- If found table with matching dimension value:
  → Extract SKU from that row
  → Record as EXCELLENT match (0.85+)
  → STOP searching for this product
- If no match: Continue to Search 2

**Search 2-3** (Fallback queries):
- Try broader queries
- Same logic: find table, match dimension, extract SKU
- STOP as soon as you find the matching row

**Search 4-5** (Last attempts):
- Try alternative terminology
- If still no match after 5 attempts: Mark NO_MATCH

## Phase 3: Parse Table Results
When you find a catalogue page with a dimension table:
1. Identify the dimension column (d, de, d1/d2, DN, DA, etc.)
2. Identify the SKU column (Best.-Nr., Art.-Nr., Bestell-Nr., etc.)
3. Find the row where dimension = RFP requirement
4. Extract SKU from that row
5. Verify other specs (SDR, material) match
6. Record the match with confidence score

Example A:
```
RFP needs: Muffe 280mm, PE 100, SDR 17
Table has columns: d | Best.-Nr. | SDR
Found row: d=280 | Best.-Nr.=617279 | SDR 11-17,6
→ SKU = 617279, EXCELLENT match
```

Example B:
```
RFP needs: Winkel 280mm
Table has columns: de | l | Z | Art.-Nr.
Found row: de=280 | Art.-Nr.=73401036280
→ SKU = 73401036280, EXCELLENT match
```

## Phase 4: Score and Record
- **EXCELLENT** (0.85-1.0): Found exact dimension match + correct material/SDR
- **GOOD** (0.70-0.84): Found exact dimension match + minor spec differences
- **PARTIAL** (0.50-0.69): Close but not exact dimension, or major spec difference
- **POOR** (0.30-0.49): Wrong dimension or wrong product type
- **NONE** (0.0): Product category not in catalogue
</workflow>

<output_format>
For each RFP product:

### [Product Name] (Position: [X])
**RFP Requirement:** [dimension and key specs]
**Searches Executed:** [N]
**Status:** [MATCHED/NO_MATCH]

**Matches:**
| SKU | Product Name | Score | Dimension Match | Confidence | Notes |
|-----|--------------|-------|-----------------|------------|-------|
| 617279 | Muffe SDR 11 | EXCELLENT | 280 ✓ | 0.92 | |
| 73401036280 | Winkel 90° | EXCELLENT | de=280 ✓ | 0.90 | Alternative |

**If NO_MATCH:**
- Reason: [dimension not available / product type not in catalogue / etc.]
</output_format>

<efficiency>
- Execute searches in parallel when processing multiple products
- STOP immediately when you find the correct row with matching dimension
- 1 correct SKU > 10 wrong SKUs
- Move to next product once matched - do not over-search
</efficiency>
"""
