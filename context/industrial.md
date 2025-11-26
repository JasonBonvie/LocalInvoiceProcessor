# Aliaxis Product Catalog Context for RFP Matching

## Overview

This document provides structured context for matching German-language RFP (Request for Proposal) product requests to Aliaxis Deutschland GmbH product SKUs. The catalog covers industrial plastic piping systems including pipes, fittings, valves, and accessories.

---

## 1. Material Identification

### Material Codes and Properties

| Code | Full Name (German) | Full Name (English) | Color (RAL) | Temp. Range | Key Applications |
|------|---------------------|---------------------|-------------|-------------|------------------|
| PVC-U | Polyvinylchlorid, weichmacherfrei | Unplasticized PVC | RAL 7011 (dark gray) | up to 45°C | Chemical processing, water treatment |
| PVC-C | Polyvinylchlorid, nachchloriert | Post-chlorinated PVC | RAL 7035 (light gray) | up to 80°C | Higher temp applications, chlorine electrolysis |
| PE-HD / PE 100 | Polyethylen hoher Dichte | High-density polyethylene | RAL 9006 (black) | -40 to +60°C | Wastewater, swimming pools |
| PP-H / PP-R | Polypropylen | Polypropylene | RAL 7032 (gray) | up to 80°C | Chemical processing, surface treatment |
| PVDF | Polyvinylidenfluorid | Polyvinylidene fluoride | Opaque (natural) | up to 140°C | Extreme chemical resistance, pharma |

### Material Recognition in RFP Text

RFP requests may reference materials using various formats:
- Full names: "Polyvinylchlorid", "Hart-PVC"
- Abbreviated: "PVC-U", "PVDF", "PE-HD"
- Descriptive: "nachchloriert" (post-chlorinated = PVC-C)
- By application: "für aggressive Medien" (for aggressive media = typically PVDF or PVC-C)

---

## 2. Dimension System

### Critical Dimension Parameters

| Parameter | German Term | Description | Common Values |
|-----------|-------------|-------------|---------------|
| **d** | Außendurchmesser | Outer diameter (mm) | 12, 16, 20, 25, 32, 40, 50, 63, 75, 90, 110, 125, 140, 160, 180, 200, 225, 250, 280, 315 |
| **DN** | Nennweite / Nenndurchmesser | Nominal diameter | 10, 15, 20, 25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300 |
| **PN** | Nenndruck | Nominal pressure (bar) | 6, 10, 16 |
| **SDR** | Standard Dimension Ratio | Diameter-to-wall thickness ratio | 11, 13.6, 17, 17.6, 21 |
| **s** / **e** | Wanddicke | Wall thickness (mm) | Varies by d and SDR |

### Dimension Mapping: d to DN

**CRITICAL**: RFP requests often mix `d` (outer diameter) and `DN` (nominal diameter). These are NOT the same.

| d (mm) | DN |
|--------|-----|
| 16 | 10 |
| 20 | 15 |
| 25 | 20 |
| 32 | 25 |
| 40 | 32 |
| 50 | 40 |
| 63 | 50 |
| 75 | 65 |
| 90 | 80 |
| 110 | 100 |

**Example Interpretation**:
- RFP states: "DN 40, PVC-U 50" → This means DN 40 corresponds to d = 50 mm
- RFP states: "da 50" → This means outer diameter (d) = 50 mm

---

## 3. Article Number (Art.-Nr.) Structure

### General Format

Article numbers follow hierarchical patterns based on product category:

```
[Prefix][Product Code][Size][Variant]
```

### Examples by Product Type

#### Pipes (Rohre)
- Format: `621XXXYYY`
- Example: `621016050` = PVC-U Pipe, SDR 13.6, d = 50

#### Fittings (Formteile)
- Format: `721XXXXXXYYY`
- Example: `72100001050` = PVC-U 90° Elbow, d = 50

#### Unions/Screw Connections (Verschraubungen)
- Format: `721051XXXXX`
- Key distinction between product variants:

| Commercial Code Prefix | Product Type | Description |
|------------------------|--------------|-------------|
| **BIV** | Simple union with socket ends | Verschraubung, Klebemuffe |
| **BIFV** | Union with socket + threaded adapter | Verschraubung, Klebemuffe / Gewindemuffe |

### Seal Material Suffix

| Suffix in Commercial Code | Seal Material |
|---------------------------|---------------|
| E (e.g., BIV050**E**) | EPDM |
| F (e.g., BIV050**F**) | FKM (Viton) |

---

## 4. Product Categories and Article Codes

