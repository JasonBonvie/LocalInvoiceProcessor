# Implementation Plan: Guardrail-Driven Quality with Dimension-Based SKU Matching

## Overview

**Goal:** Enhance the RFP extraction system with:
1. **Guardrail-based metrics** - Calculate concrete quality metrics and provide dynamic feedback
2. **Dimension-focused SKU matching** - Emphasize dimension columns (d, d1, d2) as primary SKU identifiers
3. **Simplified metrics** - Track only essential quality indicators
4. **Improved prompts** - Follow Anthropic best practices with focus on dimension matching

---

## Phase 1: Enhance Guardrail with Simplified Metrics & Dynamic Feedback

### 1.1 Add Concrete Metrics Calculation

**File:** `src/aliaxis_rfp_generation/guardrail.py`

**Add new method:** `_calculate_concrete_metrics(agent_output: LiteAgentOutput) -> Dict`

```python
def _calculate_concrete_metrics(self, agent_output: LiteAgentOutput) -> Dict[str, Any]:
    """
    Calculate simplified concrete metrics from structured Pydantic output.

    Metrics:
    - match_rate: % of products with at least 1 SKU found
    - sku_extraction_rate: % of matched products where SKU was successfully extracted
    - total_products: Total products identified in RFP chunk
    - products_with_skus: Count of products with SKUs found
    """

    try:
        # Parse structured output
        extraction_result: RFPExtractionProducts = agent_output.pydantic

        total_products = len(extraction_result.products)

        if total_products == 0:
            return {
                "match_rate": 0.0,
                "sku_extraction_rate": 0.0,
                "total_products": 0,
                "products_with_skus": 0,
                "parse_error": False
            }

        # Count products with SKUs
        products_with_skus = sum(
            1 for p in extraction_result.products
            if len(p.aliaxis_product_sku) > 0
        )

        # Calculate match rate
        match_rate = products_with_skus / total_products

        # Calculate SKU extraction rate
        # (of products marked as matched, how many have SKUs?)
        matched_products = sum(
            1 for p in extraction_result.products
            if p.match_score in ["EXCELLENT", "GOOD", "PARTIAL"]
        )

        if matched_products > 0:
            sku_extraction_rate = products_with_skus / matched_products
        else:
            sku_extraction_rate = 0.0

        return {
            "match_rate": round(match_rate, 3),
            "sku_extraction_rate": round(sku_extraction_rate, 3),
            "total_products": total_products,
            "products_with_skus": products_with_skus,
            "parse_error": False
        }

    except Exception as e:
        return {
            "match_rate": 0.0,
            "sku_extraction_rate": 0.0,
            "total_products": 0,
            "products_with_skus": 0,
            "parse_error": True,
            "error_message": str(e)
        }
```

### 1.2 Update Evaluate Method with Hybrid Scoring

**File:** `src/aliaxis_rfp_generation/guardrail.py`

**Modify:** `evaluate(agent_output, chunk_text, extraction_plan)` method

**Changes:**
1. Call `_calculate_concrete_metrics(agent_output)` after Opik scoring
2. Calculate hybrid score: `0.5 × opik_unified_score + 0.5 × concrete_score`
3. Define concrete_score thresholds:
   - `match_rate >= 0.5` (50% products matched) → contributes 1.0
   - `sku_extraction_rate >= 0.8` (80% SKUs extracted from matches) → contributes 1.0
   - `concrete_score = 0.5 × match_rate_score + 0.5 × sku_score`

**Retry triggers:**
- Hybrid score < threshold (default 0.7)
- OR match_rate < 0.5
- OR sku_extraction_rate < 0.8 (when matches exist)

**Updated feedback dictionary:**
```python
feedback = {
    "passed": is_valid,
    "hybrid_score": round(hybrid_score, 3),
    "threshold": self.threshold,

    # Opik LLM scores (semantic quality)
    "opik_scores": {
        "unified": round(opik_unified_score, 3),
        "relevance": {...},
        "precision": {...}
    },

    # Concrete metrics (extraction success)
    "concrete_metrics": {
        "match_rate": float,           # % products with SKUs
        "sku_extraction_rate": float,  # % matches with SKUs extracted
        "total_products": int,
        "products_with_skus": int
    },

    # Dynamic feedback from Anthropic
    "dynamic_feedback": str,
    "retry_suggestions": List[str],

    # Metadata
    "failed_metrics": [...],
    "feedback_message": str
}
```

