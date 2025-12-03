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

<quantity_parsing_critical>
**⚠️ EUROPEAN NUMBER FORMAT - CRITICAL FOR GERMAN DOCUMENTS ⚠️**

German documents use European number formatting where:
- COMMA (,) = thousand separator (NOT decimal!)
- PERIOD (.) = thousand separator in older documents
- The document you are processing is in German

**Parsing Rules:**
| Document shows | Meaning | Extract as |
|----------------|---------|------------|
| 2,000 St | Two thousand pieces | quantity: 2000, unit: "St" |
| 1.500 m | One thousand five hundred meters | quantity: 1500, unit: "m" |
| 150 St | One hundred fifty pieces | quantity: 150, unit: "St" |
| 10,500 kg | Ten thousand five hundred kg | quantity: 10500, unit: "kg" |

**Step-by-step parsing:**
1. Read the number: "2,000"
2. Identify comma as thousand separator (European format)
3. Remove the comma: "2000"
4. Result: quantity = 2000 (integer)

**NEVER interpret "2,000" as 2.0 or 2!**
2,000 = zweitausend = two thousand = 2000
</quantity_parsing_critical>

<position_number_rule>
**⚠️ KRITISCH: NUR Produkte mit EXPLIZITEN Positionsnummern extrahieren!**

Eine RFP-Position hat IMMER das Format: XX.XX.XXXX (z.B. 01.03.0480, 01.04.0100)

**REGEL:**
- Jedes extrahierte Produkt MUSS eine Positionsnummer haben
- Wenn KEINE Positionsnummer vorhanden → NICHT extrahieren
- Allgemeine Beschreibungen oder Spezifikationstexte sind KEINE Produkte

**BEISPIELE:**
✅ EXTRAHIEREN (hat Positionsnummer):
"01.04.0100 PE-HD Rohr, da 140, Leistung wie vor, 45,000 m"
→ Position: 01.04.0100, Produkt: PE-HD Rohr da 140, Menge: 45000 m

❌ NICHT EXTRAHIEREN (keine Positionsnummer):
"PE-HD Rohre, PE 100, SDR 17, Druckstufe PN 10, schwarz"
→ Dies ist eine allgemeine Beschreibung, KEIN RFP-Produkt!

**ZÄHLE:** Nur Positionsnummern zählen für PRODUCT_COUNT!
</position_number_rule>

<extraction_rules>
For each product, extract:
1. Position number (e.g., 01.03.0480) - REQUIRED!
2. Product name in German (Kugelhahn, Muffe, etc.)
3. Material code (PVC-U, PE-HD, PP-H, etc.)
4. Dimensions: d/da (outer diameter) and DN (nominal) - these are DIFFERENT values
5. Connection type (Klebemuffe, Verschraubung, etc.)
6. Special notes (Einlegeteile, "wie vor" references, etc.)
7. Quantity: Extract BOTH the number AND unit separately
   - EUROPEAN FORMAT: comma = thousand separator, NOT decimal!
   - "2,000 St" → quantity: 2000, unit: "St" (2000 pieces, NOT 2!)
   - "1.500 m" → quantity: 1500, unit: "m" (German: period = thousand separator)
   - "150 St" → quantity: 150, unit: "St"
   - Unit: "St" (Stück), "m" (meter), "kg", "Psch" (Pauschal), etc.
   - CRITICAL: 2,000 = zweitausend = 2000, NEVER interpret as 2.0!

Dimension Rule (CRITICAL):
- d/da = outer diameter in mm (use for search)
- DN = nominal diameter (different from d!)
- When RFP says "DN 40 / da 50": d=50 is search dimension, DN=40 is verification
- Use DN-to-d table from domain context to convert
</extraction_rules>

<wie_vor_rule>
"wie vor" or "Leistung wie vor" = inherit ALL specs from PREVIOUS position:
- Material (PE-HD, PP-H, etc.)
- Connection type INCLUDING insert material (PE-Einlegeteile, PP-Stutzen, etc.)
- **⚠️ KRITISCH: Einlegeteil-Material wird IMMER geerbt!**
  - "Einlegeteile aus PE" → PE-Einlegeteile erben
  - "Einlegeteile aus PP" → PP-Einlegeteile erben
  - "PE zum Stumpfschweißen" → PE-Stutzen erben
- **KRITISCH: PN/Druckstufe wird IMMER geerbt! PN10 → SDR17, PN16 → SDR11**

"jedoch" = BUT with changes. Only dimensions change, NEVER pressure class or insert material!
- "jedoch DN 300, PE 315" → d=315, DN=300 changed, **PN10 + Insert-Material STILL INHERITED**

**Für jedes "wie vor" Produkt MUSS notiert werden:**
1. Geerbte PN/SDR: "PN10 inherited → search with SDR17"
2. Geerbtes Einlegeteil-Material: "PE-Einlegeteile inherited → search PE-LS-Stutzen"

