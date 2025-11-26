# Aliaxis Product Catalogue Context for RFP-to-SKU Matching

## Document Purpose

This document provides structured context for matching customer RFP (Request for Proposal) requests to specific Aliaxis product SKUs. The challenge is that RFP requests often use abbreviated, inconsistent, or incomplete terminology that must be mapped to precise catalogue specifications.

---

## 1. Understanding the Product Hierarchy

### Brand Structure

Aliaxis Deutschland operates multiple product brands:

| Brand | Application | Material |
|-------|-------------|----------|
| **FRIALEN** | Gas, Water, Industrial PE pipelines | PE 100, PE 80 |
| **FRIAFIT** | Wastewater/sewage systems | PE |
| **FRIATOOLS** | Equipment & welding devices | N/A |
| **FRIACORE** | Repair & connection technology | Various |
| **MAGNUM 3G / PHILMAC UNI** | Compression fittings | PP, Brass |
| **FIP** | Industrial piping | PVC-U, PVC-C, PP, PVDF |

### Product Type Codes (FRIALEN Examples)

```
UB     = Muffe ohne Anschlag (Coupler without stop)
MB     = Muffe mit Anschlag (Coupler with removable stop)
MR     = Reduziermuffe (Reducing coupler)
MV     = Verschlussmuffe (End cap coupler)
W30/45/90 = Winkel (Elbow) with angle in degrees
WS11   = Winkel mit Spitzende (Elbow with spigot end)
WET    = Etagenwinkel (Offset elbow)
T      = T-Stück (Tee)
TA     = T-Stück mit Spitzende (Tee with spigot)
DAV    = Druckanbohrventil (Tapping valve)
DAA    = Druckanbohrarmatur (Tapping fitting)
DAP    = Horizontale Druckanbohrarmatur (Horizontal tapping fitting)
SA     = Sattel (Saddle)
RS     = Reparatursattel (Repair saddle)
EFL    = Einschweißflansch (Weld-in flange)
```

---

## 2. Critical Dimension Parameters

### Diameter Notation

| Symbol | German Term | Meaning |
|--------|-------------|---------|
| **d** | Durchmesser | Pipe outer diameter (primary size) |
| **da** | Außendurchmesser | Outer diameter |
| **di** | Innendurchmesser | Inner diameter |
| **DN** | Nennweite | Nominal diameter (approximate inner bore) |
| **DN/OD** | - | Nominal diameter based on outer diameter |
| **d1, d2** | - | For reducers: d1 = larger, d2 = smaller |
| **D** | - | Fitting outer diameter |

### SDR (Standard Dimension Ratio)

SDR = Outer Diameter / Wall Thickness

| SDR | Wall Thickness | Typical Use | Max Pressure (Water) | Max Pressure (Gas) |
|-----|----------------|-------------|---------------------|-------------------|
| **SDR 7.4** | Thickest | High pressure | 25 bar | - |
| **SDR 9** | - | High pressure | 20 bar | - |
| **SDR 11** | Standard | Most common | 16 bar | 10 bar |
| **SDR 17** | - | Medium pressure | 10 bar | 5 bar |
| **SDR 17.6** | - | Medium pressure | 10 bar | 5 bar |
| **SDR 26** | Thinnest | Low pressure | 6 bar | 4 bar |

**Compatibility Rule**: A fitting rated for "SDR 11 - 17.6" can accept pipes with SDR values in that range.

### Pressure Ratings

| Symbol | Meaning | Application |
|--------|---------|-------------|
| **PN** | Pressure Nominal | General pressure class |
| **PFA** | Allowable pressure | Water applications |
| **MOP** | Maximum Operating Pressure | Gas applications |

---

## 3. Material Specifications

### Pipe/Fitting Materials

| Code | Material | Application |
|------|----------|-------------|
| **PE 100** | Polyethylene (high density) | Gas, Water, Industrial |
| **PE 100-RC** | PE with enhanced crack resistance | Trenchless installation |
| **PE 80** | Polyethylene (medium density) | Older installations |
| **PVC-U** | Unplasticized PVC | Industrial, Pressure |
| **PVC-C** | Chlorinated PVC | Chemical resistance |
| **PP** | Polypropylene | Chemical, Hot water |
| **PVDF** | Polyvinylidene fluoride | High purity, Chemical |

### Seal/Gasket Materials