### 1.3 Add Dynamic Feedback Generation

**File:** `src/aliaxis_rfp_generation/guardrail.py`

**Add new method:** `_generate_dynamic_feedback(concrete_metrics, opik_scores, agent_output)`

**Uses:** `clients/anthropic_client.py` to generate context-aware feedback

```python
def _generate_dynamic_feedback(
    self,
    concrete_metrics: Dict,
    opik_scores: Dict,
    agent_output: LiteAgentOutput,
    chunk_text: str
) -> str:
    """
    Generate dynamic, context-aware feedback using Anthropic LLM.

    Analyzes which metrics failed and generates specific retry suggestions.
    """

    from aliaxis_rfp_generation.clients.anthropic_client import AnthropicClient

    client = AnthropicClient()

    feedback_prompt = f"""You are evaluating an RFP product extraction agent's performance.

<extraction_output>
{agent_output.raw[:2000]}  # First 2000 chars
</extraction_output>

<quality_metrics>
Match Rate: {concrete_metrics['match_rate']:.1%} ({concrete_metrics['products_with_skus']}/{concrete_metrics['total_products']} products)
SKU Extraction Rate: {concrete_metrics['sku_extraction_rate']:.1%}
Opik Relevance: {opik_scores['relevance']['score']:.2f}
Opik Precision: {opik_scores['precision']['score']:.2f}
</quality_metrics>

<performance_issues>
{self._identify_performance_issues(concrete_metrics, opik_scores)}
</performance_issues>

Generate 2-3 specific, actionable retry suggestions to improve extraction quality. Focus on:
1. Dimension matching issues (if SKU extraction rate is low)
2. Search strategy improvements (if match rate is low)
3. Table parsing issues (if products matched but no SKUs)

Be concise and specific. Reference the actual output when possible."""

    response = client.call_sync(feedback_prompt, max_tokens=500)
    return response
```

**Helper method:**
```python
def _identify_performance_issues(self, concrete_metrics: Dict, opik_scores: Dict) -> str:
    """Identify which specific metrics failed."""

    issues = []

    if concrete_metrics['match_rate'] < 0.5:
        issues.append(f"LOW MATCH RATE: Only {concrete_metrics['match_rate']:.1%} of products have catalogue matches")

    if concrete_metrics['sku_extraction_rate'] < 0.8 and concrete_metrics['products_with_skus'] > 0:
        issues.append(f"MISSING SKUs: Products matched but SKU extraction rate only {concrete_metrics['sku_extraction_rate']:.1%}")

    if concrete_metrics['products_with_skus'] == 0:
        issues.append("NO SKUs FOUND: No product SKUs extracted from catalogue")

    if opik_scores['relevance']['score'] < 0.7:
        issues.append(f"LOW RELEVANCE: Opik relevance score {opik_scores['relevance']['score']:.2f}")

    if opik_scores['precision']['score'] < 0.7:
        issues.append(f"LOW PRECISION: Opik precision score {opik_scores['precision']['score']:.2f}")

    return "\n".join(issues) if issues else "No critical issues identified"
```

---

## Phase 2: Improve Prompts - Dimension-Focused SKU Matching

### 2.1 Key Insight from Screenshot Analysis

**Product Example:** "Muffe ohne Anschlag, SDR 17" (PE 100 SDR 17)

**Table Structure:**
```
| d   | Best.-Nr. | SDR Bereich | D   | L   | t   | Gewicht [kg] | VE | PE  |
| 110 | 680001    | 17 - 33     | 130 | 160 | 80  | 0,540        | 24 | 192 |
| 280 | 680007    | 17 - 33     | 316 | 220 | 110 | 3,700        | 1  | 32  |
```

**Critical Pattern:**
- **Dimension column `d` (diameter)** comes BEFORE `Best.-Nr.` (SKU)
- **d=280 → SKU=680007** - dimension is the primary key for SKU lookup
- Product description above table provides context (material, SDR, application)