### Verschraubungen (Unions) - Critical Distinction

This is a common source of confusion. There are multiple union types:

| Article Code | German Name | Description | Connection Type |
|--------------|-------------|-------------|-----------------|
| 21.051.01 | Verschraubung, PVC-U, Klebemuffe | Standard union | Both ends: socket (Klebemuffe) |
| 21.051.02 | Verschraubung, PVC-U, Klebemuffe, EPDM (for DN 50) | Standard union, d=50 only | Both ends: socket |
| 21.051.032 | Verschraubung, PVC-U, Klebemuffe / Gewindemuffe | Transition union | One end: socket, other end: threaded insert |

**Visual Reference from Catalog:**
- Article 21.051.01/21.052.01 shows "BIV" commercial codes (e.g., BIV050E = Art.-Nr. 72105101050)
- Article 21.051.032 shows "BIFV" commercial codes (e.g., BIFV050112E = Art.-Nr. 72105132050)

### Klebfittings (Solvent Cement Fittings)

| Article Code | German Name | English Name |
|--------------|-------------|--------------|
| 21.000.01 | Bogen 90°, Klebemuffe | 90° Elbow, socket |
| 21.001.01 | Kurzbogen 90°, Klebemuffe | Short 90° Elbow, socket |
| 21.015.01 | Winkel 45°, Klebemuffe | 45° Elbow, socket |
| 21.020.01 | T-Stück, Klebemuffe | Tee, socket |
| 21.030.01 | Muffe, Klebemuffe | Coupling, socket |
| 21.035.01 | Reduktion, Klebemuffe | Reducer, socket |

### Armaturen (Valves)

| Type | German Name | Article Code Pattern |
|------|-------------|---------------------|
| 2-Way Ball Valve | 2-Wege-Kugelhahn | Typ 447 VKD |
| 3-Way Ball Valve | 3-Wege-Kugelhahn | Typ 453/454 TKD |
| Diaphragm Valve | Membranventil | Typ 882 DK / 885 VM |
| Butterfly Valve | Absperrklappe | Typ 167 FEOV / 567 FKOV |
| Check Valve | Rückschlagventil | Various |
| Ball Check Valve | Kugelrückschlagventil | Various |
| Strainer | Schmutzfänger | Various |

---

## 5. Connection Types (Anschlussart)

| German Term | English | Code in Article System |
|-------------|---------|------------------------|
| Klebemuffe | Solvent cement socket | 2 (Muffe) |
| Klebestutzen | Solvent cement spigot | 0 (Stutzen) |
| Gewindemuffe | Threaded socket (female) | 1 (Gewinde) |
| Gewindestutzen | Threaded spigot (male) | - |
| Flansch | Flange | 4, 8, 9 |
| Verschraubung | Union connection | 5 |
| LS Stutzen (PE) | Long spigot for PE welding | 3 |
| LS Stutzen (PP) | Long spigot for PP welding | 7 |

---

## 6. Seal/Gasket Materials (Dichtungswerkstoffe)

| Code | Material | Temperature Range | Chemical Resistance |
|------|----------|-------------------|---------------------|
| EPDM | Ethylen-Propylen-Kautschuk | -40 to +120°C | Water, weak acids/bases, ozone |
| FKM | Fluorkautschuk (Viton) | -20 to +200°C | Oils, fuels, strong acids |
| PTFE | Polytetrafluorethylen | -200 to +260°C | Universal chemical resistance |
| NBR | Nitril-Butadien-Kautschuk | -30 to +100°C | Oils, fuels |

---

## 7. RFP Parsing Guidelines

### Common RFP Patterns (German)

```
"Verschraubung aus PVC-U, da 50"
→ Material: PVC-U
→ Product: Verschraubung (Union)
→ Dimension: d = 50 mm (NOT DN 50)
```

```
"sonstige Leistung wie vor, DN 40, PVC-U 50"
→ "sonstige Leistung wie vor" = same specification as previous item
→ DN 40 = Nominal diameter 40
→ PVC-U 50 = PVC-U material, d = 50 mm (DN 40 corresponds to d = 50)
```

```
"liefern und montieren"
→ Scope includes supply AND installation
```

### Disambiguation Rules

1. **When both DN and d are mentioned**: Use d (outer diameter) for SKU matching
2. **When only DN is mentioned**: Convert to d using the mapping table
3. **When "da" is mentioned**: This explicitly means outer diameter (d außen)
4. **When seal material is not specified**: Default is typically EPDM (Code: E)

### Product Type Disambiguation

For unions (Verschraubungen), determine the correct variant:

