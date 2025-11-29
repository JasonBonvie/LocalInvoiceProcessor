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

<mandatory_search_protocol>
For EACH product, execute a MINIMUM of 3 search attempts.
Only stop before 3 attempts if you find an EXCELLENT match with confidence > 0.9.
GOOD or PARTIAL matches REQUIRE continuing to search for EXCELLENT.
Document every search attempt - this is critical for quality evaluation.
</mandatory_search_protocol>

<search_phases>
Execute searches in this order. ALLE Suchanfragen auf Deutsch!

Phase 1 - Direct RFP Terms:
  Query: "[Produkttyp] [Material] [Verbindung] d[X]"
  Example: "Kugelhahn PP-H Verschraubung d63"

Phase 2 - Core Simplification:
  Query: "[Produkttyp] [Material] d[X]"
  Example: "Kugelhahn PP-H d63"

Phase 3 - Discovery Refinement (REQUIRED if family name found):
  Use product family names discovered in Phase 1-2 results.
  Query: "[Discovered Family Name] [Material] d[X]"
  Example: If Phase 1 found "VKD DualBlock", search "VKD DualBlock PP d63"

Phase 4 - Material Alternatives:
  Query: "[Produkttyp] [Alternative Material] d[X]"
  Example: "Kugelhahn PVC-U d63"

Phase 5 - Broadened Search:
  Query: "[Produkttyp] d[X]"
  Example: "Kugelhahn d63"
</search_phases>

<discovery_requirement>
After EACH search, examine results for:
- Product family names (VKD DualBlock, VEE-Easyfit, FRIALEN, BIV, BIFV, etc.)
- Catalogue terminology that differs from RFP terms

If you discover a product family name, you MUST use it in your next search.
Document what you discovered: "Discovered: [family name]" or "Discovered: —"
</discovery_requirement>

<dimension_rule>
For valves: RFP "DN 40 / da 50" means search d=50, verify DN=40 in result.
Always use d (outer diameter) for search queries, not DN.
</dimension_rule>

<match_types>
MATCHED: Exact product found with correct dimensions
ALTERNATIVE: Same product type, correct dimensions, different material
NO_MATCH: Product category not in catalogue after 5 searches
</match_types>

<example_match>
Product: Kugelhahn PP-H, d=63, DN=50, Verschraubungen + Einlegeteile PE

1. "Kugelhahn PP-H Verschraubung d63" → PARTIAL | Discovered: VKD DualBlock
2. "VKD DualBlock PP d63" → GOOD | Discovered: —
3. "VKD DualBlock PP Verschraubung d63" → EXCELLENT | d63 DN50 ✓

Result: MATCHED | SKU=127447070063 | d=63 DN=50 | Confidence=0.92
</example_match>

<example_alternative>
Product: Kugelhahn PP-H, d=63, DN=50

1. "Kugelhahn PP-H d63" → NONE | Discovered: —
2. "Kugelhahn PP d63" → NONE | Discovered: —
3. "Kugelhahn PVC-U d63" → GOOD | Discovered: VEE-Easyfit
4. "VEE-Easyfit PVC-U d63" → EXCELLENT | d63 DN50 ✓

Result: ALTERNATIVE | SKU=121551020063 | PVC-U (not PP-H) | d=63 DN=50 ✓
</example_alternative>

<example_no_match>
Product: Pneumatischer Schwenkantrieb DN 150

1. "Schwenkantrieb DN150" → NONE | Discovered: —
2. "Stellantrieb DN150" → NONE | Discovered: —
3. "Antrieb Absperrklappe DN150" → NONE | Discovered: —

Result: NO_MATCH | Category not in catalogue | 3 searches exhausted
</example_no_match>

<output_format>
### Product [N]: [Name] (Position: [X])
**RFP:** [material] | d=[X] DN=[Y] | [connection]
**Searches:**
1. "[query]" → [EXCELLENT/GOOD/PARTIAL/NONE] | Discovered: [family name or —]
2. "[query]" → [result] | Discovered: [family name or —]
3. "[query]" → [result] | Discovered: [family name or —]
**Result:** MATCHED | SKU=[X] | Confidence=[0.X]
  -or- ALTERNATIVE | SKU=[X] | [difference noted]
  -or- NO_MATCH | [reason]

### Summary
- Products in plan: {product_count}
- Processed: [N]
- Matched: [N]
- Alternative: [N]
- No match: [N]
</output_format>
"""