| Code | Material | Application |
|------|----------|-------------|
| **EPDM** | Ethylene-Propylene rubber | Water, General use |
| **FKM** | Fluorocarbon rubber (Viton) | Chemical resistance, Higher temp |
| **NBR** | Nitrile rubber | Oil resistance |

---

## 4. Connection Types (German-English)

| German Term | English | Description |
|-------------|---------|-------------|
| **Klebemuffe** | Solvent cement socket | Glued connection |
| **Gewindemuffe** | Threaded socket | Internal thread |
| **Außengewinde** | External thread | Male thread |
| **Innengewinde** | Internal thread | Female thread |
| **Spitzende** | Spigot end | Plain end for insertion |
| **Flansch** | Flange | Bolted connection |
| **Schweißmuffe** | Electrofusion socket | Welded (for PE) |
| **Überwurfmutter** | Union nut | Compression fitting |
| **Verschraubung** | Union/fitting | Threaded assembly |

---

## 5. SKU/Article Number Patterns

### FRIALEN Products (6-digit codes)

```
Format: 6XXXXX
Example: 612662 (UB SDR 11 d32)

Pattern observations:
- 612XXX: Basic couplers (UB, MB)
- 615XXX: Extended range, special items
- 616XXX: Newer products, specialized
- 617XXX: Latest additions
```

### FIP PVC-U Products (11-digit codes)

```
Format: 72105XXXXXX
Example: 72105101050 (BIV050E - Verschraubung d50, EPDM)

Structure breakdown:
- 72105: Product family prefix
- 1XXXXX: Variant code
- Last digits often correlate to diameter
```

### Ordering/Commercial Codes

```
BIV016E = EPDM seal, d16
BIV016F = FKM seal, d16
BIFV050112E = Specific variant with d50
```

---

## 6. RFP Request Interpretation Rules

### Common RFP Abbreviations & Translations

| RFP Text | Likely Meaning |
|----------|----------------|
| "da 50" | Outer diameter 50mm |
| "DN 40" | Nominal size 40 |
| "PVC-U 50" | PVC-U material, size 50 |
| "Verschraubung" | Union fitting (threaded assembly) |
| "liefern und montieren" | Supply and install |
| "sonstige Leistung wie vor" | Same specification as previous item |

### Size Correlation Table (DN to d)

| DN (Nominal) | d (Outer Diameter PE) | d (PVC-U) |
|--------------|----------------------|-----------|
| 15 | 20 | 16 |
| 20 | 25 | 20 |
| 25 | 32 | 25 |
| 32 | 40 | 32 |
| 40 | 50 | 40 |
| 50 | 63 | 50 |
| 65 | 75 | 63 |
| 80 | 90 | 75 |
| 100 | 110 | 90/110 |
| 125 | 125/140 | 125 |
| 150 | 160/180 | 160 |

---

## 7. Matching Logic Framework

### Step 1: Identify Material

```
Keywords: PVC-U, PE, PP → Determines product family (FIP vs FRIALEN)
```

### Step 2: Identify Product Type

```
Keywords: Muffe, Winkel, T-Stück, Verschraubung, Bogen, Kupplung
```

### Step 3: Determine Size

```
Look for: d XX, da XX, DN XX, Ø XX, NW XX
Convert DN to d if needed using correlation table
```

### Step 4: Identify Connection Type

```
Klebemuffe, Gewinde, Flansch, Spitzende
```

### Step 5: Check Pressure/SDR Requirements

```
PN XX, SDR XX, bar ratings
Default to SDR 11 if not specified for PE
```

### Step 6: Seal Material (if applicable)

```
EPDM (default), FKM (chemical applications)
```

---

## 8. Example Matching Scenarios

### Scenario A: RFP Request

```
"Verschraubung aus PVC-U, da 50, DN 40, PVC-U 50"
```

**Analysis:**
- Material: PVC-U → FIP catalogue
- Product: Verschraubung (Union)
- Size: da 50 (outer diameter 50mm)
- DN 40 suggests the nominal bore

**Match candidates from Image 2:**
- BIV050E (72105101050) - Klebemuffe, EPDM, d50
- BIFV050112E (72105132050) - Klebemuffe/Gewindemuffe, EPDM, d50

### Scenario B: RFP Request

```
"PE-Schweißmuffe d110, SDR 11"
```

**Analysis:**
- Material: PE → FRIALEN catalogue
- Product: Schweißmuffe (Coupler)
- Size: d110
- SDR: 11

