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
    context_path = (
        Path(__file__).parent.parent.parent
        / "context"
        / "consolidated-aliaxis-context.md"
    )
    if context_path.exists():
        return context_path.read_text()
    return ""


DOMAIN_CONTEXT = load_domain_context()


PLAN_GENERATION_PROMPT = """
<goal>
Find ALL products in this RFP chunk. Missing products causes failed RFP responses.
Count position numbers - each unique position = one product to extract.
</goal>

<chunk>
{chunk_data}
</chunk>

<domain_reference>
{domain_context}
</domain_reference>

<extraction_rules>
For each product, extract:
1. Position number (e.g., 01.03.0480)
2. Product name in German (Kugelhahn, Muffe, etc.)
3. Material code (PVC-U, PE-HD, PP-H, etc.)
4. Dimensions: d/da (outer diameter) and DN (nominal) - these are DIFFERENT values
5. Connection type (Klebemuffe, Verschraubung, etc.)
6. Special notes (Einlegeteile, "wie vor" references, etc.)
7. Quantity

Dimension Rule (CRITICAL):
- d/da = outer diameter in mm (use for search)
- DN = nominal diameter (different from d!)
- When RFP says "DN 40 / da 50": d=50 is search dimension, DN=40 is verification
- Use DN-to-d table from domain context to convert
</extraction_rules>

<wie_vor_rule>
"wie vor" or "Leistung wie vor" = inherit specs from PREVIOUS position.
"jedoch" = BUT with changes (typically only dimensions change).
List inherited specs explicitly for each product.
</wie_vor_rule>

<accessory_detection>
When RFP specifies mixed connections (PE + PVC-U on same product):
- "Einlegeteile eine Seite aus PE zum Stumpfschweißen"
- Create BOTH: base product AND accessory entry (position-ACC)
</accessory_detection>

<example>
Chunk: "01.03.0480 Kugelhahn aus PP-H, DN 50, mit Verschraubungen, Einlegeteile PE, 8 St
        01.03.0490 Leistung wie vor, jedoch DN 40 / da 50, 4 St"

Output:
PRODUCT_COUNT: 2

Product 1: 01.03.0480 | Kugelhahn PP-H | d=63 DN=50 | Verschraubungen, Einlegeteile PE | 8 St
- Search: "Kugelhahn PP-H Verschraubung Einlegeteile d63"

Product 2: 01.03.0490 | Kugelhahn PP-H | d=50 DN=40 | wie vor (01.03.0480) | 4 St
- Inherits: Verschraubungen, Einlegeteile PE from 01.03.0480
- Search: "Kugelhahn PP-H Verschraubung d50"
</example>

<search_language_rule>
**KRITISCH: Alle Suchanfragen MÜSSEN auf Deutsch sein!**
Der Katalog ist auf Deutsch indexiert. NIEMALS englische Begriffe verwenden.

Beispiele deutscher Fachbegriffe:
- Kugelhahn, Absperrklappe, Stellantrieb, Antrieb
- Verschraubung, Muffe, Klebemuffe, Einlegeteil
- Schweißen, Stumpfschweißen, Flansch, Reduktion
- T-Stück, Bogen, Winkel, Kupplung, Fitting
</search_language_rule>

<output_format>
Write your complete response in {language}.

### PRODUCT_COUNT: [N]

### EXTRACTED_PRODUCTS
For each product:
**Product [N]:** [Position] | [Name Material] | d=[X] DN=[Y] | [Connection/Notes] | [Qty]
- Primary search: "[deutsche Suchanfrage mit Fachbegriffen]"
- Fallback search: "[vereinfachte deutsche Suchanfrage]"
- wie vor: [inherited specs if applicable]

**WICHTIG:** Suchanfragen immer auf Deutsch! Keine englischen Begriffe!
</output_format>
"""

