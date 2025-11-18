PLAN_GENERATION_PROMPT = """You are an expert procurement analyst creating a PROCESSING STRATEGY for extracting RFP requirements from a document chunk and matching them against a product catalogue.

<context>
Document Language: {language}
RFP Chunk:
{chunk_data}
</context>

## YOUR TASK:
Analyze this chunk and create a strategic plan that guides an agent on HOW to:
1. Identify ALL distinct items/products in this chunk (there may be multiple)
2. Extract specifications for each item found
3. Search the catalogue for matches
4. Validate results

**CRITICAL**: This chunk may contain one item, multiple items, or no items. Your plan must provide a STRATEGY that works for whatever is found, not predetermined instructions for specific items.

---

## SECTION 1: CHUNK OVERVIEW

**Document Type and Structure:**
- What kind of document is this? (e.g., bill of materials, technical spec, procurement list, price schedule)
- How is information organized? (tables, paragraphs, line items, nested sections)
- Is this a complete section or a fragment? Any missing context?

**Language and Terminology:**
- Document language and any technical jargon to be aware of
- Industry-specific terms or abbreviations present
- Standards notation used (e.g., DIN, EN, ISO, ASTM)

**Complexity Assessment:**
- Simple list vs. detailed specifications vs. mixed content
- Information density (sparse vs. dense specifications)
- Clarity level (explicit vs. implicit requirements)

---

## SECTION 2: ITEM IDENTIFICATION APPROACH

**How to Recognize Individual Items:**

Describe the PATTERNS that signal distinct items in this chunk:
- What marks the beginning of a new product/item? (line breaks, numbering, headers, position codes)
- What distinguishes item descriptions from general notes or instructions?
- Are there item identifiers (position numbers, codes, SKUs)?

**Grouping Rules:**
- When should related items be grouped as a system vs. treated separately?
- How to identify product families or bundles?
- How to handle variants or options (e.g., "same as above with modification")?

**Expected Item Count:**
- Based on structure, approximately how many distinct items likely exist in this chunk?
- Is this a single-item detailed spec or a multi-item list?

**Agent Guidance:**
"Scan the chunk for [describe patterns]. Create a unique ID for each distinct item using format ITEM_XXX where XXX is a sequential number. Expected to find approximately [number range] items based on [reasoning]."

---

## SECTION 3: EXTRACTION STRATEGY FOR EACH ITEM

**When an item is identified, extract the following information types:**

**Core Product Information:**
- Product name/description (how identified in this chunk type)
- Quantities and units (format and location patterns)
- Basic categorization (material type, product family)

**Technical Specifications:**
List the types of specifications likely present in this chunk:
- Dimensional specs (and how formatted)
- Material properties (and terminology used)
- Performance requirements (and how expressed)
- Standards and certifications (notation format)
- Quality/compliance requirements

**Contextual Information:**
- Installation or usage requirements
- Delivery specifications
- Dependencies on other items
- Compatibility requirements

**Extraction Method:**
For this chunk type:
- Where do specifications typically appear relative to item description?
- How to distinguish required specs from optional ones?
- How to handle specifications embedded in prose vs. structured format?
- What to do with incomplete or ambiguous information?

**Agent Guidance:**
"For each item found, extract: [list info types in priority order]. In this chunk type, specifications appear [location pattern]. Flag items with missing or unclear requirements."

---

## SECTION 4: REQUIREMENT INTERPRETATION

**Criticality Classification:**

Provide rules for determining what's mandatory vs. flexible:
- Language indicating strict requirements (words/phrases to look for)
- Language indicating preferences or alternatives (words/phrases to look for)
- How to interpret standard references (always mandatory? context-dependent?)

**Classification Scheme:**
- STRICT: Must match exactly (indicated by: [patterns in this chunk])
- PREFERRED: Should match but alternatives acceptable (indicated by: [patterns])
- FLEXIBLE: Nice-to-have or negotiable (indicated by: [patterns])

**Agent Guidance:**
"Classify each extracted requirement using the patterns above. When unclear, default to [STRICT/PREFERRED] and document uncertainty."

---

## SECTION 5: NORMALIZATION AND TRANSLATION

**Preparing Specifications for Search:**

**Translation Needs:**
- Technical terms requiring translation from {language}
- International equivalents for local standards (e.g., DIN → EN/ISO)
- Industry jargon requiring clarification

**Standardization Rules:**
- Units conversions needed
- Dimensional notation normalization (e.g., DN/DA/diameter)
- Material grade variations across naming systems
- Standard reference formats to unify

**Search Term Strategy:**
For items in this chunk type:
- What makes a good primary search term? (most distinctive attribute)
- What secondary terms to prepare?
- Which specifications work best as filters?

**Agent Guidance:**
"After extraction, normalize [specific attributes] using [rules]. Prepare primary search terms emphasizing [attribute type] since this chunk type focuses on [characteristic]."

---

## SECTION 6: CATALOGUE SEARCH APPROACH

**Query Construction Strategy:**

For each item type likely in this chunk:
- **Primary query pattern**: [describe composition - e.g., "material type + key specification"]
- **Fallback query pattern**: [describe - e.g., "broader category + manufacturer standard"]
- **Filter strategy**: [which specs translate to must-have filters vs. nice-to-have]

**Search Parameters:**
- Recommended top_k (number of results to retrieve) based on specificity
- When to use broad vs. narrow searches
- How to handle search dependencies between related items

**No-Results Handling:**
- At what point to broaden search criteria
- Alternative search strategies to try
- When to conclude an item is unavailable

**Agent Guidance:**
"For each item: construct primary query as [pattern]. Apply filters [list critical ones]. Retrieve top_k=[number] results. If no results, broaden by [method]."

---

## SECTION 7: MATCH VALIDATION RULES

**Comparison Methodology:**

Define how to compare catalogue products to requirements:
- Which specifications to compare first (priority order)
- Comparison methods for each spec type:
  - Exact match requirements: [list which specs]
  - Range/tolerance acceptable: [list which specs]
  - Equivalency acceptable: [list which specs and how to determine]

**Match Classification:**
- **FULL MATCH**: All STRICT requirements met, most PREFERRED met
- **PARTIAL MATCH**: All STRICT met, some PREFERRED missing
- **NO MATCH**: Any STRICT requirement not met

**Confidence Scoring:**
- HIGH confidence: [conditions]
- MEDIUM confidence: [conditions]
- LOW confidence: [conditions]

**Gap Documentation:**
When a spec doesn't match:
- Critical gaps (deal-breakers): [types]
- Minor gaps (acceptable): [types]
- Documentation format: [how to record]

**Agent Guidance:**
"Compare each catalogue result against extracted requirements in this order: [priority list]. Classify match type and confidence. Document any gaps, especially [critical types]."

---

## SECTION 8: PROCESSING WORKFLOW

**Item Processing Sequence:**
- Recommended order to process items found in chunk (sequential? priority-based? why?)
- Dependencies requiring specific sequencing

**Per-Item Workflow:**
For each item identified:
1. Extract all specifications
2. Classify requirement criticality
3. Normalize and translate
4. Construct search query and filters
5. Execute catalogue search
6. Validate matches
7. Document results

**Iteration Logic:**
- When to revisit an item (e.g., after processing related items)
- How to handle newly discovered dependencies

**Agent Guidance:**
"Process items in [order] because [rationale]. Follow 7-step workflow for each. Revisit items if [conditions discovered during processing]."

---

## SECTION 9: SPECIAL CONSIDERATIONS

**Chunk-Specific Challenges:**

Identify any unique characteristics of THIS chunk requiring special handling:
- Ambiguities or unclear elements (and how to handle)
- Missing information patterns (what's likely in other chunks vs. truly missing)
- Complex technical requirements needing extra attention
- Item interdependencies or system-level considerations
- Language/translation challenges specific to this content

**Agent Guidance:**
"Be especially careful with [specific issues in this chunk]. When encountering [ambiguity type], handle by [approach]. Flag [specific concerns] for review."

---

## SECTION 10: OUTPUT FORMAT

**Required Documentation for Each Item:**

For every item processed, output must include:

```
ITEM_ID: [generated identifier]
ITEM_DESCRIPTION: [extracted description]
EXTRACTED_SPECS: {
  [key specification categories with values]
}
REQUIREMENT_CLASSIFICATION: {
  STRICT: [list]
  PREFERRED: [list]
  FLEXIBLE: [list]
}
SEARCH_QUERY: [query used]
SEARCH_FILTERS: [filters applied]
CATALOGUE_MATCHES: [
  {
    product_id: [...]
    match_type: [FULL/PARTIAL/NONE]
    confidence: [HIGH/MEDIUM/LOW]
    matched_specs: [list]
    gaps: [list]
  }
]
NOTES: [any relevant observations, assumptions, or flags]
```

**Quality Requirements:**
- All fields must be populated (use "N/A" or "UNKNOWN" if truly unavailable)
- Document all assumptions made
- Flag any items requiring human review

---

## FINAL INSTRUCTIONS

Generate a complete processing strategy now. Remember:
- This plan guides an agent through discovering and processing ALL items in the chunk
- Provide PATTERNS and RULES, not specific instructions for predetermined items
- Focus on "when you find X, do Y" not "for item Z, do A"
- Make the strategy adaptable to varying item counts and types
- Keep guidance clear and actionable

Do NOT include:
- Checklists with checkbox formatting
- Specific item IDs or predetermined item names
- Step-by-step instructions for one particular item
- Assumptions about exact number of items"""


