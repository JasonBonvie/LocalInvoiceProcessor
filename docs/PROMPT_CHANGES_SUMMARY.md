# Prompt Changes Summary - RFP Extraction System

## Overview

This document summarizes all prompt improvements made to `src/aliaxis_rfp_generation/prompt_templates.py` to fix product matching errors, particularly the **PN10 → SDR17** mapping issue where "wie vor" (like before) products were incorrectly matched to SDR11 instead of SDR17.

---

## Files Modified

1. `src/aliaxis_rfp_generation/prompt_templates.py` - Main prompts
2. `context/consolidated-aliaxis-context.md` - Domain context reference

---

## PLAN_GENERATION_PROMPT Changes

### 1. `<wie_vor_rule>` (Lines 64-75)

**Purpose:** Ensure PN/pressure class is inherited through "wie vor" references

**Current Implementation:**
```xml
<wie_vor_rule>
"wie vor" or "Leistung wie vor" = inherit ALL specs from PREVIOUS position:
- Material (PE-HD, PP-H, etc.)
- Connection type (Stumpfschweißen, Klebemuffe, etc.)
- **KRITISCH: PN/Druckstufe wird IMMER geerbt! PN10 → SDR17, PN16 → SDR11**

"jedoch" = BUT with changes. Only dimensions change, NEVER the pressure class!
- "jedoch DN 300, PE 315" → d=315, DN=300 changed, **PN10 STILL INHERITED**

**Für jedes "wie vor" Produkt MUSS die geerbte PN/SDR notiert werden!**
Beispiel: "PN10 inherited from 01.04.0160 → search with SDR17"
</wie_vor_rule>
```

**Key Points:**
- Explicitly states PN/Druckstufe is ALWAYS inherited
- Clarifies "jedoch" only changes dimensions, NEVER pressure class
- Requires documenting inherited PN/SDR for each "wie vor" product

---

### 2. `<application_detection>` (Lines 83-104)

**Purpose:** Auto-detect application context (swimming pool, chemical, etc.)

**Current Implementation:**
```xml
<application_detection>
**Anwendungskontext erkennen - KRITISCH für Produktauswahl!**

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
</application_detection>
```

---

### 3. `<pressure_class_detection>` (Lines 106-124)

**Purpose:** Detect PN pressure class and map to correct SDR

**Current Implementation:**
```xml
<pressure_class_detection>
**PN-Druckstufe erkennen - KRITISCH für SDR-Auswahl!**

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
```

---

### 4. `<example>` (Lines 126-147)

**Purpose:** Show PE products with PN10 inheritance through "wie vor"

**Current Implementation:**
```xml
<example>
Chunk: "01.04.0160 PE-HD Bogen als Zulage, da 500, PN10, Stumpfschweißen, 2 St
        01.04.0170 Leistung wie vor, jedoch da 450, DN 400, 16 St
        01.04.0200 Leistung wie vor, jedoch da 315, DN 300, 20 St"

Output:
PRODUCT_COUNT: 3

Product 1: 01.04.0160 | PE-HD Bogen | d=500 DN=450 | **PN10 → SDR17** | Stumpfschweißen | 2 St
- Search: "Bogen PE SDR17 d500"
- Fallback: "Bogen PE100 SDR17 d500"

Product 2: 01.04.0170 | PE-HD Bogen | d=450 DN=400 | **PN10 inherited → SDR17** | wie vor (01.04.0160) | 16 St
- Inherits: PN10 (→SDR17), Stumpfschweißen from 01.04.0160
- Search: "Bogen PE SDR17 d450"

Product 3: 01.04.0200 | PE-HD Bogen | d=315 DN=300 | **PN10 inherited → SDR17** | wie vor (01.04.0160) | 20 St
- Inherits: PN10 (→SDR17), Stumpfschweißen from 01.04.0160
- Search: "Bogen PE SDR17 d315"

**WICHTIG:** PN10 wird durch "wie vor" geerbt! IMMER SDR17 in Suchanfragen für PE-Produkte!
</example>
```

**Key Points:**
- Shows 3 products: parent with explicit PN10, 2 children with inherited PN10
- All search queries include SDR17
- Explicitly shows `**PN10 inherited → SDR17**` notation

---

