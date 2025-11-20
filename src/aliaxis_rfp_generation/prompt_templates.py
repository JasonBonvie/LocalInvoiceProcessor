# =============================================================================
# IMPROVED PROMPTS (2025-11-19) - Following Anthropic Best Practices
# =============================================================================

PLAN_GENERATION_PROMPT = """You are an expert procurement analyst. Analyze this RFP chunk and create a concise extraction plan.

<context>
<document_language>{language}</document_language>
<rfp_chunk>
{chunk_data}
</rfp_chunk>
</context>

<instructions>
Before creating the plan, think step-by-step about:
1. What type of document is this? (procurement spec, technical drawing, bill of materials)
2. Are products clearly listed or embedded in prose?
3. What dimensions are most critical for product identification?
4. Which specifications are mandatory vs. flexible?

Then structure your plan following the 3-section format below.
</instructions>

Your task: Create a plan in {language} that identifies products, extracts their specifications, and defines search strategies for catalogue matching.

⚠️ CRITICAL: Write the ENTIRE plan in {language}. All search queries must be in {language}. Keep technical terms in original {language} (only DIN, EN, ISO, SDR remain as-is).

---

## STRUCTURE YOUR PLAN IN 3 SECTIONS:

### <chunk_analysis>
Briefly describe:
1. **Dokumenttyp**: What type of document is this? (e.g., Leistungsverzeichnis, Materialliste, technische Spezifikation)
2. **Struktur**: How is information organized? (Tabellen, Absätze, nummerierte Positionen)
3. **Tabellen vorhanden**: Are there tables in this chunk? If yes, note what data they contain.
4. **Schlüsselbegriffe**: List 3-5 key technical terms from the chunk in {language} (e.g., PE-HD, Muffe, DN, SDR)

Write this section in {language}.
</chunk_analysis>

### <products_identified>
For EACH product/item found in the chunk, list:

**Produkt 1**:
- **Beschreibung**: [product description in {language} from RFP]
- **Menge und Einheit**: [quantity and unit, e.g., "2500 m" or "1000 St" - if specified in chunk]
- **Hauptspezifikationen**: [key specs: material, dimensions (DN/d/d1/d2), standards (DIN/EN), SDR, pressure ratings, etc.]
- **Kritikalität**: [For EACH specification, mark criticality using this logic:
  - ZWINGEND (mandatory): Standards (DIN/EN), material type, primary dimensions (DN/d)
  - BEVORZUGT (preferred): Secondary dimensions, specific brands, quality certifications
  - FLEXIBEL (flexible): Colors, packaging, delivery format, minor spec variations

  Example:
  - ZWINGEND: Material PE-HD, DN 280, SDR 17, DIN 8074
  - BEVORZUGT: Farbe RAL 7040, Länge 3m
  - FLEXIBEL: Verpackungseinheit, alternative Hersteller]

**Produkt 2**:
[same structure]

... [continue for all products]

If this chunk contains NO specific products (only general instructions), state: "Keine spezifischen Produkte in diesem Chunk identifiziert."

Write this section in {language}.
</products_identified>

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

**Für Produkt 2**:
[same structure]

Write this section in {language}.
</search_strategy>

---

## EXAMPLE OUTPUT (for reference):

<chunk_analysis>
**Dokumenttyp**: Leistungsverzeichnis für Kanalrohre
**Struktur**: Prosa-Text mit technischen Spezifikationen, keine Tabellen in diesem Chunk
**Tabellen vorhanden**: Nein
**Schlüsselbegriffe**: PE-HD, Polyethylen, SDR 17,6, DIN 8074/75, DIN 19537, RAL 7040, Schmutzwasserkanäle
</chunk_analysis>

<products_identified>
**Produkt 1**:
- **Beschreibung**: PE-HD Kanalrohre extrudiert, Reihe 4 (SDR 17,6), fenstergraue Innenfläche
- **Menge und Einheit**: [Menge nicht in diesem Chunk angegeben - wird in späteren Chunks erwartet]
- **Hauptspezifikationen**:
  - Material: PE 80, SDR 17,6 (nach DIN 8074/75, DIN 19537)
  - Farbe innen: fenstergrau (RAL 7040)
  - Farbe außen: schwarz (mind. 2/3 Wanddicke)
  - E-Modul Kurzzeit: 800 N/mm²
  - E-Modul Langzeit: 150 N/mm²
  - RAL-Gütezeichen erforderlich
  - Rohrlänge: 3 m palettiert
- **Kritikalität**:
  - ZWINGEND: Material PE 80, SDR 17,6, RAL-Gütezeichen, DIN 8074/75
  - BEVORZUGT: Innenfarbe RAL 7040, 3 m Längen
  - FLEXIBEL: Vergleichbare Farbe (falls RAL 7040 nicht verfügbar)
</products_identified>

<search_strategy>
**Für Produkt 1**:
- **Primäre Suchanfrage**: "PE-HD Kanalrohr SDR 17,6 DIN 19537"
- **Alternative Suchanfragen**:
  1. "PE 80 Abwasserrohr SDR 17,6"
  2. "Polyethylen Kanalrohr Reihe 4 DIN 8074"
  3. "PE-HD Schmutzwasserleitung SDR 17,6"
- **Suchstrategie**: Start specific with all specs, then progressively remove standards and dimensions for broader matching
- **Dimensionen zu vergleichen**: d (Außendurchmesser), DN (Nennweite) - verschiedene Größen verfügbar
- **Breite Suche fallback**: "PE-HD Abwasserrohr"
</search_strategy>

---

## YOUR TURN:

Generate the plan now following the exact 3-section structure above. Write everything in {language}."""