**Match from catalogue:**
- UB SDR 11 d110: Art.-Nr. **612668**

---

## 9. Critical Context for Accurate Matching

### What the Model MUST Know

1. **d ≠ DN**: These are different measurements. d = actual outer diameter, DN = nominal size approximation

2. **SDR determines pressure class AND compatibility**: A fitting's SDR range defines which pipe wall thicknesses it accepts

3. **Material determines catalogue**: PVC-U → FIP products, PE → FRIALEN products

4. **Seal material affects article number**: Same fitting with EPDM vs FKM = different SKU

5. **"wie vor" references**: RFPs often reference previous line items - context must be carried forward

6. **Multiple valid matches**: One RFP description may match multiple SKUs if specifications are incomplete

7. **Thread standards**: 
   - ISO 228 = parallel thread (Zylindrisch)
   - ISO 7-1 = tapered thread (Konisch)

8. **Dimension priority**: When RFP gives both DN and d, use **d** for matching

9. **Default assumptions**:
   - If no seal specified → EPDM
   - If no SDR specified for PE → SDR 11
   - If no pressure specified → match based on other parameters

---

## 10. Red Flags / Ambiguity Signals

When these appear, request clarification or provide multiple options:

- DN given without d (conversion may be ambiguous)
- Material not clearly specified
- Connection type missing
- "oder gleichwertig" (or equivalent) - suggests flexibility
- Old date formats or standards references
- Pressure requirements that don't match standard SDR values
- Mixed metric and imperial units

---

## 11. FIP PVC-U Verschraubungen (Unions) - Detailed Reference

### Product Line: 21.051.01/21.052.01 - Verschraubung, PVC-U, Klebemuffe

**Description:**
- Connection: Klebemuffe (solvent cement socket)
- O-Ring: EPDM or FKM (on request)
- Union nut with cylindrical thread per ISO 228

### BIV Series (Dichtung: EPDM)

| d | R₁ | E | H | L | Z | PN | Gewicht [kg] | VE | LS | RG | Commercial Code | Art.-Nr. |
|---|-----|-----|-----|-----|-----|-----|--------------|-----|-----|-----|----------------|----------|
| 16 | 3/4" | 33 | 41 | 14 | 13 | 16 | 0,030 | 300 | MTS | A10 | BIV016E | 72105101016 |
| 20 | 1" | 41 | 45 | 16 | 13 | 16 | 0,040 | 180 | MTS | A10 | BIV020E | 72105101020 |
| 25 | 1 1/4" | 50 | 51 | 19 | 13 | 16 | 0,070 | 100 | MTS | A10 | BIV025E | 72105101025 |
| 32 | 1 1/2" | 58 | 57 | 22 | 13 | 16 | 0,090 | 70 | MTS | A10 | BIV032E | 72105101032 |
| 40 | 2" | 72 | 67 | 26 | 15 | 16 | 0,150 | 40 | MTS | A10 | BIV040E | 72105101040 |
| 50 | 2 1/4" | 79 | 79 | 31 | 17 | 16 | 0,180 | 90 | MTS | A10 | BIV050E | **72105101050** |
| 63 | 2 3/4" | 98 | 98 | 38 | 22 | 16 | 0,330 | 45 | MTS | A10 | BIV063E | 72105101063 |
| 75 | 3 1/2" | 123 | 110 | 44 | 22 | 10 | 0,560 | 28 | MTS | A10 | BIV075E | 72105101075 |
| 90 | 4" | 135 | 125 | 51 | 23 | 10 | 0,750 | 22 | MTS | A10 | BIV090E | 72105101090 |
| 110 | 5" | 165 | 140 | 61 | 23 | 10 | 1,300 | 12 | MTS | A10 | BIV110E | 72105101110 |

### Product Line: 21.051.032 - Verschraubung, PVC-U, Klebemuffe / Gewindemuffe

**Description:**
- Connection: Klebemuffe (socket) / Gewindemuffe (threaded insert)
- Suitable for plastic threads only
- O-Ring: EPDM, FKM on request
- Union nut and threaded insert with cylindrical thread per ISO 228

### BIFV Series (Dichtung: EPDM)