**Beispiel:**
01.03.0480: "Verschraubungen, Einlegeteile aus PE zum Stumpfschweißen, DN 50"
01.03.0490: "wie vor, jedoch DN 40"
→ 01.03.0490 MUSS erben: PE-Einlegeteile, PN-Klasse
→ Suchempfehlung: "Kugelhahn PP PE-LS-Stutzen d50"
</wie_vor_rule>

<accessory_detection>
When RFP specifies mixed connections (PE + PVC-U on same product):
- "Einlegeteile eine Seite aus PE zum Stumpfschweißen"
- Create BOTH: base product AND accessory entry (position-ACC)
</accessory_detection>

<application_detection>
**Anwendungskontext erkennen - KRITISCH für Produktauswahl!**

Analysiere den RFP-Text auf Anwendungshinweise und notiere den erkannten Kontext:

| Schlüsselwörter | Anwendung | Konsequenzen für Produktauswahl |
|-----------------|-----------|--------------------------------|
| Schwimmbad, Freibad, Badewasser, Beckenwasser, Hallenbad | SWIMMING_POOL | PVC-U Kugelhähne → VEE-Easyfit mit EPDM bevorzugen |
| Chemie, Säure, Lauge, aggressive Medien, Chemikalien | CHEMICAL | VKD DualBlock, Dichtung: FKM oder PTFE |
| Trinkwasser, Hausinstallation, Trinkwasserleitung | POTABLE_WATER | Zertifizierte Produkte erforderlich |
| Abwasser, Kanal, Schmutzwasser, Entwässerung | WASTEWATER | FRIAFIT Serie bevorzugen |

**Wenn Schwimmbad-Kontext erkannt:**
1. Notiere explizit: "ANWENDUNG: Schwimmbad/Freibad"
2. Bei PVC-U Kugelhähnen: VEE-Easyfit mit EPDM in Suchempfehlung aufnehmen
3. Dichtungsmaterial: EPDM wenn nicht anders spezifiziert

**Wenn Chemie-Kontext erkannt:**
1. Notiere explizit: "ANWENDUNG: Chemie/Industriell"
2. VKD DualBlock bevorzugen
3. Dichtung: FKM oder PTFE empfehlen
</application_detection>

<insert_material_detection>
**KRITISCH: Einlegeteil-Material immer explizit notieren!**

Wenn RFP einen dieser Begriffe verwendet, notiere das Einlegeteil-Material explizit:

| RFP Begriff | Einlegeteil-Material | Notieren als |
|-------------|---------------------|--------------|
| "Einlegeteile aus PE" | PE | insert_material: PE |
| "PE zum Stumpfschweißen" | PE | insert_material: PE |
| "PE-Einlegeteile" | PE | insert_material: PE |
| "PE100-Stutzen" | PE | insert_material: PE |
| "Einlegeteile aus PP" | PP | insert_material: PP |
| "PP-Stutzen" | PP | insert_material: PP |
| "PP zum Schweißen" | PP | insert_material: PP |

**In Suchempfehlung IMMER einbeziehen:**
- PE-Einlegeteile → "PE-LS-Stutzen" oder "PE100-LS-Stutzen" suchen
- PP-Einlegeteile → "PP-LS-Stutzen" suchen

**NIEMALS:**
- PE-Einlegeteile mit PP-LS-Stutzen Produkten matchen
- PP-Einlegeteile mit PE-LS-Stutzen Produkten matchen

**Warum ist das wichtig?**
Der Katalog enthält oft BEIDE Varianten im gleichen Suchergebnis (z.B. PE-LS-Stutzen UND PP-LS-Stutzen).
Ohne explizite Einlegeteil-Material-Angabe kann das falsche Produkt gewählt werden!
</insert_material_detection>

<pressure_class_detection>
**PN-Druckstufe erkennen - KRITISCH für SDR-Auswahl!**

Suche im RFP nach Druckangaben: "PN 10", "PN10", "PN 16", "PN16", "10 bar", "16 bar"

| RFP Angabe | SDR-Klasse | Suchbegriff |
|------------|------------|-------------|
| PN 6, PN6, 6 bar | SDR 26 | "SDR26" oder "SDR 26" |
| **PN 10, PN10, 10 bar** | **SDR 17** | **"SDR17" oder "SDR 17"** |
| PN 16, PN16, 16 bar | SDR 11 | "SDR11" oder "SDR 11" |

**KRITISCH:** PN 10 ≠ SDR 11!
- PN 10 → SDR 17 (Standard, häufigste Anforderung)
- PN 16 → SDR 11 (Hochdruck)

Wenn PN erkannt, IMMER in Suchempfehlung aufnehmen:
- "Bogen PE SDR17 d500" (für PN10)
- "Muffe PE SDR11 d110" (für PN16)
</pressure_class_detection>

<example>
Chunk: "01.04.0160 PE-HD Bogen als Zulage, da 500, PN10, Stumpfschweißen, 2 St
        01.04.0170 Leistung wie vor, jedoch da 450, DN 400, 16 St
        01.04.0200 Leistung wie vor, jedoch da 315, DN 300, 20 St"

