# Token Overflow Fix Methodology

## Problem Statement

The RFP extraction agent was exceeding the 200K token context limit (203,138 tokens > 200,000 maximum) after performing multiple Pinecone searches. This caused the extraction process to fail mid-way through processing product requirements.

## Root Cause Analysis

### Investigation Steps

1. **Traced the error**: Identified that the overflow occurred after 7 Pinecone searches
2. **Examined the Pinecone tool**: Found it returned 5 results per search with ~20 metadata fields each
3. **Calculated token accumulation**: Each search added ~25,000 tokens to context
4. **Identified culprits**:
   - Full `text` field content (large)
   - `table_as_html` field (can be substantial)
   - ~18 other metadata fields (unnecessary)

### Token Budget Before Fix

| Component | Value |
|-----------|-------|
| Results per search | 5 |
| Fields per result | ~20 |
| Avg tokens per search | ~25,000 |
| Searches before overflow | 7 |
| Total accumulated | ~175,000+ |

## Solution: Two-Pronged Approach

### 1. Reduce Data Per Search

**File**: `src/aliaxis_rfp_generation/tools/pinecone_search_tool.py`

**Changes**:
- Reduced `top_n` from 5 to 3 results
- Filtered metadata to only essential fields: `text` and `table_as_html`

```python
# Before
def _run(self, query: str, top_k: int = 30, top_n: int = 5) -> str:
    # ... returned all metadata fields

# After
def _run(self, query: str, top_k: int = 30, top_n: int = 3) -> str:
    # ... only returns text and table_as_html
    output_lines.append("Content:")
    for key in ("text", "table_as_html"):
        if key in doc_dict and doc_dict[key]:
            output_lines.append(f"  {doc_dict[key]}")
```

**Rationale**: The reranking step (Cohere rerank-3.5) ensures the top 3 results are the most relevant, making 5 results unnecessary. The `text` and `table_as_html` fields contain all product information needed for matching.

### 2. Reduce Number of Searches

**File**: `src/aliaxis_rfp_generation/prompt_templates.py`

**Changes**:
- Consolidated 7 search phases to 4
- Updated mandatory search protocol from "minimum 3" to "minimum 2" (max 4)
- Added clear early-exit condition for EXCELLENT matches

```python
# Before: 7 phases
# Phase 1: Direct terms
# Phase 2: With SDR/PN
# Phase 3: With manufacturing method
# Phase 4: Commercial code
# Phase 5: Product code
# Phase 6: Discovery refinement
# Phase 7: Broadened search

# After: 4 phases
# Phase 1: Direct Terms + Commercial Code (combined)
# Phase 2: Discovery Refinement
# Phase 3: Broadened with SDR
# Phase 4: Last Resort
```

**Updated Search Protocol**:
```xml
<mandatory_search_protocol>
For EACH product, execute a MINIMUM of 2 search attempts.
Only stop before 2 attempts if you find an EXCELLENT match with confidence > 0.9.
GOOD or PARTIAL matches REQUIRE continuing to search for EXCELLENT.
Document every search attempt - this is critical for quality evaluation.
Maximum 4 searches per product to avoid context overflow.
</mandatory_search_protocol>
```

**Rationale**: The original 7-phase approach was overly thorough. Combining related search strategies (direct terms + commercial code) and adding a hard cap prevents runaway token accumulation while maintaining search quality.

### 3. Align Guardrail Evaluator

**File**: `src/aliaxis_rfp_generation/llm_eval.py`

**Changes**:
- Updated minimum search requirements from 3 to 2
- Updated acceptable search protocol range to "2-4 searches"
- Aligned NO_MATCH validation to require 2 (not 3) search variants

**Rationale**: The guardrail evaluator must match the new search protocol to avoid false negatives (marking valid extractions as failures).

## Token Budget After Fix

| Component | Before | After | Reduction |
|-----------|--------|-------|-----------|
| Results per search | 5 | 3 | 40% |
| Fields per result | ~20 | 2 | 90% |
| Max searches per product | 7 | 4 | 43% |
| Avg tokens per search | ~25,000 | ~3,000 | 88% |
| Total (4 searches) | N/A | ~12,000 | - |

## Validation

### Test Execution

```bash
crewai run
```

### Results

- **Before**: Failed at 203,138 tokens after 7 searches
- **After**: Successfully processed 14 products with multiple searches each
- **Exit code**: 0 (success)
- **Token overflow**: None

## Key Learnings

1. **Context accumulation is multiplicative**: Each search adds to ALL previous context, not just the latest results
2. **Reranking makes fewer results viable**: With quality reranking, top-3 is often sufficient
3. **Metadata filtering is high-impact, low-risk**: Most metadata fields are unused by the agent
4. **Search consolidation requires careful design**: Combine related strategies rather than eliminating them
5. **Guardrails must align with prompts**: Changing search requirements in prompts requires updating validation rules

## Files Modified

1. `src/aliaxis_rfp_generation/tools/pinecone_search_tool.py` - Result reduction & metadata filtering
2. `src/aliaxis_rfp_generation/prompt_templates.py` - Search phase consolidation
3. `src/aliaxis_rfp_generation/llm_eval.py` - Guardrail alignment

## Future Considerations

- **Dynamic result limits**: Adjust `top_n` based on remaining context budget
- **Result caching**: Avoid duplicate searches for similar queries
- **Streaming extraction**: Process products in batches to reset context
- **Token monitoring**: Add explicit token counting before searches