**Matching Strategy:**
1. Read product description above table (material, type, standards)
2. Match RFP dimension requirement (e.g., DN 280 or d=280) to table's `d` column
3. Read across to `Best.-Nr.` column to get SKU

### 2.2 Update EXTRACTION_TASK_PROMPT

**File:** `src/aliaxis_rfp_generation/prompt_templates.py`

**Critical additions/modifications:**

#### A. Add Dimension-First Matching Section (After line 192)

```markdown
## 🎯 DIMENSION-BASED SKU MATCHING (CRITICAL!)

**The most important columns for SKU identification are dimension columns that appear BEFORE the Best.-Nr. column.**

### How Catalogue Tables Are Structured:

<table_structure>
Product Description (above table): Material, type, standards
| d or d1, d2 | Best.-Nr. | Other columns (D, L, t, weight, etc.) |
| ------- | --------- | ------------------------------------ |
| 280     | 680007    | 316, 220, 110, 3.700                 |
</table_structure>

### SKU Matching Process:

**Step 1: Identify RFP dimension requirement**
- Extract primary dimension: d, d1, d2 from RFP spec
- Example: "PE-HD Muffe DN 280" → primary dimension is d=280

**Step 2: Find matching row in catalogue table**
- Scan the `d` column (leftmost dimension column)
- Find exact match: d=280
- If no exact match, find closest compatible size

**Step 3: Extract SKU from matching row**
- Once dimension matches, read across to `Best.-Nr.` column
- Example: d=280 → Best.-Nr. = 680007

**Step 4: Verify other specifications**
- Check product description above table (material, SDR, standards)
- Confirm match quality based on specification alignment

### Common Table Patterns:

**Pattern 1: Single dimension (d or DN)**
```
| d   | Best.-Nr. | SDR | ... |
| 280 | 680007    | 17  | ... |
```
Match: d=280 → SKU=680007

**Pattern 2: Dual dimensions (d1 and d2 for fittings)**
```
| d1  | d2  | Best.-Nr. | ... |
| 250 | 280 | 682345    | ... |
```
Match: d1=250 AND d2=280 → SKU=682345

### Critical Rules:

1. ⚠️ **ALWAYS parse dimension columns BEFORE Best.-Nr. column**
2. ⚠️ **Match RFP dimension to catalogue dimension FIRST, then extract SKU**
3. ⚠️ **Do NOT extract SKU without verifying dimension match**
4. ⚠️ **Read product description above table for material/type context**
5. ⚠️ **If multiple rows match dimensions, use other specs (SDR, material) to differentiate**
```

#### B. Update Table Parsing Section (Replace lines 171-190)

```markdown
## 📋 PARSING MARKDOWN TABLES - DIMENSION-FIRST APPROACH

When you find a result with `table_markdown`, follow this systematic parsing approach:

### Example table_markdown:
```
| d   | Best.-Nr. | SDR Bereich | D   | L   | t   | Gewicht [kg] | VE | PE  |
| --- | --------- | ----------- | --- | --- | --- | ------------ | -- | --- |
| 110 | 680001    | 17 - 33     | 130 | 160 | 80  | 0,540        | 24 | 192 |
| 280 | 680007    | 17 - 33     | 316 | 220 | 110 | 3,700        | 1  | 32  |
| 315 | 680008    | 17 - 33     | 355 | 220 | 110 | 4,750        | 1  | 24  |
```

### Parsing Workflow:

<scratchpad>
RFP Requirement: PE-HD Muffe DN 280, SDR 17

Step 1: Identify dimension column
- Table has column `d` (diameter)
- RFP specifies DN 280 (equivalent to d=280)

Step 2: Find matching row
- Row 2: d=280 ✓
- Other dimensions: D=316, L=220, t=110

Step 3: Extract SKU
- Best.-Nr. for d=280: **680007** ✓

Step 4: Verify specifications
- SDR Bereich: 17-33 (includes SDR 17) ✓
- Product description above table should mention PE-HD and Muffe

Step 5: Document match
- SKU: 680007
- Dimension match: d=280 (exact)
- Specification match: SDR 17 (within range 17-33)
- Match quality: EXCELLENT
</scratchpad>

### What to Extract from Each Row:

1. **Primary dimension** (d, d1, d2) - MATCH THIS FIRST
2. **Best.-Nr. (SKU)** - Extract after dimension match
3. **Other dimensions** (D, L, t) - For specification verification
4. **Technical specs** (SDR, pressure rating, etc.) - For quality assessment

### Common Mistakes to Avoid:

❌ **WRONG:** Extract first SKU in table without checking dimensions
❌ **WRONG:** Match on product name only, ignore dimensions
❌ **WRONG:** Skip dimension comparison, assume all products fit

✅ **CORRECT:** Match dimension first, then extract corresponding SKU
✅ **CORRECT:** Verify dimension exact match or compatible range
✅ **CORRECT:** Cross-check SKU row has matching specifications
```