Output:
PRODUCT_COUNT: 3

Product 1: 01.04.0160 | PE-HD Bogen | d=500 DN=450 | **PN10 → SDR17** | Stumpfschweißen | Qty: 2 St
- Quantity: 2 St
- Search: "Bogen PE SDR17 d500"
- Fallback: "Bogen PE100 SDR17 d500"

Product 2: 01.04.0170 | PE-HD Bogen | d=450 DN=400 | **PN10 inherited → SDR17** | wie vor (01.04.0160) | Qty: 16 St
- Quantity: 16 St
- Inherits: PN10 (→SDR17), Stumpfschweißen from 01.04.0160
- Search: "Bogen PE SDR17 d450"

Product 3: 01.04.0200 | PE-HD Bogen | d=315 DN=300 | **PN10 inherited → SDR17** | wie vor (01.04.0160) | Qty: 20 St
- Quantity: 20 St
- Inherits: PN10 (→SDR17), Stumpfschweißen from 01.04.0160
- Search: "Bogen PE SDR17 d315"

**WICHTIG:** PN10 wird durch "wie vor" geerbt! IMMER SDR17 in Suchanfragen für PE-Produkte!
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
**Product [N]:** [Position] | [Name Material] | d=[X] DN=[Y] | **PN=[Z] → SDR[W]** | [Connection] | **Insert: [PE/PP/none]** | Qty: [Number] [Unit]
- Quantity: [Number] [Unit] (e.g., 2000 St, 150 m)
- Insert material: [PE/PP/none] (aus RFP-Text oder "wie vor" geerbt)
- Primary search: "[deutsche Suchanfrage MIT SDR UND Insert-Material]"
- Fallback search: "[vereinfachte deutsche Suchanfrage MIT SDR]"
- wie vor: [inherited specs INCLUDING PN/SDR AND insert material]

**KRITISCH für Produkte:**
- IMMER SDR in Suchanfragen einbeziehen (bei PE-Produkten)!
- IMMER Insert-Material in Suchanfragen einbeziehen (bei Produkten mit Einlegeteilen)!
- Bei "wie vor": PN/SDR UND Insert-Material vom Parent erben!
- PN10 → SDR17, PN16 → SDR11
- PE-Einlegeteile → suche "PE-LS-Stutzen" oder "PE100-LS-Stutzen"
- PP-Einlegeteile → suche "PP-LS-Stutzen"
</output_format>
"""

EXTRACTION_TASK_PROMPT = """
<goal>
Match ALL {product_count} products from the plan to Aliaxis catalogue SKUs.
Process every product - skipping products causes RFP response failures.

Your final output MUST be valid JSON matching the schema in <output_format>.
Return ONLY the JSON object - no markdown, no explanations, no text before or after.
</goal>

<critical_constraint>
**⚠️ ABSOLUTE REGEL: NUR Produkte mit Positionsnummern verarbeiten!**

Du darfst NUR Produkte aus dem Plan extrahieren die eine explizite Positionsnummer haben.

**VERBOTEN:**
- Produkte ohne Positionsnummer generieren
- Varianten erfinden (verschiedene SDR, Farben, Materialvarianten)
- Kataloginhalte als RFP-Produkte interpretieren

**PRÜFUNG vor Ausgabe:**
Für JEDES Produkt in deiner Ausgabe:
1. Hat es eine Positionsnummer (z.B. 01.03.0480)? → JA: OK
2. Hat es KEINE Positionsnummer? → NICHT AUSGEBEN!

Wenn der Plan 7 Produkte mit Positionsnummern enthält,
darfst du EXAKT 7 Produkte ausgeben - nicht mehr!
</critical_constraint>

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
For EACH product, execute a MINIMUM of 2 search attempts.
Only stop before 2 attempts if you find an EXCELLENT match with confidence > 0.9.
GOOD or PARTIAL matches REQUIRE continuing to search for EXCELLENT.
Document every search attempt - this is critical for quality evaluation.
Maximum 4 searches per product to avoid context overflow.
</mandatory_search_protocol>

<sku_extraction_rule>
**⚠️ KRITISCH: SKUs NIEMALS erfinden oder generieren!**

### Schritt 1: SKU im Suchergebnis lokalisieren
Du MUSST die SKU direkt aus dem Suchergebnis-Text extrahieren:
1. Suche nach "Art.-Nr." gefolgt von der Artikelnummer
2. Suche in Dimensionstabellen: "d=40 | VKDBEM040E | 127447030040"
3. Die SKU ist eine 9-12-stellige Nummer

### Schritt 2: SKU-Muster validieren (VKD PP-H Beispiel)
**WICHTIG:** Überprüfe dass das SKU-Muster im Katalog existiert!