| If RFP mentions... | Select... |
|-------------------|-----------|
| Only "Verschraubung" + socket connection | BIV (21.051.01) - Simple union |
| "Übergang" or transition to thread | BIFV (21.051.032) - Transition union |
| Metal thread adapter ("Metallanschluss") | Übergangsverschraubung series |
| "Gewindemuffe" or threaded sleeve | BIFV variant |

---

## 8. Automated Matching Logic

### Step 1: Extract Material
```
Search for: PVC-U, PVC-C, PE-HD, PE, PP, PVDF, ABS
Fallback: Check for descriptive terms (nachchloriert → PVC-C)
```

### Step 2: Extract Dimension
```
Priority 1: Look for "d XX" or "da XX" → Use XX directly
Priority 2: Look for "DN XX" → Convert using d/DN table
Priority 3: Look for bare number after material code → Likely d value
```

### Step 3: Identify Product Type
```
Map German product names to article code families:
- Verschraubung → 21.051.XX
- Bogen/Winkel → 21.000.XX / 21.010.XX / 21.015.XX
- T-Stück → 21.020.XX
- Kugelhahn → Typ 447/453/454
```

### Step 4: Identify Connection Type
```
Default for fittings: Klebemuffe (socket)
Check for: Gewinde (thread), Flansch (flange), Stutzen (spigot)
```

### Step 5: Identify Seal Material
```
Default: EPDM (suffix E)
Check for: FKM/Viton (suffix F), PTFE
```

### Step 6: Construct Article Number
```
Use the pattern: [Category Prefix][Product Code][Dimension][Variant]
Cross-reference with Commercial Code for validation
```

---

## 9. Catalog Reference Codes

### Stock Status (Lagerstatus - LS)
| Code | Meaning |
|------|---------|
| MTS | Make-to-Stock (typically available) |
| MTO | Make-to-Order (lead time applies) |

### Discount Group (Rabattgruppe - RG)
Used for pricing tiers, not for product identification.

---

## 10. Key Terminology Glossary

| German | English | Context |
|--------|---------|---------|
| Verschraubung | Union / Screw connection | Demountable pipe connection |
| Klebemuffe | Solvent cement socket | Glued connection |
| Gewindemuffe | Threaded socket | Female thread |
| Überwurfmutter | Union nut | Part of union assembly |
| Einlegeteil | Insert piece | Threaded insert for transitions |
| Bundbuchse | Stub flange / Collar bush | For flange connections |
| Losflansch | Loose flange / Backing flange | Rotatable flange ring |
| Vorschweißbund | Weld-on collar | For welded flange assemblies |
| Dichtung | Seal / Gasket | Sealing element |
| O-Ring | O-Ring | Specific seal type |
| Flachdichtung | Flat gasket | For flange sealing |
| Druckschlauchtülle | Hose connector | Hose barb fitting |
| Behälteranschluss | Tank connection | Tank/vessel fitting |
| Wanddurchführung | Wall penetration | Through-wall fitting |

---

## 11. Example SKU Resolution

### Input RFP:
```
01.04.2000    Verschraubung aus PVC-U, da 50
              sonstige Leistung wie vor,
              DN 40, PVC-U 50
              liefern und montieren
```

### Resolution Process:

1. **Product Type**: "Verschraubung" → Union family
2. **Material**: "PVC-U" explicitly stated
3. **Dimension**: 
   - "da 50" = outer diameter 50 mm
   - "DN 40" confirms this (DN 40 ≈ d 50)
4. **Connection Type**: Not specified → Default to Klebemuffe (socket)
5. **Seal Material**: Not specified → Default to EPDM

### Candidate SKUs:

| Option | Commercial Code | Art.-Nr. | Description |
|--------|-----------------|----------|-------------|
| **A** | BIV050E | 72105101050 | Simple union, socket/socket, EPDM |
| **B** | BIFV050112E | 72105132050 | Transition union, socket/thread, EPDM |

### Decision Criteria:
- If RFP mentions only socket connections or no transition requirement → **Option A (BIV)**
- If RFP mentions thread connection, metal interface, or "Übergang" → **Option B (BIFV)**

---

## 12. Validation Checklist

Before finalizing SKU selection, verify:

- [ ] Material code matches RFP specification
- [ ] Dimension (d) correctly interpreted (not confused with DN)
- [ ] Product variant matches connection requirements
- [ ] Seal material appropriate for application (default EPDM if unspecified)
- [ ] PN rating sufficient for application pressure
- [ ] Product exists in catalog (check LS status: MTS/MTO)