### 5. `<output_format>` (Lines 160-176)

**Purpose:** Require PN→SDR in output format

**Current Implementation:**
```xml
<output_format>
Write your complete response in {language}.

### PRODUCT_COUNT: [N]

### EXTRACTED_PRODUCTS
For each product:
**Product [N]:** [Position] | [Name Material] | d=[X] DN=[Y] | **PN=[Z] → SDR[W]** | [Connection/Notes] | [Qty]
- Primary search: "[deutsche Suchanfrage MIT SDR]"
- Fallback search: "[vereinfachte deutsche Suchanfrage MIT SDR]"
- wie vor: [inherited specs INCLUDING PN/SDR class]

**KRITISCH für PE-Produkte:**
- IMMER SDR in Suchanfragen einbeziehen!
- Bei "wie vor": PN/SDR vom Parent erben!
- PN10 → SDR17, PN16 → SDR11
</output_format>
```

**Key Points:**
- Format includes `**PN=[Z] → SDR[W]**`
- Primary search requires `MIT SDR`
- Explicit reminders about SDR inheritance

---

## EXTRACTION_TASK_PROMPT Changes

### 6. `<search_phases>` (Lines 235-268)

**Purpose:** Require SDR in all PE product searches

**Current Implementation:**
```xml
<search_phases>
Execute searches in this order. ALLE Suchanfragen auf Deutsch!

**⚠️ KRITISCH: Für PE-Produkte IMMER SDR in Suchanfrage einbeziehen!**
**Ohne SDR werden falsche Produkte gefunden (SDR11 statt SDR17)!**
**Bei "wie vor" Produkten: SDR vom Parent-Produkt übernehmen!**

Phase 1 - Direct RFP Terms WITH SDR (für PE-Produkte):
  Query: "[Produkttyp] [Material] SDR[X] d[Y]"
  Example (PN10): "Bogen PE SDR17 d315"
  Example (PN16): "Bogen PE SDR11 d110"
  Example (Valves): "Kugelhahn PP-H Verschraubung d63"

Phase 2 - Core with SDR:
  Query: "[Produkttyp] SDR[X] d[Y]"
  Example: "Bogen SDR17 d315"

Phase 3 - Discovery Refinement WITH SDR (REQUIRED if family name found):
  Use product family names discovered in Phase 1-2 results.
  Query: "[Discovered Family Name] SDR[X] d[Y]"
  Example: "FRIALEN Bogen SDR17 d315"
  Example: "VKD DualBlock PP d63"

Phase 4 - Broadened with SDR:
  Query: "[Produkttyp] PE SDR[X] d[Y]"
  Example: "Bogen PE SDR17 d315"

**NIEMALS ohne SDR suchen bei PE-Produkten mit bekannter PN!**

Phase 5 - Last Resort (only for valves/non-PE products):
  Query: "[Produkttyp] d[X]"
  Example: "Kugelhahn d63"
  **NUR verwenden wenn kein SDR bekannt (z.B. PVC-U Armaturen)**
</search_phases>
```

**Key Points:**
- Critical warning at top about SDR requirements
- Note about inheriting SDR from parent for "wie vor" products
- All examples include SDR17/SDR11
- Phase 5 is "Last Resort" only for non-PE products
- Explicit: "NIEMALS ohne SDR suchen bei PE-Produkten"

---

### 7. `<domain_rules>` (Lines 284-341)

**Purpose:** 6 critical domain rules for product selection

**Current Implementation includes:**

1. **Regel 1: PN zu SDR Zuordnung** - PN10 → SDR17, PN16 → SDR11
2. **Regel 2: FRIALONG Größenbeschränkung** - Only up to d63
3. **Regel 3: Stutzen-Material-Code** - PE (Code 03) vs PE100 (Code 07)
4. **Regel 4: Formstück-Präferenz** - "kurz" is default
5. **Regel 5: Flanschtyp-Unterscheidung** - Vorschweißbund vs FRIAGRIP
6. **Regel 6: Anwendungsspezifische Produktauswahl** - Swimming pool → VEE-Easyfit

---

## Domain Context File Changes

### `context/consolidated-aliaxis-context.md`