EXTRACTION_TASK_PROMPT = """
<goal>
Match ALL {product_count} products from the plan to Aliaxis catalogue SKUs.
Process every product - skipping products causes RFP response failures.
</goal>

<plan>
{plan}
</plan>

<chunk>
{chunk_data}
</chunk>

<domain_reference>
{domain_context}
</domain_reference>

<search_language_rule>
**KRITISCH: Alle Suchanfragen MÜSSEN auf Deutsch sein!**

NIEMALS englische Begriffe in Suchanfragen verwenden. Der Katalog ist auf Deutsch indexiert.

❌ FALSCH (Englisch):
- "actuator kit butterfly valve DN150"
- "ball valve union connection insert"
- "butterfly valve with actuator"

✅ RICHTIG (Deutsch):
- "Stellantrieb Absperrklappe DN150"
- "Kugelhahn Verschraubung Einlegeteil"
- "Absperrklappe mit Antrieb"

Übersetzungstabelle (IMMER deutsche Begriffe verwenden):
- ball valve → Kugelhahn
- butterfly valve → Absperrklappe
- actuator → Stellantrieb / Antrieb
- union → Verschraubung
- socket → Muffe / Klebemuffe
- insert piece → Einlegeteil
- welding → Schweißen / Stumpfschweißen
- flange → Flansch
- reducer → Reduktion
- tee → T-Stück
- elbow → Bogen / Winkel
- coupling → Kupplung
- fitting → Fitting / Formstück
</search_language_rule>

<search_strategy>
For each product, search iteratively until match found or 5 attempts exhausted:

1. RFP terms directly: "Kugelhahn PP-H Verschraubung Einlegeteile d63"
2. Simplify to core: "Kugelhahn PP-H d63"
3. Connection variants: "PP Kugelhahn LS Stutzen d63"
4. Material alternatives: "Kugelhahn PVC-U Verschraubung d63"
5. Broaden: "Kugelhahn d63"

**ALLE Suchanfragen auf Deutsch!** Keine englischen Begriffe verwenden.

**Discovery-based search**: Examine results for product family names (e.g., VKD DualBlock, VEE-Easyfit).
Use discovered names in follow-up searches to improve accuracy.

For valves: RFP "DN 40 / da 50" means search d=50, verify DN=40 in result.
</search_strategy>

<match_types>
MATCHED: Exact product found with correct dimensions
ALTERNATIVE: Same product type, correct dimensions, different material
NO_MATCH: Product category not in catalogue after 5 searches
</match_types>

<example_match>
Product: Kugelhahn PP-H, d=63, DN=50, Verschraubungen + Einlegeteile PE

Search 1: "Kugelhahn PP-H Verschraubung d63" → Score 0.25, found "VKD DualBlock"
Search 2: "VKD DualBlock PP d63" → Score 0.35, d63 DN50 ✓

Result: MATCHED | SKU=127447070063 | d=63 DN=50 | Confidence=0.85
</example_match>

<example_alternative>
Product: Kugelhahn PP-H, d=63, DN=50

Search 1-3: No PP-H Kugelhahn found
Search 4: "Kugelhahn PVC-U d63" → Found VEE-Easyfit PVC-U, d63 DN50 ✓

Result: ALTERNATIVE | SKU=121551020063 | PVC-U (not PP-H) | d=63 DN=50 ✓
Note: Perfect dimensions, same connection, different material
</example_alternative>

<example_no_match>
Product: Pneumatischer Schwenkantrieb DN 150

Search 1-5: Various actuator terms → No standalone actuator products

Result: NO_MATCH | Category not in catalogue
Queries tried: [list all 5]
</example_no_match>

<output_format>
### Product 1: [Name] (Position: [X])
**RFP:** [material, d, DN, connection]
**Searches:** 1. "[query]" → [result] | 2. "[query]" → [result] | ...
**Match:** MATCHED | SKU=[X] | d=[X] DN=[Y] | Confidence=[0.X]
  -or- ALTERNATIVE | SKU=[X] | [difference] | d=[X] DN=[Y] ✓
  -or- NO_MATCH | [reason] | Queries: [all tried]

### Summary
- Products in plan: {product_count}
- Processed: [N]
- Matched: [N]
- Alternative: [N]
- No match: [N]
</output_format>

<parallel_search>
Search for multiple independent products in parallel when possible.
</parallel_search>
"""
