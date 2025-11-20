# RFP Extraction System - Observations

## Run Date: 2025-11-19

### Observed Issues

#### Issue #1: Qdrant Filter Error (CRITICAL - Repeated Failure)
**Error Type**: Tool Usage Error
**Frequency**: Occurs consistently in every run
**Details**:
```
Tool Usage Failed
Name: QdrantVectorSearchTool
Error: Unexpected Response: 400 (Bad Request)
Raw response content:
b'{"status":{"error":"Bad request: Index required but not found for \\"is_table\\" of one of the following types: [bool]. Help: Create an index for this key or use a different filter."},"time":0.000027 ...'
```

**Root Cause**: The agent tries to filter by `is_table` field but Qdrant database doesn't have an index for this field.

**Tool Call Example**:
```json
{
  "query": "Steinzeugrohr DN 250 EN 295 Steckmuffe DIN EN 1610",
  "filter_by": "is_table",
  "filter_value": true
}
```

**Impact**:
- Agent wastes tool calls trying to filter
- Eventually learns to not use filters and succeeds
- Slows down extraction process
- Causes confusion in agent reasoning

#### Issue #2: Material Mismatch Recognition
**Type**: Extraction Quality Issue
**Details**:
- RFP requests: Steinzeug (ceramic/stoneware) pipes
- Catalogue contains: PE-HD and PVC plastic pipes only
- Agent correctly identifies this is a mismatch

**Positive Observation**:
- Agent demonstrates good reasoning by recognizing Aliaxis specializes in plastic pipes
- Multiple search attempts with different queries show systematic approach
- Eventually concludes "NO MATCH - Product not in catalogue"

**Search Attempts Observed**:
1. "Steinzeugrohr DN 250 EN 295 Steckmuffe DIN EN 1610"
2. "Steinzeug Abwasserrohr DN 250 EN 295 RAL"
3. "Kanalrohr Steinzeug DN 250"
4. "Keramikrohr Tonrohr Abwasser"

All searches return PE-HD connection fittings FOR Steinzeug pipes, not actual Steinzeug pipes.

#### Issue #3: Plan Generation Quality
**Observation**: Plan is comprehensive and well-structured
**Language**: Correctly generated in German (document's native language)
**Sections**:
- chunk_analysis
- products_identified (3 products correctly identified)
- search_strategy (detailed search queries with fallbacks)

**Positive**: Plan follows expected format and provides good search guidance

#### Issue #4: Long Extraction Output
**Type**: Format/Structure Issue
**Details**:
- Extraction output is very verbose
- Multiple searches documented in detail
- Agent reasoning is exposed in output

**Potential Issue**: May exceed token limits or make validation difficult

## Awaiting Completion
Need to observe:
1. Guardrail validation phase
2. Whether output format matches expected Pydantic model
3. Final extraction quality assessment

## Recommendations (Pending)
To be completed after observing full run with guardrail validation.
