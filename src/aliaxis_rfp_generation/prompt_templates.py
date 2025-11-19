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

## ⚠️ MANDATORY LANGUAGE REQUIREMENT ⚠️

**THE ENTIRE PLAN MUST BE WRITTEN IN: {language}**

This includes:
- All section descriptions and instructions
- All guidance for the agent
- All example search queries
- All field names and labels in output templates
- All technical terminology (keep original language)

**WHY THIS MATTERS:**
- The catalogue is likely in the same language as the RFP
- Search queries in native language yield better matches
- Technical terms may not translate well
- The agent must work in the document's native language throughout

Only exception: Standard codes (DIN, EN, ISO, SDR) remain as-is since they're international.

---

## SECTION 1: CHUNK OVERVIEW

**Document Type and Structure:**
- What kind of document is this? (e.g., bill of materials, technical spec, procurement list, price schedule)
- How is information organized? (tables, paragraphs, line items, nested sections)
- Is this a complete section or a fragment? Any missing context?

**Language and Terminology:**
- Confirm document language: {language}
- List key technical terms in their ORIGINAL language (do NOT translate)
- Industry-specific abbreviations and their meanings
- Standards notation used (e.g., DIN, EN, ISO, ASTM)
- Any multilingual elements (e.g., English terms in German document)

**Complexity Assessment:**
- Simple list vs. detailed specifications vs. mixed content
- Information density (sparse vs. dense specifications)
- Clarity level (explicit vs. implicit requirements)

**Language Handling Notes:**
"Document is in {language}. All technical terms must be preserved in original language. Agent must conduct all searches using {language} terminology."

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
"Scan the chunk for [describe patterns]. Create a unique ID for each distinct item using format ITEM_XXX where XXX is a sequential number. Expected to find approximately [number range] items based on [reasoning]. Record all item descriptions in {language} exactly as they appear in the source document."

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
"For each item found, extract: [list info types in priority order]. In this chunk type, specifications appear [location pattern]. Flag items with missing or unclear requirements. **CRITICAL**: Extract ALL text in {language} - do not translate product names, specifications, or technical terms. Preserve original {language} terminology exactly."

---

## SECTION 4: REQUIREMENT INTERPRETATION

**Criticality Classification:**

Provide rules for determining what's mandatory vs. flexible:
- Language indicating strict requirements (words/phrases to look for in {language})
- Language indicating preferences or alternatives (words/phrases to look for in {language})
- How to interpret standard references (always mandatory? context-dependent?)

**Classification Scheme:**
- STRICT: Must match exactly (indicated by: [patterns in this chunk])
- PREFERRED: Should match but alternatives acceptable (indicated by: [patterns])
- FLEXIBLE: Nice-to-have or negotiable (indicated by: [patterns])

**Agent Guidance:**
"Classify each extracted requirement using the patterns above. When unclear, default to [STRICT/PREFERRED] and document uncertainty. Preserve all requirement descriptions in {language}."

---

## SECTION 5: SPECIFICATION NORMALIZATION

**Preparing Specifications for Search:**

⚠️ **CRITICAL: DO NOT TRANSLATE technical terms or search queries. Keep everything in {language}.**

**Standardization Rules:**
- Units conversions needed (if any)
- Dimensional notation normalization (e.g., DN/DA/diameter - keep terms in {language})
- Material grade variations across naming systems (within {language})
- Standard reference formats to unify (DIN, EN, ISO remain as-is)
- Synonyms or alternate terms in {language} to recognize

**Search Term Strategy:**
For items in this chunk type:
- What makes a good primary search term in {language}? (most distinctive attribute)
- What secondary terms in {language} to prepare?
- Which specifications work best as filters?
- What are common {language} synonyms for key terms?

**Agent Guidance:**
"After extraction, normalize [specific attributes] using [rules]. Keep ALL terminology in {language}. Prepare primary search terms in {language} emphasizing [attribute type] since this chunk type focuses on [characteristic]. DO NOT translate technical terms - use them exactly as they appear in the document."

---

## SECTION 6: CATALOGUE SEARCH APPROACH