#### C. Simplify Progressive Search Section (Replace lines 193-236)

```markdown
## 🔍 SEARCH STRATEGY - DIMENSION-FOCUSED

### Search Query Construction:

**Include in query:**
- Material type (PE-HD, PVC, PE 100, etc.)
- Product type (Rohr, Muffe, Fitting, etc.)
- Primary dimension (DN 280, d=280)
- Key standard (SDR 17, DIN 8074)

**Progressive broadening if no results:**
1. Full spec: "PE-HD Muffe DN 280 SDR 17"
2. Remove standard: "PE-HD Muffe DN 280"
3. Remove dimension: "PE-HD Muffe SDR 17"
4. Core terms: "PE-HD Muffe"

### Stop searching when:
- Found table with matching dimension and SKU
- Tried 4-5 queries with no relevant results
- Results show catalogue doesn't cover this product category

**⚠️ Remember:** Once you find a table, DIMENSION MATCHING is key to SKU extraction!
```

#### D. Update Output Format Section (Modify lines 372-457)

**Add explicit dimension matching documentation:**

```markdown
GEFUNDENES PRODUKT (bestes Match aus Katalog):
- **Produktname (aus Katalogbeschreibung)**: [from text above table]
- **Dimension Match**: d=[RFP requirement] → Katalog d=[table value] (EXAKT / KOMPATIBEL)
- **Best.-Nr. (SKU)**: [EXTRACTED FROM TABLE ROW WITH MATCHING DIMENSION]
- **Katalog**: [document_name]
- **Seite**: [page_number]
- **Material**: [from product description]
- **Weitere Details**: [other specs from matching row]

DIMENSION-MATCHING BEGRÜNDUNG:
[Explain how you matched the dimension:
 - RFP fordert: DN 280 oder d=280
 - Katalog Zeile: d=280 in Tabelle gefunden
 - SKU aus dieser Zeile: 680007
 - Weitere Spezifikationen aus dieser Zeile verifiziert: D=316, L=220, t=110]
```

### 2.3 Update PLAN_GENERATION_PROMPT (Anthropic Best Practices)

**File:** `src/aliaxis_rfp_generation/prompt_templates.py`

**Modifications to lines 1-112:**

#### A. Add Chain-of-Thought Instruction (After line 12)

```markdown
<instructions>
Before creating the plan, think step-by-step about:
1. What type of document is this? (procurement spec, technical drawing, bill of materials)
2. Are products clearly listed or embedded in prose?
3. What dimensions are most critical for product identification?
4. Which specifications are mandatory vs. flexible?

Then structure your plan following the 3-section format below.
</instructions>
```

#### B. Clarify Criticality Assessment (Replace lines 38-40)

```markdown
- **Kritikalität**: [For EACH specification, mark criticality using this logic:
  - ZWINGEND (mandatory): Standards (DIN/EN), material type, primary dimensions (DN/d)
  - BEVORZUGT (preferred): Secondary dimensions, specific brands, quality certifications
  - FLEXIBEL (flexible): Colors, packaging, delivery format, minor spec variations]

  Example:
  - ZWINGEND: Material PE-HD, DN 280, SDR 17, DIN 8074
  - BEVORZUGT: Farbe RAL 7040, Länge 3m
  - FLEXIBEL: Verpackungseinheit, alternative Hersteller
```

#### C. Simplify Search Strategy Section (Replace lines 51-65)