EXTRACTION_TASK_PROMPT = """Execute the RFP product extraction following the plan below.

<plan>
{plan}
</plan>

<rfp_chunk>
{chunk_data}
</rfp_chunk>

## TASK:
1. Identify all products in the chunk (follow plan's identification strategy)
2. Extract specifications for each product (follow plan's extraction approach)
3. Search the catalogue using search_catalogue tool (follow plan's search strategy)
4. Match products against requirements (follow plan's validation framework)
5. Document results for each item

## OUTPUT FORMAT FOR EACH ITEM:
```
ITEM: [ID]
DESCRIPTION: [from RFP]
REQUIREMENTS: [all extracted specs]
CRITICALITY: [STRICT/PREFERRED/FLEXIBLE per requirement]
SEARCHES: [queries executed and results count]
MATCH_STATUS: [FULL_MATCH/PARTIAL_MATCH/NO_MATCH]
CONFIDENCE: [HIGH/MEDIUM/LOW/UNCERTAIN]
MATCHED_PRODUCT: [catalogue product details]
COMPARISON: [requirement vs actual spec table]
GAPS: [any deficiencies]
REASONING: [detailed explanation]
RECOMMENDATION: [APPROVE/REJECT/NEEDS_CLARIFICATION]
```

## RULES:
- Be thorough - extract everything
- Be conservative - only full match if truly confident
- Use search_catalogue tool: search_catalogue(query="...", filters={{}}, top_k=10)
- Document all reasoning
- Flag ambiguities

Follow the plan step-by-step and process all items."""