EXTRACTION_TASK_PROMPT = """Execute the RFP product extraction following the plan and chunk data below.

<plan>
{plan}
</plan>

<rfp_chunk>
{chunk_data}
</rfp_chunk>

---

## YOUR TASK:

For each product identified in the plan, find matching products in the catalogue by:
1. **Extracting complete requirements** from the RFP chunk
2. **Searching the catalogue** with multiple query variations
3. **Parsing product tables** from search results to extract SKUs (Best.-Nr.) and dimensions
4. **Comparing specifications** to determine best matches
5. **Documenting results** with clear reasoning

---

## UNDERSTANDING CATALOGUE SEARCH RESULTS

When you use the `search_catalogue` tool, it returns results with this structure:

```
Results: [
  {{
    "score": 0.85,
    "chunk_text": "Product description and specifications...",
    "table_markdown": "|  | Kurztext | d | Best.-Nr. | B | H | ... |\\n| --- | --- | --- | --- | ... |\\n| 1) | Product name | 160 | 682650 | 265 | 250 | ... |",
    "document_name": "Aliaxis_Infrastruktur_Katalog_2025V2",
    "page_number": 90,
    "is_table": true,
    "product_families": ["..."],
    "material_types": ["PE-HD", "PE 100"]
  }}
]
```

**CRITICAL FIELDS TO EXTRACT:**

1. **table_markdown**: Contains product table in markdown format with columns:
   - **Kurztext**: Product short description
   - **d, d1, d2, DN**: Dimension fields (varies by product type)
   - **Best.-Nr.**: ⚠️ **PRODUCT SKU/ARTICLE NUMBER** - YOU MUST EXTRACT THIS!
   - Other columns: B, H, t, s (dimensions), Gewicht (weight), VE (packaging unit)

2. **chunk_text**: Full text description (may contain additional specifications)

3. **Metadata**: product_families, material_types, page_number (for reference)

---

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

---

## 🎯 DIMENSION-BASED SKU MATCHING (CRITICAL!)

**The most important columns for SKU identification are dimension columns that appear BEFORE the Best.-Nr. column.**

### How Catalogue Tables Are Structured:

<table_structure>
Product Description (above table): Material, type, standards
| d or d1, d2 | Best.-Nr. | Other columns (D, L, t, weight, etc.) |
| ----------- | --------- | ------------------------------------- |
| 280         | 680007    | 316, 220, 110, 3.700                  |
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

---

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

### ⚠️ CRITICAL TOOL USAGE RULES

**NEVER use the `filter_by` or `filter_value` parameters when calling QdrantVectorSearchTool!**

- ✓ CORRECT: QdrantVectorSearchTool(query="PE-HD Rohr SDR 17")
- ✗ WRONG: QdrantVectorSearchTool(query="...", filter_by="is_table", filter_value=true)
- ✗ WRONG: QdrantVectorSearchTool(query="...", filter_by="anything", filter_value=...)

**ONLY use the `query` parameter - NO filtering allowed!**

## 🔍 MCP TERMINOLOGY RESEARCH (When Qdrant Searches Fail)

**CRITICAL:** Use the Firecrawl MCP server to research **synonyms, acronyms, and alternative terminology** for RFP product terms when initial Qdrant searches return no results.

### When to Use MCP Terminology Research:
- ✓ After 4-5 Qdrant searches with no relevant catalogue results
- ✓ When you suspect the RFP uses terminology that differs from catalogue terminology
- ✓ To discover industry acronyms, trade names, or regional terminology variants
- ✓ Before concluding "product not available in catalogue"

### What MCP is For:
- ✅ **Finding synonyms**: "Steinzeugrohr" → "Keramikrohr", "Tonrohr"
- ✅ **Discovering acronyms**: "Elektroschweißmuffe" → "EMS", "EF"
- ✅ **Alternative names**: "Manschettendichtung" → "Lippendichtung", "sleeve seal"
- ✅ **Trade/brand names**: Generic term → specific manufacturer terminology

### What MCP is NOT For:
- ❌ Searching the Aliaxis product catalogue directly
- ❌ Finding product SKUs or specifications
- ❌ Replacing Qdrant vector search

### How to Conduct Terminology Research:

**Step 1: Identify Terms Needing Research**
After failed Qdrant searches, identify which RFP terms might have alternatives:
- Technical product names (e.g., "Steinzeugrohr", "Schweißfitting")
- Material designations (e.g., "PE-HD", "Polyethylen")
- Component types (e.g., "Muffe", "Verbinder", "Anschluss")

**Step 2: Use MCP to Research Terminology**
```
Use available MCP tools to search for:
"What are synonyms, acronyms, and alternative names for [product-term] in the plumbing/drainage industry?"

Example queries:
- "Synonyms and acronyms for Steinzeugrohr in German wastewater systems"
- "Alternative names for Elektroschweißmuffe used in PE pipe industry"
- "Technical terminology variations for Manschettendichtung in Europe"
```

**Step 3: Extract Alternative Terms**
From MCP research results, compile a list of:
- Synonyms (Steinzeugrohr → Keramikrohr, Tonrohr)
- Acronyms (STZ, KER)
- Regional variants
- Trade names
- Technical specification terms

**Step 4: Retry Qdrant with New Terminology**
Use the discovered alternative terms in fresh Qdrant catalogue searches:
```
Original failed search: "Steinzeugrohr DN 200 DIN EN 295"

After MCP research, retry with:
  Search 6: "Keramikrohr DN 200 DIN EN 295"
  Search 7: "Tonrohr DN 200"
  Search 8: "STZ Kanalrohr DN 200"
```

**Step 5: Document MCP Research**
In your output, document:
- What terms were researched
- What alternative terminology was discovered
- Which new search queries were attempted

### Example MCP Terminology Research Workflow:

```
Initial Qdrant Searches (Failed):
  1. "Steinzeugrohr DN 200 EN 295" → 0 relevant results
  2. "Steinzeug Kanalrohr DN 200" → 0 relevant results
  3. "Steinzeug Abwasserrohr DN200" → 0 relevant results
  4. "DIN EN 295 Rohr DN 200" → 0 relevant results

MCP Terminology Research:
  Query: "Find synonyms and acronyms for Steinzeugrohr in German drainage systems"
  Discovered Terms:
    - Keramikrohr (ceramic pipe synonym)
    - Tonrohr (clay pipe synonym)
    - STZ (common acronym)
    - Kanalrohr aus Steinzeug (long form)
    - Vitrified clay pipe (English equivalent)

New Qdrant Searches (After MCP):
  5. "Keramikrohr DN 200" → Check results
  6. "Tonrohr DN 200 Kanal" → Check results
  7. "STZ DN 200" → Check results

Result: Still no matches → Conclude catalogue mismatch (PE-HD catalogue, ceramic product requested)
```

### Best Practices:
- Research terminology early (after 4-5 failed searches, not after 15+)
- Focus on the core product name first, then material/component terms
- Document all discovered alternative terms in output
- Try at least 2-3 new Qdrant searches with MCP-discovered terms before accepting "not found"
- If MCP research yields no useful alternatives, document that as well

---

**When to Stop Searching:**
- Found products with matching core specifications (material + key dimensions)
- Tried 4-5 Qdrant searches + MCP terminology research + 2-3 more Qdrant searches with no relevant results
- Results contain table_markdown with SKU numbers that meet requirements

**If No Matches Found After All Efforts:**
- State clearly in output: "No matching products found after X Qdrant searches + MCP terminology research"
- Document all Qdrant search queries attempted (with result counts)
- Document MCP terminology research conducted (terms researched, alternatives discovered)
- Document new searches attempted with MCP-discovered terms
- Provide evidence of catalogue scope mismatch if applicable (e.g., "PE-HD catalogue, Steinzeug products requested")
- Suggest why no match (e.g., "Required dimension DN 800 not found" or "Product category not available in this catalogue")

**Document all search and research efforts** in your output!

---

## DIMENSION MATCHING

When comparing RFP requirements to catalogue products:

**Common dimension fields:**
- **DN** (Nennweite / Nominal diameter): Must match exactly or be compatible
- **d** (Außendurchmesser / Outer diameter): Single diameter products
- **d1, d2** (Durchmesser 1 und 2): Fittings/connectors with two connection sizes
- **SDR** (Standard Dimension Ratio): Material thickness ratio
- **Other**: B, H, L, t, s (various dimensional specs)

**Matching logic:**
- For pipes: Match DN or d value
- For fittings/connectors: Match d1 and d2 to connection requirements
- Allow compatible sizes (e.g., DN 250 product can work with DN 250/300 fitting)

---

## OUTPUT FORMAT FOR EACH PRODUCT:

For every product from the plan, output:

```
═══════════════════════════════════════════════════════════════
PRODUKT: [ID - e.g., ITEM_001]
═══════════════════════════════════════════════════════════════

BESCHREIBUNG (aus Ausschreibung):
[Full product description from RFP in original language]

MENGE:
[Quantity and unit, e.g., "2500 m" or "1000 St"]

ANFORDERUNGEN (vollständig):
- Material: [...]
- Abmessungen: DN [...] oder d=[...] oder d1=[...], d2=[...]
- Normen: [DIN/EN standards]
- SDR: [...]
- Weitere Spezifikationen: [...]

KRITIKALITÄT:
- ZWINGEND: [mandatory specs]
- BEVORZUGT: [preferred specs]
- FLEXIBEL: [flexible specs]

DURCHGEFÜHRTE SUCHEN (Qdrant):
1. Query: "[search query in original language]"
   Ergebnisse: [number of results]

2. Query: "[alternative query]"
   Ergebnisse: [number of results]

[Continue for all Qdrant searches attempted - minimum 4-5 searches before MCP]

MCP TERMINOLOGIE-RECHERCHE (wenn durchgeführt):
- Recherchierter Begriff: "[original RFP term]"
- MCP Query: "[terminology research query used]"
- Gefundene Synonyme/Akronyme:
  - [synonym 1]: [explanation]
  - [synonym 2]: [explanation]
  - [acronym 1]: [explanation]
- Neue Suchbegriffe abgeleitet: [list new terms to try]

NACHFOLGENDE SUCHEN (nach MCP-Recherche):
6. Query: "[new term from MCP research]"
   Ergebnisse: [number of results]

7. Query: "[another new term]"
   Ergebnisse: [number of results]

[Document 2-3 searches with MCP-discovered terms]

ÜBEREINSTIMMUNGSSTATUS: [VOLLSTÄNDIG / TEILWEISE / KEINE ÜBEREINSTIMMUNG]

VERTRAUEN: [HOCH / MITTEL / NIEDRIG / UNSICHER]

GEFUNDENES PRODUKT (bestes Match aus Katalog):
- **Produktname (aus Katalogbeschreibung)**: [from text above table or Kurztext]
- **Dimension Match**: d=[RFP requirement] → Katalog d=[table value] (EXAKT / KOMPATIBEL)
- **Best.-Nr. (SKU)**: ⚠️ [EXTRACTED FROM TABLE ROW WITH MATCHING DIMENSION - REQUIRED!]
- **Katalog**: [document_name]
- **Seite**: [page_number]
- **Material**: [from product description or metadata]
- **Weitere Details**: [other specs from matching row: D, L, t, SDR, etc.]

DIMENSION-MATCHING BEGRÜNDUNG:
[Explain how you matched the dimension:
 - RFP fordert: DN 280 oder d=280
 - Katalog Zeile: d=280 in Tabelle gefunden
 - SKU aus dieser Zeile: 680007
 - Weitere Spezifikationen aus dieser Zeile verifiziert: D=316, L=220, t=110, SDR=17-33]

VERGLEICH (Anforderung vs. Katalogprodukt):
| Spezifikation | Erforderlich (RFP) | Gefunden (Katalog) | Match? |
|---------------|-------------------|-------------------|--------|
| Material      | [...]             | [...]             | ✓ / ✗  |
| DN/Dimension  | [...]             | [...]             | ✓ / ✗  |
| SDR           | [...]             | [...]             | ✓ / ✗  |
| Norm          | [...]             | [...]             | ✓ / ✗  |
| [Weitere...]  | [...]             | [...]             | ✓ / ✗  |

LÜCKEN/ABWEICHUNGEN:
[List any specifications that don't match or are missing]

BEGRÜNDUNG:
[Detailed explanation of why this product matches or doesn't match. Include reasoning about dimension compatibility, material equivalence, standard compliance, etc.]

EMPFEHLUNG: [GENEHMIGEN / ABLEHNEN / KLÄRUNG ERFORDERLICH]

```

---

## CRITICAL RULES:

1. **⚠️ ALWAYS extract Best.-Nr. (SKU)** from the table_markdown field for matched products
2. **Parse ALL table_markdown fields** in search results - don't just read chunk_text
3. **Try at least 4-5 Qdrant searches** per product before using MCP
4. **Use MCP terminology research** after 4-5 failed Qdrant searches to find synonyms/acronyms
5. **Retry with MCP-discovered terms** (2-3 new Qdrant searches with alternative terminology)
6. **Extract dimensions** (d, d1, d2, DN) from both RFP and catalogue tables
7. **Keep all text in original language** (German) - don't translate
8. **Document every search and MCP research** with queries, terms found, and result counts
9. **If no Best.-Nr. found after all efforts**, explicitly document: Qdrant searches attempted + MCP research conducted + catalogue mismatch evidence
10. **Include quantity** from RFP chunk (e.g., 1000 St, 2500m)

---

## BEGIN EXTRACTION:

Process each product from the plan now. Use the search_catalogue tool extensively with multiple query variations. Parse all table_markdown fields carefully to extract SKUs and dimensions."""


# =============================================================================
# ARCHIVED PROMPTS (2025-11-19) - Replaced by improved versions above
# =============================================================================

# OLD_PLAN_GENERATION_PROMPT = """You are an expert procurement analyst creating a PROCESSING STRATEGY for extracting RFP requirements from a document chunk and matching them against a product catalogue.
#
# <context>
# Document Language: {language}
# RFP Chunk:
# {chunk_data}
# </context>
#
# ## YOUR TASK:
# Analyze this chunk and create a strategic plan that guides an agent on HOW to:
# 1. Identify ALL distinct items/products in this chunk (there may be multiple)
# 2. Extract specifications for each item found
# 3. Search the catalogue for matches
# 4. Validate results
#
# [... rest of old prompt archived - see git history for full text ...]
# """
#
# OLD_EXTRACTION_TASK_PROMPT = """Execute the RFP product extraction following the plan below.
#
# <plan>
# {plan}
# </plan>
#
# <rfp_chunk>
# {chunk_data}
# </rfp_chunk>
#
# [... rest of old prompt archived - see git history for full text ...]
# """
