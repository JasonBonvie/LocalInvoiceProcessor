# Search Strategy & Prompt Engineering Methodology

## Overview

This document describes the iterative approach used to develop and optimize the product search strategy for matching RFP requirements against the Aliaxis product catalogue in Pinecone.

## Search Architecture

### Components

1. **Vector Database**: Pinecone with OpenAI `text-embedding-3-large` embeddings
2. **Reranking**: Cohere `rerank-3.5` for result refinement
3. **Agent**: CrewAI LiteAgent with Claude Sonnet for extraction
4. **Evaluation**: LLM-as-judge guardrail for quality control

### Search Flow

```
RFP Chunk → Extraction Plan → Search Queries → Pinecone → Rerank → Match Decision
                ↑                                              ↓
                └────────── Discovery Refinement ──────────────┘
```

## Prompt Engineering Iterations

### Iteration 1: Naive Search

**Approach**: Single search per product using exact RFP text

**Problem**: Poor recall - technical terms in RFP don't match catalogue indexing

**Example**:
- RFP: "Kugelhahn mit Flanschanschluss DN50"
- Catalogue: "VKD DualBlock Kugelhahn PP-H Festflansch d63 DN50"

### Iteration 2: Multi-Phase Search

**Approach**: 7 sequential search phases with increasing specificity

**Phases**:
1. Direct terms from RFP
2. With SDR/PN class
3. With manufacturing method
4. Commercial code search
5. Product code search
6. Discovery-based refinement
7. Broadened fallback

**Problem**: Token overflow after 7 searches (203K > 200K limit)

### Iteration 3: Consolidated Search (Current)

**Approach**: 4 focused phases with early-exit conditions

**Phases**:
```
Phase 1 - Direct Terms + Commercial Code (BEST - combine for precision):
  Query: "[Produkttyp] [Winkel] [Material] SDR[X] d[Y] kurz formgespritzt"
  OR: "GBE-SDR17 d[XXX]" / "PE 11.94.517 d[XXX]"

Phase 2 - Discovery Refinement (if family name found in Phase 1):
  Query: "[Discovered Family Name] SDR[X] d[Y]"

Phase 3 - Broadened with SDR (fallback):
  Query: "[Produkttyp] PE SDR[X] d[Y]"

Phase 4 - Last Resort (only for valves/non-PE products):
  Query: "[Produkttyp] d[X]"
```

**Key Insight**: Combining related strategies reduces searches while maintaining coverage.

## Search Query Design Principles

### 1. Language Matching

The catalogue is indexed in German. English queries dramatically reduce recall.

**Bad**: `"ball valve DN50 flanged"`
**Good**: `"Kugelhahn DN50 Flansch"`

This is enforced in the prompt with explicit guidance:

```xml
<language_check>
**KRITISCH: Prüfe ob Suchanfragen auf Deutsch sind!**

Der Katalog ist auf Deutsch indexiert. Englische Suchbegriffe führen zu schlechten Ergebnissen.

Wenn der Agent englische Begriffe verwendet hat:
- ball valve → Kugelhahn
- butterfly valve → Absperrklappe
- actuator → Stellantrieb / Antrieb
- union → Verschraubung
- insert piece → Einlegeteil
- socket → Muffe / Klebemuffe
</language_check>
```

### 2. Dimension Notation

The catalogue uses `d` (outer diameter) for search, `DN` for verification.

**Search**: `"Kugelhahn PP-H d63"` (uses outer diameter)
**Verify**: Check that result shows `DN50` (nominal diameter)

### 3. SDR/PN Class Inclusion

Pressure class is critical for PE fittings:
- PN10 → SDR17
- PN16 → SDR11

**Query Pattern**: `"Bogen 90 PE SDR17 d500"` includes pressure class

### 4. Manufacturing Method

For PE fittings, manufacturing method affects product family:
- `formgespritzt` (injection molded) → GBE/GKE codes
- `gedrückt` (pressed) → SBE codes

**Query Pattern**: `"Bogen PE SDR17 d500 kurz formgespritzt"`

### 5. Commercial Code Search

Most precise search method when code patterns are known:

**Examples**:
- `"GBE17500"` - PE elbow SDR17 d500
- `"VKDDB063"` - Ball valve VKD DualBlock d63
- `"FKOFNC160F"` - Butterfly valve pneumatic d160 FKM

## Discovery-Based Refinement

### Concept

Use information discovered in initial searches to refine subsequent queries.

### Process