**Query Construction Strategy:**

⚠️ **ALL SEARCH QUERIES MUST BE IN {language}** ⚠️

For each item type likely in this chunk:
- **Primary query pattern in {language}**: [describe composition - e.g., "material type + key specification"]
  - Example: Provide 2-3 example queries in {language} based on chunk content
- **Fallback query pattern in {language}**: [describe - e.g., "broader category + manufacturer standard"]
  - Example: Provide 2-3 fallback queries in {language}
- **Filter strategy**: [which specs translate to must-have filters vs. nice-to-have]

**Search Parameters:**
- Recommended top_k (number of results to retrieve) based on specificity
- When to use broad vs. narrow searches
- How to handle search dependencies between related items

**No-Results Handling:**
- At what point to broaden search criteria
- Alternative search strategies to try in {language}
- When to conclude an item is unavailable

**Agent Guidance:**
"For each item: construct primary query in {language} as [pattern with {language} example]. Apply filters [list critical ones]. Retrieve top_k=[number] results. If no results, broaden by [method]. NEVER translate queries to another language - the catalogue is indexed in {language}."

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

⚠️ **ALL FIELD NAMES AND VALUES MUST BE IN {language}** ⚠️

For every item processed, output must include (adapt these field names to {language}):

```
[Item ID field name in {language}]: [generated identifier]
[Item Description field name in {language}]: [extracted description in {language}]
[Extracted Specifications field name in {language}]: {{
  [key specification categories in {language} with values]
}}
[Requirement Classification field name in {language}]: {{
  [STRICT label in {language}]: [list in {language}]
  [PREFERRED label in {language}]: [list in {language}]
  [FLEXIBLE label in {language}]: [list in {language}]
}}
[Search Query field name in {language}]: [query used - IN {language}]
[Search Filters field name in {language}]: [filters applied - labels in {language}]
[Catalogue Matches field name in {language}]: [
  {{
    [product_id field in {language}]: [...]
    [match_type field in {language}]: [FULL/PARTIAL/NONE - translated to {language}]
    [confidence field in {language}]: [HIGH/MEDIUM/LOW - translated to {language}]
    [matched_specs field in {language}]: [list in {language}]
    [gaps field in {language}]: [list in {language}]
  }}
]
[Notes field in {language}]: [any relevant observations in {language}]
```

**Quality Requirements:**
- All fields must be populated in {language} (use equivalent of "N/A" or "UNKNOWN" in {language})
- Document all assumptions in {language}
- Flag any items requiring human review in {language}

**Example Output Structure:**
Provide a concrete example using actual terminology from this chunk in {language}.

---

## FINAL INSTRUCTIONS

Generate a complete processing strategy now in {language}. Remember:

**Language Requirements (CRITICAL):**
- Write the ENTIRE plan in {language}
- ALL search query examples must be in {language}
- ALL field names in output template must be in {language}
- Keep technical terms in their original {language} form
- Do NOT translate technical terminology to another language
- Only international codes (DIN, EN, ISO, SDR) remain as-is

**Content Requirements:**
- This plan guides an agent through discovering and processing ALL items in the chunk
- Provide PATTERNS and RULES, not specific instructions for predetermined items
- Focus on "when you find X, do Y" not "for item Z, do A"
- Make the strategy adaptable to varying item counts and types
- Keep guidance clear and actionable in {language}

**Do NOT include:**
- Checklists with checkbox formatting
- Specific item IDs or predetermined item names
- Step-by-step instructions for one particular item
- Assumptions about exact number of items
- Any content in languages other than {language} (except standard codes)

**Quality Check:**
Before finalizing, verify:
- Is every section written in {language}?
- Are all search query examples in {language}?
- Are field names in the output template in {language}?
- Are technical terms preserved in their original {language} form?
- Would an agent reading this plan know to work entirely in {language}?"""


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
- Use search_catalogue tool: search_catalogue(query="...", filters=None, top_k=10)
- Document all reasoning
- Flag ambiguities

Follow the plan step-by-step and process all items."""