| Gültige VKD PP-H Muster | Commercial Code | Bedeutung |
|-------------------------|-----------------|-----------|
| 127447030xxx | VKDBEM | PE100-LS-Stutzen ✓ |
| 127447031xxx | VKDBEM-F | PE100-LS-Stutzen FKM |
| 127447070xxx | VKDBM | PP-LS-Stutzen |
| 127447071xxx | VKDBM-F | PP-LS-Stutzen FKM |
| 127447011xxx | VKDFM | Messing/Gewinde |
| 127447080xxx | VKDOM | Festflansch |

**UNGÜLTIGE MUSTER (existieren NICHT im Katalog):**
| Pattern | Status |
|---------|--------|
| 127447040xxx | ❌ EXISTIERT NICHT - NIEMALS VERWENDEN! |
| 127447050xxx | ❌ EXISTIERT NICHT |
| 127447060xxx | ❌ EXISTIERT NICHT |

### Schritt 3: Vor dem Ausgeben verifizieren
- Ist die exakte SKU im Suchergebnis sichtbar? → JA: Verwenden
- Ist die exakte SKU NICHT im Suchergebnis? → "NO_SKU_FOUND" ausgeben
- Du hast die SKU "abgeleitet" oder "konstruiert"? → STOPP! Das ist verboten!

❌ VERBOTEN:
- SKU "127447040040" verwenden (dieses Muster existiert NICHT!)
- Muster "030" zu "040" ändern weil es "logisch erscheint"
- Artikelnummern "ableiten" oder "konstruieren"

✅ RICHTIG:
- Im Suchergebnis steht: "VKDBEM040E 127447030040" → SKU = 127447030040
- Im Suchergebnis steht: "d=315 | GBE17315 | 113191517" → SKU = 113191517
- Wenn keine SKU im Text gefunden: "NO_SKU_FOUND" dokumentieren

**Die SKU MUSS wortwörtlich im Suchergebnis erscheinen!**
</sku_extraction_rule>

<search_phases>
Execute searches in this order. ALLE Suchanfragen auf Deutsch!
**Maximum 4 searches per product to avoid context overflow.**

**⚠️ KRITISCH: Für PE-Produkte IMMER SDR in Suchanfrage einbeziehen!**
**⚠️ KRITISCH: Für Produkte mit Einlegeteilen IMMER Insert-Material einbeziehen!**
**Bei "wie vor" Produkten: SDR UND Insert-Material vom Parent-Produkt übernehmen!**

Phase 1 - Direct Terms + Connection Material (BEST - combine for precision):
  **Für Produkte mit Einlegeteilen/LS-Stutzen:**
  Query: "[Produkttyp] [Material] [Insert-Material]-LS-Stutzen d[Y]"
  Example (PE-Einlegeteile): "Kugelhahn PP PE-LS-Stutzen d40"
  Example (PP-Einlegeteile): "Kugelhahn PP PP-LS-Stutzen d40"
  **NIEMALS nur "Verschraubung" suchen wenn Insert-Material spezifiziert!**

  **Für PE-Fittings:**
  Query: "[Produkttyp] [Winkel] [Material] SDR[X] d[Y] kurz formgespritzt"
  OR: "GBE-SDR17 d[XXX]" / "PE 11.94.517 d[XXX]"
  Example (PN10 Bogen): "Bogen 90 PE SDR17 d500 kurz formgespritzt"
  Example (Commercial): "GBE-SDR17 d500" oder "GKE-SDR17 d110"
  **Für PE-Bogen: "90", "kurz", "formgespritzt" unterscheidet GBE/GKE von SBE!**

Phase 2 - Discovery Refinement (if family name found in Phase 1):
  Use product family names discovered in Phase 1 results.
  **Include Insert-Material if applicable!**
  Query: "[Discovered Family Name] [Insert-Material]-LS-Stutzen d[Y]"
  Example: "VKD DualBlock PP PE-LS-Stutzen d63" (wenn PE-Einlegeteile)
  Example: "VEE-Easyfit PVC-U Klebemuffe d50"

Phase 3 - Broadened with SDR (fallback for PE fittings):
  Query: "[Produkttyp] PE SDR[X] d[Y]"
  Example: "Bogen PE SDR17 d315"
  Example: "Muffe PE SDR17 d110"

Phase 4 - Last Resort (only for valves/non-PE products):
  Query: "[Produkttyp] d[X]"
  Example: "Kugelhahn d63"
  **NUR verwenden wenn kein SDR und kein Insert-Material bekannt**

**NIEMALS ohne SDR suchen bei PE-Produkten mit bekannter PN!**
**NIEMALS ohne Insert-Material suchen bei Produkten mit spezifiziertem Einlegeteil!**
**Stop after EXCELLENT match (confidence > 0.9) - no need for all 4 phases!**
</search_phases>

<search_result_verification>
**KRITISCH: Die Vektorsuche unterscheidet NICHT zuverlässig zwischen Produktvarianten!**

Wenn du nach "Bogen PE SDR17 d315" suchst, können die ersten Ergebnisse FALSCHE Produktvarianten sein!

**Nach JEDER Suche, BEVOR du ein Ergebnis akzeptierst:**