```markdown
### <search_strategy>
For each product identified above, define a dimension-focused search approach:

**Für Produkt 1**:
- **Primäre Suchanfrage**: [Material + Produkttyp + Dimension + Standard]
  Example: "PE-HD Muffe DN 280 SDR 17"
- **Dimension-Filter**: [Welche Abmessung ist kritisch? DN=280, d=280, d1/d2=...]
- **Alternative Suchanfragen**: [2-3 Variationen mit progressiver Vereinfachung]
  1. "PE-HD Muffe DN 280" (ohne Standard)
  2. "PE-HD Muffe SDR 17" (ohne Dimension)
  3. "Polyethylen Muffe DN 280" (Synonym für PE-HD)
- **Abgleich-Logik**: [Dimension in Katalog-Tabelle finden → SKU aus dieser Zeile extrahieren]

Write this section in {language}.
</search_strategy>
```

---

## Implementation Summary

### Files to Modify

1. **`src/aliaxis_rfp_generation/guardrail.py`** (~200 lines added/modified)
   - Add `_calculate_concrete_metrics()` method
   - Add `_generate_dynamic_feedback()` method using Anthropic client
   - Add `_identify_performance_issues()` helper
   - Update `evaluate()` method with hybrid scoring
   - Update feedback dictionary structure

2. **`src/aliaxis_rfp_generation/main.py`** (~5 lines modified)
   - Access `result.pydantic` to get structured output
   - Pass structured output to guardrail (already happening via agent.guardrail)
   - Store final metrics from guardrail feedback in state (optional)

3. **`src/aliaxis_rfp_generation/prompt_templates.py`** (~150 lines modified)
   - **EXTRACTION_TASK_PROMPT:**
     - Add "Dimension-Based SKU Matching" section (new ~80 lines)
     - Update table parsing section with dimension-first approach (~40 lines)
     - Simplify progressive search section (~20 lines)
     - Update output format with dimension matching documentation (~10 lines)

   - **PLAN_GENERATION_PROMPT:**
     - Add chain-of-thought instructions (~10 lines)
     - Clarify criticality assessment (~15 lines)
     - Simplify search strategy section (~20 lines)

### Key Principles

1. **Dimension-first matching**: Primary dimension (d, DN) is the key to SKU identification
2. **Simplified metrics**: Only track essential indicators (match_rate, sku_extraction_rate, counts)
3. **Hybrid guardrail**: Combine Opik semantic scores with concrete extraction metrics
4. **Dynamic feedback**: Use Anthropic to generate context-aware retry suggestions
5. **Anthropic best practices**: Chain-of-thought, XML tags, clear structure, concise examples

### Expected Behavior Flow

```
1. Agent extracts products with dimension-focused strategy
   ↓
2. Agent searches catalogue with dimension in query
   ↓
3. Agent parses table: match dimension → extract SKU from row
   ↓
4. Guardrail evaluates output:
   - Opik scores (semantic quality)
   - Concrete metrics (match rate, SKU extraction)
   - Hybrid score calculated
   ↓
5. If quality insufficient:
   - Anthropic generates specific feedback
   - Example: "2 of 3 products missing SKUs. For 'Muffe DN 280',
     you found a table but didn't match d=280 to row 2 (SKU 680007).
     Always match dimension column first, then read SKU from same row."
   ↓
6. Agent retries with targeted improvements
   ↓
7. Success: Metrics stored, extraction complete
```

### Testing Checklist

After implementation:
- [ ] Run with existing chunk (LV-Baustoffe_chunk_5.json)
- [ ] Verify concrete_metrics in guardrail feedback
- [ ] Check dynamic_feedback contains specific dimension-matching guidance
- [ ] Validate SKU extraction improves with dimension-first approach
- [ ] Confirm hybrid_score calculated correctly
- [ ] Test retry mechanism triggers on low match_rate or sku_extraction_rate
- [ ] Verify Anthropic client generates contextual feedback (not generic)

---

## Notes

- **Guardrail threshold**: Default 0.7 (can adjust based on testing)
- **Retry limit**: Already configured as `guardrail_max_retries=7` in main.py
- **Anthropic model for feedback**: Use Haiku for cost-efficiency (fast, cheap feedback generation)
- **Dimension equivalence**: DN 280 = d 280 (treat as equivalent in matching logic)