Added sections:
- **Section 3: PN-to-SDR Mapping Table** with formula and complete reference
- **Section 8: Product Selection Rules** (FRIALONG limits, end connectors, kurz/lang, flange types)
- **Section 9: Application-Based Product Selection** (swimming pool, chemical)

---

## Expected Behavior After Changes

### For "wie vor" Products:

**Input (RFP Chunk):**
```
01.04.0160 PE-HD Bogen da 500, PN10, Stumpfschweißen, 2 St
01.04.0200 Leistung wie vor, jedoch da 315, DN 300, 20 St
```

**Expected Plan Output:**
```
Product 2: 01.04.0200 | PE-HD Bogen | d=315 DN=300 | **PN10 inherited → SDR17** | wie vor (01.04.0160) | 20 St
- Inherits: PN10 (→SDR17), Stumpfschweißen from 01.04.0160
- Search: "Bogen PE SDR17 d315"
```

**Expected Search Query:** `"Bogen PE SDR17 d315"`

**Expected SKU:** `113194517` (SDR 17, ending in `517`)

**NOT:** `113194511` (SDR 11, ending in `511`)

---

## Potential Regression Points

### 1. Example in EXTRACTION_TASK_PROMPT Still Uses Valves Without SDR

The `<example_match>`, `<example_alternative>`, and `<example_no_match>` sections (Lines 349-378) still show valve examples without SDR:

```xml
<example_match>
Product: Kugelhahn PP-H, d=63, DN=50, Verschraubungen + Einlegeteile PE

1. "Kugelhahn PP-H Verschraubung d63" → PARTIAL | Discovered: VKD DualBlock
2. "VKD DualBlock PP d63" → GOOD | Discovered: —
3. "VKD DualBlock PP Verschraubung d63" → EXCELLENT | d63 DN50 ✓
```

**Issue:** These examples don't show PE fittings with SDR. The LLM might follow these patterns for PE products.

**Recommendation:** Add a PE fitting example with SDR17 to `<example_match>`:

```xml
<example_pe_fitting>
Product: PE-HD Bogen, d=315, DN=300, PN10 (inherited), Stumpfschweißen

1. "Bogen PE SDR17 d315" → GOOD | Discovered: FRIALEN
2. "FRIALEN Bogen SDR17 d315" → EXCELLENT | d315 DN300 SDR17 ✓

Result: MATCHED | SKU=113194517 | d=315 DN=300 | SDR17 ✓ | Confidence=0.95
</example_pe_fitting>
```

### 2. No SDR Validation in Output Format of EXTRACTION_TASK_PROMPT

The `<output_format>` in EXTRACTION_TASK_PROMPT (Lines 380-397) doesn't show SDR in the output:

```xml
**RFP:** [material] | d=[X] DN=[Y] | [connection]
```

**Recommendation:** Update to include SDR:

```xml
**RFP:** [material] | d=[X] DN=[Y] | **SDR[W] (from PN[Z])** | [connection]
```

### 3. Inconsistency Between Prompts

- PLAN_GENERATION_PROMPT output format shows: `**PN=[Z] → SDR[W]**`
- EXTRACTION_TASK_PROMPT output format does NOT show SDR

This inconsistency might cause the extraction agent to ignore SDR even if the plan includes it.

---

## Summary of All Changes Made

| Section | Prompt | Change Description |
|---------|--------|-------------------|
| `<wie_vor_rule>` | PLAN_GENERATION | Added PN inheritance requirement |
| `<application_detection>` | PLAN_GENERATION | New section for app context |
| `<pressure_class_detection>` | PLAN_GENERATION | New section for PN→SDR mapping |
| `<example>` | PLAN_GENERATION | Changed to PE Bogen with PN10 inheritance |
| `<output_format>` | PLAN_GENERATION | Added PN→SDR to format |
| `<search_phases>` | EXTRACTION_TASK | Made SDR mandatory for PE products |
| `<domain_rules>` | EXTRACTION_TASK | Added 6 critical domain rules |

---

## Next Steps to Verify Fix

1. Run extraction on chunk 6 (positions 01.04.0160-0250)
2. Verify search queries include "SDR17"
3. Verify matched SKUs end in `517` (not `511`)
4. If still failing, add PE fitting examples to EXTRACTION_TASK_PROMPT examples