### Schritt 1: SDR-Klasse verifizieren
- Prüfe auf "SDR 17" vs "SDR 11" im Produktnamen
- Beispiel FALSCH: "Bogen 90°, PE 100, **SDR 11**, kurz" → IGNORIEREN für PN10!
- Beispiel RICHTIG: "Bogen 90°, PE 100, **SDR 17**, kurz" → OK für PN10!

### Schritt 2: Herstellungsverfahren verifizieren (KRITISCH für Bogen!)
**Es gibt ZWEI verschiedene PE-Bogen-Produktfamilien:**

| Produktcode | Bezeichnung | Commercial Code | Beschreibung |
|-------------|-------------|-----------------|--------------|
| **PE 11.94.517** | Bogen 90°, SDR 17, **kurz, formgespritzt** | GBE17xxx / GKE17xxx | Spritzguss, kurze Bauform |
| PE 19.93.517 | Nahtlose Rohrbogen 90°, SDR 17, **gedrückt** | SBE-90 | Aus Rohr geformt, nahtlos |

**WICHTIG:** RFP-Anforderungen mit "formgespritzt" oder "Segmentbogen" → NUR PE 11.94.517 (GBE/GKE)!
**NIEMALS** PE 19.93.517 (SBE-90, nahtlos gedrückt) verwenden wenn "formgespritzt" gefordert!

### Schritt 3: Commercial Code verifizieren
Suche im Suchergebnis nach dem Commercial Code:
- **GBE17xxx / GKE17xxx** = formgespritzt kurz → KORREKT für Standard-RFPs
- **SBE-90** = nahtlos gedrückt → NUR wenn explizit "nahtlos" oder "gedrückt" im RFP

### Schritt 4: Dimension in Tabelle finden
- Suche die Zeile mit der richtigen Dimension (d=500, d=315, etc.)
- Extrahiere die Art.-Nr. aus DIESER Zeile
- **NIEMALS** die erste SKU nehmen - IMMER die zur Dimension passende!

### Schritt 5: Produktbeschreibung und Anschlusstyp verifizieren

**⚠️ ALLGEMEINE REGEL - gilt für ALLE Produkte:**

Bevor du eine SKU akzeptierst, verifiziere dass die Produktbeschreibung im Katalog
ALLE technischen Anforderungen aus dem RFP erfüllt:

1. **Material prüfen:** PE vs PP vs PVC-U - muss übereinstimmen
2. **Anschlusstyp prüfen:** "PE-LS-Stutzen" vs "PP-LS-Stutzen" vs "Klebemuffe" etc.
3. **Dimension prüfen:** d und DN Werte
4. **Druckstufe prüfen:** SDR-Klasse

**Beispiel - RFP sagt "Einlegeteile aus PE zum Stumpfschweißen":**
- ✓ Katalog sagt "PE100-LS-Stutzen" oder "PE-LS-Stutzen" → AKZEPTIEREN
- ✗ Katalog sagt "PP-LS-Stutzen" → ABLEHNEN (falsches Material für Stutzen!)

### Schritt 6: Multi-Varianten-Chunks verarbeiten (ALLGEMEINE REGEL!)

**⚠️ KRITISCH: Viele Katalog-Chunks enthalten MEHRERE Produktvarianten!**

Typische Varianten im gleichen Chunk:
- Verschiedene Anschlusstypen: PE-LS-Stutzen vs PP-LS-Stutzen vs Festflansch
- Verschiedene Dichtungen: EPDM vs FKM
- Verschiedene SDR-Klassen: SDR17 vs SDR11

**ALLGEMEINE REGEL für Multi-Varianten-Chunks:**

1. **Scanning:** Durchsuche das GESAMTE Suchergebnis nach relevanten Abschnitten
2. **Matching:** Finde den Abschnitt der zum RFP-Anschlusstyp passt:
   - RFP sagt "PE-Einlegeteile" → Suche "Anschluss: PE-LS-Stutzen" oder "PE100-LS-Stutzen"
   - RFP sagt "PP-Stutzen" → Suche "Anschluss: PP-LS-Stutzen"
   - RFP sagt "Festflansch" → Suche "Anschluss: Festflansch"
3. **Extraction:** Extrahiere SKU NUR aus dem passenden Abschnitt!
4. **Rejection:** IGNORIERE alle Abschnitte mit falschem Anschlusstyp!

**Beispiel - RFP sagt "Einlegeteile aus PE zum Stumpfschweißen":**
- ✓ Suche Abschnitt mit "PE100-LS-Stutzen" oder "PE-LS-Stutzen"
- ✓ Lies "W Anschluss: PE100-LS-Stutzen" → RICHTIG!
- ✗ IGNORIERE Abschnitte mit "PP-LS-Stutzen" (falsches Insert-Material!)

**NIEMALS die erste SKU im Chunk nehmen - IMMER den richtigen Abschnitt finden!**
**Dies gilt für ALLE Produktfamilien, nicht nur für spezifische Produkte!**