1. **Initial Search**: `"Kugelhahn PP-H Verschraubung d63"`
2. **Discover Family**: Results mention "VKD DualBlock"
3. **Refined Search**: `"VKD DualBlock d63 DN50"`

### Implementation in Prompt

```xml
<search_phases>
Phase 2 - Discovery Refinement (if family name found in Phase 1):
  Query: "[Discovered Family Name] SDR[X] d[Y]"
  Example: Found "VKD DualBlock" → Search "VKD DualBlock PP-H d63"
</search_phases>
```

## Match Classification

### Match Types

| Type | Definition | Action |
|------|------------|--------|
| EXCELLENT | Exact product, correct dimensions, confidence > 0.9 | Stop searching |
| GOOD | Correct type, correct dimensions, minor variation | Continue if < 4 searches |
| PARTIAL | Correct type, dimension uncertainty | Continue searching |
| NO_MATCH | Not in catalogue after 4 searches | Document and move on |
| ALTERNATIVE | Same type, different material/variant | Offer as option |

### Confidence Scoring

```
EXCELLENT (0.9-1.0): Exact match on type + dimensions + material
GOOD (0.7-0.89): Correct type + dimensions, different variant
PARTIAL (0.5-0.69): Correct type, dimension needs verification
LOW (< 0.5): Uncertain match, requires manual review
```

## Mandatory Search Protocol

### Requirements

```xml
<mandatory_search_protocol>
For EACH product, execute a MINIMUM of 2 search attempts.
Only stop before 2 attempts if you find an EXCELLENT match with confidence > 0.9.
GOOD or PARTIAL matches REQUIRE continuing to search for EXCELLENT.
Document every search attempt - this is critical for quality evaluation.
Maximum 4 searches per product to avoid context overflow.
</mandatory_search_protocol>
```

### Rationale

1. **Minimum 2 searches**: Ensures alternative formulations are tried
2. **Early exit for EXCELLENT**: Avoids unnecessary searches when confident
3. **Maximum 4 searches**: Prevents token overflow
4. **Documentation requirement**: Enables quality evaluation via guardrail

## Quality Evaluation (LLM-as-Judge)

### Evaluation Dimensions

1. **Search Effort Quality (50%)**
   - Minimum 2 documented searches per product
   - Progressive refinement visible
   - Discovery-based refinement used when applicable
   - All queries in German

2. **Match Accuracy (50%)**
   - Correct dimensions (d for search, DN for verify)
   - Appropriate confidence levels
   - Proper NO_MATCH documentation

### Scoring Formula

```python
# Dynamic weighting based on match accuracy
if match_accuracy >= 0.8:
    overall_score = search_effort × 0.15 + match_accuracy × 0.85
elif match_accuracy >= 0.5:
    overall_score = search_effort × 0.35 + match_accuracy × 0.65
else:
    overall_score = search_effort × 0.60 + match_accuracy × 0.40

passed = overall_score >= 0.7
```

### Feedback Generation

When evaluation fails, feedback is:
1. In German (matching the agent's working language)
2. Actionable (specific query suggestions)
3. Concise (2-3 sentences max)

**Example**:
```
"Englische Suchbegriffe 'ball valve' und 'actuator' verwendet.
Nutze stattdessen: 'Kugelhahn PP-H Verschraubung d63' und
'Stellantrieb Absperrklappe DN150'."
```

## Lessons Learned

### What Worked

1. **Combining search phases**: Reduces token usage without sacrificing coverage
2. **Discovery refinement**: Dramatically improves recall for product families
3. **German-only queries**: Essential for the German-indexed catalogue
4. **Commercial code searches**: Most precise when patterns are known
5. **Early exit conditions**: Prevents over-searching for clear matches

### What Didn't Work

1. **7-phase sequential search**: Too many searches, token overflow
2. **English queries**: Near-zero recall on German catalogue
3. **Dimension-only searches**: Too broad, poor precision
4. **Strict minimum search requirements**: Wasted searches on obvious matches

### Trade-offs

| Decision | Benefit | Cost |
|----------|---------|------|
| Max 4 searches | Token safety | May miss edge cases |
| 3 results per search | 40% token reduction | Slightly lower recall |
| 2 metadata fields | 90% token reduction | Less context for agent |
| Early exit on EXCELLENT | Faster processing | Risk of false positives |

## Future Improvements

1. **Adaptive search count**: Base maximum searches on remaining token budget
2. **Query templates**: Pre-defined templates for common product categories
3. **Caching**: Store successful query patterns for similar products
4. **Hybrid search**: Combine vector search with keyword filtering
5. **Feedback loop**: Use evaluation feedback to improve prompts automatically
