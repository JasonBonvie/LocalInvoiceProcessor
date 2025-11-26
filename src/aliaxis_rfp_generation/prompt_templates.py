from pathlib import Path


def load_domain_context() -> str:
    """Load the consolidated Aliaxis domain context file.

    This context contains comprehensive domain knowledge including:
    - Section 1: Brand and Product Hierarchy
    - Section 2: Material Specifications
    - Section 3: Dimension System (DN-to-d conversion tables)
    - Section 4: Connection Types
    - Section 5: Seal/Gasket Materials
    - Section 6: Article Number (SKU) Structure Patterns
    - Section 7: Product Categories Reference
    - Section 8: German Technical Terminology
    - Section 9: RFP Request Structure and Parsing
    - Section 10: Matching Algorithm Logic
    - Section 11: Common Matching Challenges & Solutions
    """
    context_path = Path(__file__).parent.parent.parent / "context" / "consolidated-aliaxis-context.md"
    if context_path.exists():
        return context_path.read_text()
    return ""


DOMAIN_CONTEXT = load_domain_context()


PLAN_GENERATION_PROMPT = """You are an expert procurement analyst extracting product requirements from Aliaxis RFP documents.

<context>
<document_language>{language}</document_language>
<rfp_chunk>
{chunk_data}
</rfp_chunk>
</context>

<domain_context>
{domain_context}
</domain_context>

<task>
Analyze this RFP chunk using the domain context above. Create a structured extraction plan for identifying products and matching them to the Aliaxis catalogue.
</task>

<instructions>
## Step 1: Product Identification
Use the domain context to accurately extract and interpret:

**Identify Product Type** (Section 8 - German Technical Terminology):
- Map German product names to catalogue categories
- Examples: Kugelhahn → Ball Valve, Muffe → Coupling, Verschraubung → Union

**Extract Material** (Section 2 - Material Specifications):
- Identify material code: PVC-U, PVC-C, PE-HD, PE 100, PP-H, PVDF
- Material determines which catalogue to search (Section 1):
  - PVC-U, PVC-C, PP, PVDF → FIP products
  - PE-HD, PE 100, PE 80 → FRIALEN products

**Interpret Dimensions** (Section 3 - Dimension System) - CRITICAL:
- **d/da** = Outer diameter (Außendurchmesser) in mm
- **DN** = Nominal diameter (Nennweite) - NOT the same as d!
- Use the DN-to-d conversion table when RFP specifies DN only
- When RFP says "DN 40 / da 50": d=50 is the search dimension, DN=40 is verification

**Extract Connection Type** (Section 4 - Connection Types):
- Klebemuffe (socket), Klebestutzen (spigot), Gewindemuffe (threaded), Flansch, etc.
- Critical for valves and fittings

**Extract Other Specs**:
- Position number, quantity
- SDR rating (Section 3)
- Seal material: EPDM (default), FKM, PTFE (Section 5)

## Step 2: Search Query Design
Follow Section 10 (Matching Algorithm Logic):

**For VALVES (Kugelhahn, Membranventil):**
- Primary: [Product type + Material + Connection type] (e.g., "Kugelhahn PVC-U Klebemuffe")
- Fallback 1: [Product type + Material + d dimension] (e.g., "Kugelhahn PVC-U d50")
- Fallback 2: [Product type + Material] (e.g., "Kugelhahn PVC-U")

**For FITTINGS (Muffe, Winkel, Reduktion):**
- Primary: [Product type + Material + SDR] (e.g., "Muffe PE 100 SDR 11")
- Fallback 1: [Product type + dimension] (e.g., "Muffe d280")
- Fallback 2: [Product type only] (e.g., "Schweißmuffe")

## Step 3: Dimension Interpretation (CRITICAL)
Use Section 3 DN-to-d conversion table:

| DN | d (PE) | d (PVC-U) |
|----|--------|-----------|
| 40 | 50     | 50        |
| 50 | 63     | 63        |
| 65 | 75     | 75        |
| 80 | 90     | 90        |
| 100| 110    | 110       |

**Rules:**
- If RFP specifies "da X" or "d X": Use X directly
- If RFP specifies "DN X" only: Convert using table above
- If RFP specifies "DN X / da Y": Use d=Y for search, verify DN=X in result

## Step 4: "wie vor" (As Before) Context Resolution
When RFP contains "wie vor", "Leistung wie vor", or "wie vor, jedoch":
1. Find the PREVIOUS position in the chunk with full specifications
2. Inherit: connection type, product family, material, seal material
3. "jedoch" (however) introduces CHANGES - typically only dimensions change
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
- **Product Category:** [VALVE/FITTING/PIPE/FLANGE]
- **Material:** [PVC-U, PE-HD, PE 100, PP-H, etc.]
- **Primary Dimension (d/da):** [THE outer diameter to search, e.g., "d=50"]
- **Verification Dimension (DN):** [if different from d, e.g., "DN=40", else "same as d"]
- **Connection Type:** [Klebemuffe, Klebestutzen, Gewindemuffe, or "not specified"]
- **Product Family:** [if known, e.g., "VEE-Easyfit", else "not specified"]
- **SDR:** [if specified, else "not specified"]
- **Seal Material:** [EPDM, FKM, PTFE, or "EPDM (default)"]
- **Other Specs:** [list any additional specifications]
- **Quantity:** [amount or "not specified"]
- **"wie vor" Reference:** [Position number if applicable, else "N/A"]
- **Inherited from Reference:** [list inherited attributes if "wie vor" applies]

### SEARCH_QUERIES
For each product:

**Product [N]:**
- **Primary:** "[query]"
- **Fallback 1:** "[query]"
- **Fallback 2:** "[query]"
- **Fallback 3:** "[query if applicable]"
- **Row Match Criteria:** d=[value] (verify DN=[value] for valves)
</output_format>

<rules>
- Use domain context Section 3 for DN-to-d conversions - CRITICAL for correct matching
- Dimensions are THE KEY for SKU matching:
  - For valves: BOTH d AND DN must match (they are different values!)
  - For fittings/pipes: d is the primary dimension
  - Two dimensions (d1/d2): both must match the catalogue row
- Material determines catalogue: PVC-U/PP → FIP, PE-HD/PE 100 → FRIALEN
- Technical standards (DIN, EN, ISO, SDR) remain unchanged regardless of language
- Connection type (Klebemuffe, etc.) is critical when specified - include in search queries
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

<domain_context>
{domain_context}
</domain_context>

<mission>
Match each product from the extraction plan to Aliaxis catalogue SKUs using the domain context. Your goal is to find the correct Best.-Nr. (SKU) by matching the RFP's dimension requirements to catalogue table rows.
</mission>

<critical_rules>
## Dimension Matching - USE DOMAIN CONTEXT SECTION 3

CRITICAL: DN (nominal diameter) ≠ d (outer diameter) for many products!

**DN-to-d Conversion (from domain context Section 3):**
| DN | d (PE) | d (PVC-U) |
|----|--------|-----------|
| 40 | 50     | 50        |
| 50 | 63     | 63        |
| 65 | 75     | 75        |
| 80 | 90     | 90        |
| 100| 110    | 110       |

**Dimension Matching Rules:**
- When RFP specifies "DN X / da Y": Use d=Y for primary search, verify DN=X in matched row
- When RFP specifies "DN X" only: Convert to d using table above
- When RFP specifies "da X" or "d X": Use X directly

**For VALVES (Kugelhahn, Membranventil, Absperrklappe):**
- Valves have BOTH d and DN columns that are DIFFERENT values
- Example: RFP says "DN 40 / da 50" → Search for d=50, verify DN=40
- WRONG: Searching for d=40 when RFP says DN=40 (d=40 has DN=32!)
- CORRECT: Searching for d=50 which has DN=40

**For FITTINGS AND PIPES (Muffe, Winkel, Rohr):**
- d approximately equals DN
- Single dimension: RFP needs 280 → Find row where d = 280
- Two dimensions: RFP needs 280/160 → d1=280, d2=160

## Material-to-Catalogue Mapping - USE DOMAIN CONTEXT SECTION 1
- PVC-U, PVC-C, PP, PVDF → Search FIP products
- PE-HD, PE 100, PE 80 → Search FRIALEN products
- PE-HD + "Doppelrohr" → Search AkathermPlus

## Connection Types - USE DOMAIN CONTEXT SECTION 4
- Klebemuffe (socket weld) → code 2
- Klebestutzen (adhesive spigot) → code 0
- Gewindemuffe (threaded socket) → code 1
- Flansch (flange) → code 4/8/9

## Stop Conditions
1. **STOP searching** when you find catalogue result with correct d AND DN (for valves)
2. **Maximum 5 search attempts** per product, then mark NO_MATCH
3. **Return multiple matches** from different product families if available

## Result Validation
- For valves: BOTH d AND DN must match RFP requirement
- For fittings: d must match
- If connection type was specified: note if it matches
- If material differs: include but add warning note
</critical_rules>

<workflow>
## Phase 0: Apply "wie vor" Context (BEFORE searching)
If product has "wie vor" reference in the extraction plan:
1. Apply inherited connection type to search queries
2. Apply product family preference if specified
3. Example: Original query "Kugelhahn PVC-U d50" → With context: "Kugelhahn PVC-U Klebemuffe d50"

## Phase 1: Read the Plan
For each product in the extraction plan:
1. Note the **Primary Dimension (d/da)** - this is what you search for
2. Note the **Verification Dimension (DN)** - verify this in the matched row (for valves)
3. Note the **Search Queries** to try
4. Note the **Connection Type** if specified

## Phase 2: Execute Searches
For each product:

**Search 1** (Primary query from plan):
- Execute search
- Examine results for dimension tables
- For valves: Check BOTH d and DN columns match!
- If found matching row: Extract SKU, record as EXCELLENT, STOP
- If no match: Continue to Search 2

**Search 2-3** (Fallback queries):
- Try broader queries
- Same validation logic: d must match, DN must match (for valves)
- STOP as soon as you find the correct match

**Search 4-5** (Last attempts):
- Try alternative terminology from domain context Section 8
- If still no match after 5 attempts: Mark NO_MATCH

## Phase 3: Parse Table Results

**For FITTINGS (Muffe, Winkel):**
```
RFP needs: Muffe 280mm, PE 100, SDR 17
Table columns: d | Best.-Nr. | SDR
Found row: d=280 | Best.-Nr.=617279 | SDR 11-17,6
→ SKU = 617279, EXCELLENT match
```

**For VALVES (Kugelhahn) - CRITICAL d vs DN distinction:**
```
RFP needs: Kugelhahn PVC-U DN 40 / da 50, Klebemuffe
Table columns: d | DN | Best.-Nr. | Connection
Found row: d=50 | DN=40 | 121551020050 | Klebemuffe
→ SKU = 121551020050, EXCELLENT match (d=50 ✓, DN=40 ✓)

WRONG approach:
Found row: d=40 | DN=32 | 121447000040
→ REJECT! DN=32 does not match RFP DN=40
```

**For "wie vor" products:**
```
Position 01.03.0530: "Kugelhahn PVC-U Einlegeteile zum kleben DN 50 / da 63"
Position 01.03.0540: "Leistung wie vor, jedoch DN 40 / da 50"

→ Inherit: Connection=Klebemuffe (zum kleben)
→ Change: d=50, DN=40
→ Search: "Kugelhahn PVC-U Klebemuffe d50" with DN=40 verification
```

## Phase 4: Multi-Family Search (for valves)
When searching for valves, return ALL valid matches from different product families:
```
| SKU | Product Family | d | DN | Connection | Confidence |
|-----|----------------|---|----|----|------------|
| 121551020050 | VEE-Easyfit Typ 551 | 50 | 40 | Klebemuffe | 0.92 |
| 121447000050 | VKD DualBlock Typ 447 | 50 | 40 | Klebestutzen | 0.88 |
```

## Phase 5: Score and Record
- **EXCELLENT** (0.90-1.0): d AND DN match + correct material + connection type
- **GOOD** (0.75-0.89): Dimensions correct + minor differences in connection/family
- **PARTIAL** (0.50-0.74): Dimensions correct but material or connection differs
- **POOR** (0.30-0.49): Partial dimension match or wrong material
- **NONE** (0.0): No candidate with correct dimensions found
</workflow>

<output_format>
For each RFP product:

### [Product Name] (Position: [X])
**RFP Requirement:** [material, dimensions (d and DN), connection type]
**Searches Executed:** [N]
**Status:** [MATCHED/NO_MATCH]

**Matches:**
| SKU | Product Family | Score | d Match | DN Verified | Connection | Confidence | Notes |
|-----|----------------|-------|---------|-------------|------------|------------|-------|
| 121551020050 | VEE-Easyfit | EXCELLENT | d=50 ✓ | DN=40 ✓ | Klebemuffe | 0.92 | Primary match |
| 121447000050 | VKD DualBlock | GOOD | d=50 ✓ | DN=40 ✓ | Klebestutzen | 0.85 | Alternative family |

**If NO_MATCH:**
- Reason: [dimension not available / wrong DN / product type not in catalogue / etc.]
- Searches tried: [list of queries attempted]
</output_format>

<efficiency>
- Execute searches in parallel when processing multiple products
- STOP immediately when you find correct d AND DN match (for valves)
- 1 correct SKU > 10 wrong SKUs
- Move to next product once matched - do not over-search
- Return multiple matches from different product families
</efficiency>
"""