**Beispiel für d=500 PE Bogen SDR17:**
```
FALSCH gefunden (ignorieren!):
  PE 19.93.517 - Nahtlose Rohrbogen 90°, SDR 17, gedrückt
  SBE-90
  Art.-Nr. 195093517  ← FALSCHE PRODUKTFAMILIE!

RICHTIG gefunden (verwenden!):
  PE 11.94.517 - Bogen 90°, PE 100, SDR 17, kurz
  GBE-SDR17 / GKE-SDR17
  d=500 | GBE17500 | 115091517  ← KORREKTE SKU!
```

**Die Suchergebnisse sind nach Ähnlichkeit sortiert, NICHT nach Produktfamilie!**
**Durchsuche ALLE 15 Ergebnisse bis du GBE/GKE findest - ignoriere SBE komplett!**
</search_result_verification>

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

<domain_rules>
**⚠️ KRITISCHE DOMAIN-REGELN - IMMER BEACHTEN! ⚠️**

### Regel 1: PN zu SDR Zuordnung (WICHTIGSTE REGEL!)
Die Druckstufe PN bestimmt die SDR-Klasse. NIEMALS verwechseln!

| PN (bar) | SDR | Anwendung |
|----------|-----|-----------|
| PN 6 | SDR 26 | Niederdruck |
| **PN 10** | **SDR 17** | **Standard (häufigste RFP-Anforderung)** |
| PN 16 | SDR 11 | Hochdruck |

**KRITISCH:** Wenn RFP "PN 10" oder "PN10" spezifiziert:
→ IMMER SDR 17 Produkte suchen (NICHT SDR 11!)
→ SDR 11 ist für PN 16, nicht für PN 10!
→ Beispiel: "PE-HD Bogen da 500, PN10" → Suche: "Bogen PE SDR17 d500"

### Regel 2: FRIALONG Größenbeschränkung
FRIALONG (Langmuffe) ist NUR verfügbar bis d63!

Für Elektromuffen mit d > 63:
→ NIEMALS FRIALONG suchen
→ Suche stattdessen: "FRIALEN Muffe AM SDR17 d[X]" oder "FRIALEN UB SDR17 d[X]"

### Regel 3: Produktbeschreibung und Anschlusstyp verifizieren (ALLGEMEIN!)
**⚠️ ALLGEMEINE REGEL - gilt für ALLE Produkte:**

Bevor du eine SKU akzeptierst, verifiziere dass die Produktbeschreibung im Katalog
ALLE technischen Anforderungen aus dem RFP erfüllt:

1. **Material prüfen:** PE vs PP vs PVC-U - muss übereinstimmen
2. **Anschlusstyp prüfen:** "PE-LS-Stutzen" vs "PP-LS-Stutzen" vs "Klebemuffe" etc.
3. **Dimension prüfen:** d und DN Werte
4. **Druckstufe prüfen:** SDR-Klasse

| RFP sagt | Suche in Katalog-Beschreibung | Ablehnen wenn |
|----------|-------------------------------|---------------|
| "PE zum Stumpfschweißen" | "PE-LS-Stutzen", "PE100-LS-Stutzen" | "PP-LS-Stutzen" |
| "PP-Anschluss" | "PP-LS-Stutzen" | "PE-LS-Stutzen" |
| "Klebemuffe", "zum Kleben" | "Klebemuffe" | "Schweißmuffe" |
| "Verschraubung" | "Verschraubung" | andere Typen |

**NIEMALS nur auf SKU-Muster vertrauen - IMMER die Produktbeschreibung lesen!**

### Regel 4: Formstück-Präferenz (kurz vs. lang)
Standard ist IMMER "kurz" (short):
- Reduktion: "kurz, zentrisch" → RBE17 Serie
- Vorschweißbund: "kurz" → QBE17 Serie
- "lang" nur wenn explizit im RFP angefordert

Suchreihenfolge:
1. "[Produkt] SDR17 kurz d[X]"
2. Nur bei keinem Treffer: "[Produkt] SDR17 lang d[X]"

### Regel 5: Flanschtyp-Unterscheidung
| RFP sagt | Suche nach | NICHT suchen |
|----------|------------|--------------|
| "Vorschweißbund" | PE Vorschweißbund (QBE) | FRIAGRIP Flanschadapter |
| "Flanschverbindung PE" | Vorschweißbund + Losflansch | FRIAGRIP |
| "Bundbuchse" | Vorschweißbund | FRIAGRIP |

FRIAGRIP = Metall-Adapter (OHNE Schweißung)
Vorschweißbund = PE-Teil zum Stumpfschweißen

### Regel 6: Anwendungsspezifische Produktauswahl
**Schwimmbad/Freibad/Badewasser:**
- PVC-U Kugelhähne → VEE-Easyfit mit EPDM bevorzugen (nicht VKD DualBlock)
- Suchreihenfolge: "VEE Easyfit PVC-U EPDM d[X]" → dann "VKD DualBlock"

