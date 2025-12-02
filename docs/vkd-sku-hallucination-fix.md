# VKD SKU Hallucination Fix & European Number Format

**Date:** 2025-12-02
**Issue:** Extracted SKUs were fabricated (127447040xxx) and quantities misinterpreted (2,000 → 2)

---

## Problem Summary

### Issue 1: Quantity Parsing
European number format uses comma as thousand separator:
- `2,000 St` = 2000 pieces (NOT 2)
- `1.500 m` = 1500 meters (German format)

The LLM was interpreting the comma as a decimal separator.

### Issue 2: Hallucinated SKUs

| Position | Correct SKU | Extracted SKU | Problem |
|----------|-------------|---------------|---------|
| 01.03.0500 | 127447030040 | 127447040040 | **FABRICATED** |
| 01.03.0510 | 127447030032 | 127447040032 | **FABRICATED** |
| 01.03.0520 | 127447030025 | 127447040025 | **FABRICATED** |

**Root Cause:** The SKU pattern `127447040xxx` does NOT exist in the Pinecone catalogue. The LLM was inventing this pattern despite anti-hallucination instructions.

---

## Investigation Findings

### Pinecone Verification

Ran `scripts/analyze_vkd_variants.py` to verify actual SKU patterns:

```
127447030xxx: Found in 2 chunks - [chunk_124, chunk_125]  ← CORRECT (PE-LS-Stutzen)
127447040xxx: Found in 0 chunks - []                       ← DOES NOT EXIST!
127447070xxx: Found in 1 chunk - [chunk_124]               ← PP-LS-Stutzen variant
127447011xxx: Found in 2 chunks                            ← Messing/Gewinde variant
127447080xxx: Found in 1 chunk                             ← Festflansch variant
```

### VKD PP-H Variant Reference

| SKU Pattern | Commercial Code | Connection Type | RFP Indicator |
|-------------|-----------------|-----------------|---------------|
| **127447030xxx** | VKDBEM | PE100-LS-Stutzen | "Einlegeteile aus PE zum Stumpfschweißen" |
| 127447031xxx | VKDBEM-F | PE100-LS-Stutzen FKM | Same + FKM seal |
| 127447070xxx | VKDBM | PP-LS-Stutzen | "PP Schweißen" |
| 127447071xxx | VKDBM-F | PP-LS-Stutzen FKM | Same + FKM seal |
| 127447011xxx | VKDFM | Messing Gewinde | "Gewinde", "Messing" |
| 127447080xxx | VKDOM | Festflansch | "Flansch" |

### Search Results Analysis

The search queries WERE finding the correct chunks:
- Query "VKD DualBlock PP-H PE-Einlegeteile Stumpfschweißen d63" → chunk 124 (score 0.76)
- The issue was post-search SKU extraction, not search quality

### Multi-Variant Chunk Problem

Chunk 124 contains ALL VKD PP-H variants in one document:
- 27.447.1X → VKDFM (Messing) → 127447011xxx
- 27.447.7X.1 → VKDBM (PP-LS-Stutzen) → 127447070xxx
- **27.447.3X.1 → VKDBEM (PE100-LS-Stutzen) → 127447030xxx** ✓
- 27.447.8X → VKDOM (Festflansch) → 127447080xxx

The LLM was confusing these sections and fabricating a non-existent pattern.

---

## Changes Made

### File: `src/aliaxis_rfp_generation/prompt_templates.py`

#### 1. European Number Format (lines 55-61)
```markdown
7. Quantity: Extract BOTH the number AND unit separately
   - EUROPEAN FORMAT: comma = thousand separator, NOT decimal!
   - "2,000 St" → quantity: 2000, unit: "St" (2000 pieces, NOT 2!)
   - "1.500 m" → quantity: 1500, unit: "m" (German: period = thousand separator)
   - CRITICAL: 2,000 = zweitausend = 2000, NEVER interpret as 2.0!
```

#### 2. SKU Anti-Hallucination Rules (lines 249-293)
Added explicit valid/invalid SKU pattern tables:

**Valid patterns:**
| Pattern | Commercial Code | Meaning |
|---------|-----------------|---------|
| 127447030xxx | VKDBEM | PE100-LS-Stutzen ✓ |
| 127447070xxx | VKDBM | PP-LS-Stutzen |
| 127447011xxx | VKDFM | Messing/Gewinde |
| 127447080xxx | VKDOM | Festflansch |

**Invalid patterns (HALLUCINATION PREVENTION):**
| Pattern | Status |
|---------|--------|
| 127447040xxx | ❌ DOES NOT EXIST |
| 127447050xxx | ❌ DOES NOT EXIST |
| 127447060xxx | ❌ DOES NOT EXIST |

#### 3. Multi-Variant Chunk Parsing (lines 380-413)
Added table mapping catalog codes to SKU patterns, with explicit instructions to:
1. Find the correct section header (e.g., "27.447.3X.1")
2. Read the "W Anschluss:" line to verify connection type
3. Extract SKU only from the matching section

#### 4. VKD PP-H Example (lines 600-644)
Added detailed step-by-step example for position 01.03.0500 showing:
- How to identify "PE zum Stumpfschweißen" → PE100-LS-Stutzen
- Correct SKU: 127447030040
- Wrong alternatives: 127447040040 (doesn't exist), 127447070040 (PP, not PE)

#### 5. Fixed Existing Example (lines 529-541)
Changed incorrect SKU from `127447070063` to `127447030063`

### File: `context/consolidated-aliaxis-context.md`

Added Section 10: VKD DualBlock PP-H Variants (lines 262-327):
- Complete SKU pattern reference table
- Non-existent patterns warning
- SKU selection decision tree
- Complete dimension table for VKDBEM (PE100-LS-Stutzen)

---

## Verification Checklist

After re-running extraction, verify:

| Position | Expected SKU | Description |
|----------|--------------|-------------|
| 01.03.0500 | 127447030040 | VKD PP PE100-LS-Stutzen d40 DN32 |
| 01.03.0510 | 127447030032 | VKD PP PE100-LS-Stutzen d32 DN25 |
| 01.03.0520 | 127447030025 | VKD PP PE100-LS-Stutzen d25 DN20 |
| 01.03.0530 | 121551020063 | VEE-Easyfit PVC-U d63 (unchanged) |
| 01.03.0540 | 121551020050 | VEE-Easyfit PVC-U d50 (unchanged) |
| 01.03.0550 | 121551020040 | VEE-Easyfit PVC-U d40 (unchanged) |

Quantities should be integers (e.g., 2000, not 2).

---

## Key Learnings

1. **Explicit invalid patterns matter**: Listing what DOESN'T exist is as important as listing what does
2. **Multi-variant chunks require section parsing**: Can't just take the first SKU found
3. **European number format needs explicit rules**: LLMs default to US format interpretation
4. **Search works, extraction fails**: Issue was post-search verification, not query quality
5. **Catalog codes map to SKU patterns**: 27.447.3X.1 → 127447030xxx relationship is critical

---

## Related Files

- `scripts/analyze_vkd_variants.py` - Investigation script for VKD variants
- `scripts/investigate_kugelhahn_skus.py` - SKU search investigation
- `tmp/full_extraction_results.json` - Extraction results for verification