| d | R | R₁ | E | H | L | L1 | Z | PN | Gewicht [kg] | VE | LS | RG | Commercial Code | Art.-Nr. |
|---|-----|------|-----|-----|-----|-----|-----|-----|--------------|-----|-----|-----|----------------|----------|
| 16 | 3/8" | 3/4" | 33 | 41 | 14 | 11,4 | 15,6 | 16 | 0,030 | 300 | MTO | A10 | BIFV016038E | 72105132016 |
| 20 | 1/2" | 1" | 41 | 45 | 16 | 15 | 14 | 16 | 0,040 | 180 | MTS | A10 | BIFV020012E | 72105132020 |
| 25 | 3/4" | 1 1/4" | 50 | 51 | 19 | 16,3 | 15,7 | 16 | 0,070 | 100 | MTS | A10 | BIFV025034E | 72105132025 |
| 32 | 1" | 1 1/2" | 58 | 57 | 22 | 19,1 | 15,9 | 16 | 0,090 | 60 | MTO | A10 | BIFV0321100E | 72105132032 |
| 40 | 1 1/4" | 2" | 72 | 67 | 26 | 21,4 | 19,6 | 16 | 0,150 | 40 | MTO | A10 | BIFV040114E | 72105132040 |
| 50 | 1 1/2" | 2 1/4" | 79 | 72 | 31 | 21,4 | 19,6 | 16 | 0,180 | 90 | MTS | A10 | BIFV050112E | **72105132050** |
| 63 | 2" | 2 3/4" | 98 | 88 | 38 | 25,7 | 24 | 16 | 0,320 | 60 | MTS | A10 | BIFV063200E | 72105132063 |
| 75 | 2 1/2" | 3 1/2" | 123 | 108 | 44 | 30,2 | 10 | 10 | 0,560 | 28 | MTO | A10 | BIFV075212E | 72105132075 |
| 90 | 3" | 4" | 140 | 124 | 51 | 33,3 | 40,6 | 10 | 0,750 | 22 | MTO | A10 | BIFV090300E | 72105132090 |

---

## 12. Image Context from RFP Example

The RFP example shown in Image 1 contains:

```
01.04.2000    Verschraubung aus PVC-U, da 50
              sonstige Leistung wie vor,
              DN 40, PVC-U 50
              liefern und montieren
```

**Key interpretation:**
- Date format: DD.MM.YYYY (German standard)
- "sonstige Leistung wie vor" = specifications carry forward from previous item
- da 50 = outer diameter 50mm
- DN 40 = nominal diameter 40 (for thread reference, R₁ mapping)
- "liefern und montieren" = supply and install (scope indicator, not product spec)

**Matching priority for this request:**
1. Material: PVC-U ✓
2. Product: Verschraubung ✓
3. Size: d 50 (da 50) ✓
4. Connection: Not specified → check "wie vor" reference or default to Klebemuffe

**Best matches:**
- If Klebemuffe only: **BIV050E** (72105101050)
- If Klebemuffe/Gewindemuffe: **BIFV050112E** (72105132050)

---

## 13. Hydrogen (H2) Ready Products

Products marked with the H2 symbol are certified for 100% hydrogen applications up to MOP 10 bar. This is confirmed by:
- DBI Gastechnisches Institut GmbH
- Kiwa Gastec per AR 214

When an RFP specifies hydrogen application, filter for H2-certified products only.

---

## 14. Glossary of German Technical Terms

| German | English | Context |
|--------|---------|---------|
| Anschlag | Stop | Internal stop in coupler |
| Bogen | Bend/Elbow | Pipe direction change |
| Druckanbohrarmatur | Tapping fitting | Under-pressure connection |
| Einstecktiefe | Insertion depth | How far pipe enters fitting |
| Gewinde | Thread | Screw connection |
| Heizwendelschweißen | Electrofusion welding | PE joining method |
| Kugelhahn | Ball valve | Shut-off device |
| Liefern | Supply/Deliver | Scope of work |
| Montieren | Install/Assemble | Scope of work |
| Muffe | Socket/Coupler | Female connection |
| Nennweite | Nominal size | Approximate internal bore |
| Rohr | Pipe | Tubular product |
| Sattel | Saddle | Branch connection |
| Schälgerät | Pipe scraper | Surface preparation tool |
| Schweißgerät | Welding machine | Joining equipment |
| Spitzende | Spigot | Male plain end |
| Stück | Piece | Unit of measure |
| Übergang | Transition | Material/size change |
| Verschraubung | Union | Demountable connection |
| Winkel | Elbow/Angle | Direction fitting |

---

*Document Version: 1.0*
*Based on: Aliaxis Deutschland Produktkatalog 2025 (Valid from 01.11.2024)*