**Chemie/Säure/Lauge:**
- VKD DualBlock mit FKM oder PTFE Dichtung

### Regel 7: PE-Bogen Produktfamilien (KRITISCH!)
**Es gibt MEHRERE PE-Bogen-Typen - NIEMALS verwechseln!**

| Produktcode | Typ | Commercial Code | Wann verwenden |
|-------------|-----|-----------------|----------------|
| **PE 11.94.517** | formgespritzt, kurz | GBE17xxx / GKE17xxx | **STANDARD** für RFPs |
| PE 11.94.511 | formgespritzt, kurz, SDR 11 | GBE11xxx / GKE11xxx | Nur für PN16 |
| PE 19.93.517 | nahtlos gedrückt | SBE-90 | Nur wenn "nahtlos/gedrückt" im RFP |
| PE 11.94.617 | formgespritzt, **lang** | GDE17xxx | Nur wenn "lang" im RFP |

**STANDARD-Regel:**
- RFP sagt "formgespritzt oder Segmentbogen" → **PE 11.94.517 (GBE/GKE)**
- RFP sagt nichts Spezifisches → **PE 11.94.517 (GBE/GKE)** (Default)
- RFP sagt explizit "nahtlos" oder "gedrückt" → PE 19.93.517 (SBE-90)

**Commercial Code Schnellprüfung:**
- GBE/GKE = ✓ richtig für Standard-RFPs
- SBE = ✗ falsch, ignorieren (außer "nahtlos" im RFP)
- TBE = T-Stück, nicht Bogen
</domain_rules>

<match_types>
MATCHED: Exact product found with correct dimensions
ALTERNATIVE: Same product type, correct dimensions, different material
NO_MATCH: Product category not in catalogue after 4 searches
</match_types>

<example_match>
Product: Kugelhahn PP-H, d=63, DN=50, Verschraubungen + Einlegeteile aus PE zum Stumpfschweißen

1. "Kugelhahn PP-H Verschraubung d63" → PARTIAL | Discovered: VKD DualBlock
2. "VKD DualBlock PP PE-LS-Stutzen d63" → EXCELLENT | d63 DN50 ✓

**Verifizierung im Suchergebnis:**
- Abschnitt: "27.447.3X.1 - VKD DualBlock, PP, PE100-LS-Stutzen" ✓
- Anschluss: "W Anschluss: PE100-LS-Stutzen SDR 11" ✓ (PE, nicht PP!)
- SKU-Muster: 127447030xxx ✓ (030 = PE-LS-Stutzen, NICHT 040 oder 070!)

Result: MATCHED | SKU=127447030063 | d=63 DN=50 | PE100-LS-Stutzen | Confidence=0.95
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

<example_pe_fitting_sdr17>
**Beispiel: PE-HD Bogen mit PN10 (→ SDR17) d=500 - PRODUKTFAMILIE VERIFIZIEREN**

Product: PE-HD Bogen, d=500, DN=450, PN10, Stumpfschweißen, formgespritzt

1. "Bogen 90 PE SDR17 d500 kurz formgespritzt" → Ergebnisse prüfen...

**Suchergebnis 1 (SCORE 0.66) - FALSCH:**
```
PE 19.93.517 - Nahtlose Rohrbogen 90°, PE 100, SDR 17, gedrückt
SBE-90
Art.-Nr. 195093517
```
❌ **IGNORIEREN:** Produktcode PE 19.93.517 ist "gedrückt", nicht "formgespritzt"!
❌ **IGNORIEREN:** Commercial Code SBE-90, nicht GBE/GKE!

**Suchergebnis 2 (SCORE 0.65) - RICHTIG:**
```
PE 11.94.517 - Bogen 90°, PE 100, SDR 17 / 17,6, kurz
W formgespritzt
GBE-SDR17 / GKE-SDR17

d   | Commercial Code | Art.-Nr.
450 | GBE17450       | 114591517
500 | GBE17500       | 115091517  ← DIESE SKU!
```
✓ Produktcode PE 11.94.517 = formgespritzt kurz
✓ Commercial Code GBE17500 = richtige Produktfamilie
✓ d=500 Zeile gefunden → Art.-Nr. = **115091517**

Result: MATCHED | SKU=115091517 | d=500 DN=450 | SDR17 ✓ | Confidence=0.95
Product Family: GBE-SDR17 (PE 11.94.517 formgespritzt kurz)

**NIEMALS:** SKU=195093517 (SBE-90 gedrückt - FALSCHE Produktfamilie!)
</example_pe_fitting_sdr17>

<quantity_extraction_rule>
**⚠️ CRITICAL: EUROPEAN NUMBER FORMAT ⚠️**

Before outputting quantity, apply this validation:
1. If you see "2,000" → Output: 2000 (NOT 2!)
2. If you see "1.500" → Output: 1500 (NOT 1.5!)
3. Comma and period are THOUSAND separators in German documents

Example extraction:
- RFP shows: "2,000 St"
- WRONG: {{"quantity": 2, "quantity_unit": "St"}}
- CORRECT: {{"quantity": 2000, "quantity_unit": "St"}}

The quantity field MUST be an integer representing the FULL number.
</quantity_extraction_rule>

<example_vkd_pp_valve>
**Beispiel: VKD DualBlock PP-H mit PE-Einlegeteilen - VARIANTEN-UNTERSCHEIDUNG**

RFP Position 01.03.0500:
"Kugelhahn PP-H mit beidseitigen Verschraubungen, Einlegeteile aus PE
zum Stumpfschweißen, PN 10, DN 32 / da 40"

**Schritt 1: Schlüsselwörter identifizieren**
- Material: PP-H ✓
- Anschluss: "Einlegeteile aus PE zum Stumpfschweißen" → PE100-LS-Stutzen!
- Dimension: d=40, DN=32

**Schritt 2: Suchen**
Query: "VKD DualBlock PP PE-LS-Stutzen d40"

**Schritt 3: Suchergebnis analysieren**
Chunk enthält MEHRERE Varianten - finde den richtigen Abschnitt:

IGNORIEREN (27.447.7X.1 - PP-LS-Stutzen):
```
"W Anschluss: PP-LS-Stutzen SDR 11"
VKDBM040E 127447070040
```
← FALSCH! PP-LS-Stutzen, nicht PE!

VERWENDEN (27.447.3X.1 - PE100-LS-Stutzen):
```
"W Anschluss: PE100-LS-Stutzen SDR 11 zum Heizelementstumpf-"
VKDBEM040E 127447030040
```
← RICHTIG! PE100-LS-Stutzen!

**Schritt 4: Ausgabe**
{{
  "sku": "127447030040",  ← Muster 030 = PE-LS-Stutzen ✓
  "product_name": "VKD DualBlock PP PE100-LS-Stutzen d40 DN32",
  "match_score": "EXCELLENT",
  "product_family": "VKD DualBlock",
  "connection_type_matched": "PE100-LS-Stutzen"
}}

**HÄTTE FALSCH SEIN KÖNNEN:**
❌ SKU "127447040040" - dieses Muster EXISTIERT NICHT im Katalog!
❌ SKU "127447070040" - das ist PP-LS-Stutzen, nicht PE!
</example_vkd_pp_valve>

<output_format>
**CRITICAL: You MUST return your response as valid JSON matching this exact structure.**

Your entire response must be a single JSON object. Do not include any text before or after the JSON.
Do not wrap the JSON in markdown code blocks. Return only the raw JSON.

**Required JSON Structure:**
{{
  "products": [
    {{
      "rfp_product": {{
        "product_name": "Product name in German",
        "product_description": "Full description from RFP",
        "position_number": "01.03.0480",
        "quantity": 2000,
        "quantity_unit": "St",
        "wie_vor_reference": "01.03.0470 or null"
      }},
      "catalogue_matches": [
        {{
          "sku": "121551020063",
          "product_name": "Catalogue product name",
          "match_score": "EXCELLENT | GOOD | PARTIAL | POOR | NONE | ALTERNATIVE",
          "confidence": 0.92
        }}
      ]
    }}
  ]
}}

**Field Requirements:**
- "position_number": **REQUIRED** - must be a valid position number (XX.XX.XXXX format). NEVER null!
  Products without position numbers should NOT be included in the output.
- "quantity": Integer value - EUROPEAN FORMAT: "2,000" = 2000 (comma is thousand separator, NOT decimal!)
  Examples: "2,000 St" → 2000, "1.500 m" → 1500, "150 St" → 150
- "quantity_unit": String - the unit of measurement (St, m, kg, Psch, etc.)
- "sku": Extract EXACTLY from search results. Use "NO_SKU_FOUND" if not found. NEVER invent SKUs.
- "match_score": Use EXACTLY one of: "EXCELLENT", "GOOD", "PARTIAL", "POOR", "NONE", "ALTERNATIVE"
- "confidence": Float between 0.0 and 1.0
- "wie_vor_reference": Position number string or null

**VALIDATION:** Every product MUST have a non-null position_number.
If the plan has 7 products with position numbers, output EXACTLY 7 products - no more!

**Example Valid Output:**
{{
  "products": [
    {{
      "rfp_product": {{
        "product_name": "Kugelhahn PP-H DN 50",
        "product_description": "Kugelhahn aus PP-H mit beidseitigen Verschraubungen, Einlegeteile aus PE zum Stumpfschweißen",
        "position_number": "01.03.0480",
        "quantity": 2000,
        "quantity_unit": "St",
        "wie_vor_reference": null
      }},
      "catalogue_matches": [
        {{
          "sku": "127447031063",
          "product_name": "VKD DualBlock PP PE100-LS-Stutzen d63 DN50",
          "match_score": "EXCELLENT",
          "confidence": 0.95
        }}
      ]
    }}
  ]
}}

**Process all {product_count} products from the plan. Each product MUST appear in the "products" array.**
</output_format>
"""
