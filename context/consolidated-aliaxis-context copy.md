# Aliaxis Product Catalogue - Consolidated Context for RFP-to-SKU Matching

## Document Purpose

This consolidated reference provides structured context for matching German-language RFP (Request for Proposal) product requests to specific Aliaxis Deutschland GmbH product SKUs. It covers industrial plastic piping systems across multiple product brands and catalogues.

---

## 1. Brand and Product Hierarchy

### Aliaxis Deutschland Product Brands

| Brand | Application | Materials | Typical Use Cases |
|-------|-------------|-----------|-------------------|
| **FIP** | Industrial piping, chemical processing | PVC-U, PVC-C, PP, PVDF | Chemical plants, water treatment |
| **FRIALEN** | Gas, Water, Industrial PE pipelines | PE 100, PE 80 | Underground utilities, gas distribution |
| **FRIAFIT** | Wastewater/sewage systems | PE | Building drainage, sewage |
| **FRIATOOLS** | Equipment & welding devices | N/A | Installation tools |
| **FRIACORE** | Repair & connection technology | Various | Pipeline repair |
| **MAGNUM 3G / PHILMAC UNI** | Compression fittings | PP, Brass | Quick connections |
| **AkathermPlus** | Double-pipe containment systems | PE-HD | Hazardous wastewater, leak detection |

### Material-to-Catalogue Mapping

| Material | Primary Catalogue | Secondary Options |
|----------|-------------------|-------------------|
| PVC-U | FIP | - |
| PVC-C | FIP | - |
| PP | FIP | - |
| PVDF | FIP | - |
| PE-HD / PE 100 | FRIALEN | AkathermPlus (double-pipe) |
| PE 80 | FRIALEN | - |

---

## 2. Material Specifications

### Pipe/Fitting Materials

| Code | Full Name (German) | Full Name (English) | Color (RAL) | Temp. Range | Key Applications |
|------|---------------------|---------------------|-------------|-------------|------------------|
| **PVC-U** | Polyvinylchlorid, weichmacherfrei | Unplasticized PVC | RAL 7011 (dark gray) | 0°C to +60°C | Chemical processing, water treatment, pressure systems |
| **PVC-C** | Polyvinylchlorid, nachchloriert | Post-chlorinated PVC | RAL 7035 (light gray) | up to 80°C | Higher temp applications, chlorine electrolysis |
| **PE-HD / PE 100** | Polyethylen hoher Dichte | High-density polyethylene | RAL 9006 (black) | -40°C to +60°C | Industrial drainage, chemical resistant, gas/water |
| **PE 100-RC** | PE mit erhöhter Rissbeständigkeit | PE with enhanced crack resistance | Black | -40°C to +60°C | Trenchless installation |
| **PE 80** | Polyethylen mittlerer Dichte | Medium-density PE | Black | -40°C to +60°C | Older installations |
| **PP-H / PP-R** | Polypropylen | Polypropylene | RAL 7032 (gray) | up to 80°C | Chemical processing, surface treatment |
| **PVDF** | Polyvinylidenfluorid | Polyvinylidene fluoride | Opaque (natural) | up to 140°C | Extreme chemical resistance, pharma, high purity |
| **ABS** | Acrylnitril-Butadien-Styrol | Acrylonitrile Butadiene Styrene | Various | - | Specific applications |

### Material Recognition in RFP Text

RFP requests may reference materials using various formats:
- **Full names**: "Polyvinylchlorid", "Hart-PVC"
- **Abbreviated**: "PVC-U", "PVDF", "PE-HD"
- **Descriptive**: "nachchloriert" (post-chlorinated = PVC-C)
- **By application**: "für aggressive Medien" (for aggressive media = typically PVDF or PVC-C)

---

## 3. Dimension System

### Critical Dimension Parameters

| Parameter | German Term | Description | Common Values |
|-----------|-------------|-------------|---------------|
| **d** | Außendurchmesser | Outer diameter (mm) - PRIMARY identifier | 12, 16, 20, 25, 32, 40, 50, 63, 75, 90, 110, 125, 140, 160, 180, 200, 225, 250, 280, 315 |
| **da** | Außendurchmesser | Outer diameter (same as d) | Same as above |
| **di** | Innendurchmesser | Inner diameter (for flow calculations) | Varies |
| **DN** | Nennweite / Nenndurchmesser | Nominal diameter (approximate inner bore) | 10, 15, 20, 25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300 |
| **DN/OD** | - | Nominal diameter based on outer diameter | - |
| **d1, d2** | - | For reducers: d1 = larger, d2 = smaller | - |
| **D** | - | Fitting outer diameter | - |
| **e / s** | Wanddicke | Wall thickness (mm) | Varies by d and SDR |
| **L** | Länge | Total length (mm) | - |
| **E** | Einbautiefe | Installation depth | - |
| **H** | Höhe | Height | - |
| **Z** | - | Additional dimension | - |
| **PN** | Nenndruck | Nominal pressure (bar) | 6, 10, 16 |
| **SDR** | Standard Dimension Ratio | Diameter-to-wall thickness ratio | 7.4, 9, 11, 13.6, 17, 17.6, 21, 26 |

### SDR (Standard Dimension Ratio) Reference

SDR = Outer Diameter / Wall Thickness

| SDR | Wall Thickness | Typical Use | Max Pressure (Water) | Max Pressure (Gas) |
|-----|----------------|-------------|---------------------|-------------------|
| **SDR 7.4** | Thickest | High pressure | 25 bar | - |
| **SDR 9** | - | High pressure | 20 bar | - |
| **SDR 11** | Standard | Most common (default if unspecified) | 16 bar | 10 bar |
| **SDR 13.6** | - | Medium-high pressure | 12.5 bar | - |
| **SDR 17** | - | Medium pressure | 10 bar | 5 bar |
| **SDR 17.6** | - | Medium pressure | 10 bar | 5 bar |
| **SDR 26** | Thinnest | Low pressure | 6 bar | 4 bar |

**Compatibility Rule**: A fitting rated for "SDR 11 - 17.6" can accept pipes with SDR values in that range.

### DN to d (Outer Diameter) Conversion Table

**CRITICAL**: RFP requests often mix `d` (outer diameter) and `DN` (nominal diameter). These are NOT the same.

| DN (Nominal) | d (PE Systems) | d (PVC-U) |
|--------------|----------------|-----------|
| 10 | 16 | 16 |
| 15 | 20 | 16/20 |
| 20 | 25 | 20/25 |
| 25 | 32 | 25/32 |
| 32 | 40 | 32/40 |
| 40 | 50 | 40/50 |
| 50 | 63 | 50/63 |
| 65 | 75 | 63/75 |
| 80 | 90 | 75/90 |
| 100 | 110 | 90/110 |
| 125 | 125/140 | 125/140 |
| 150 | 160/180 | 160 |
| 200 | 200/225 | 200 |
| 250 | 250/280 | 250 |
| 300 | 315 | 315 |

**Interpretation Examples**:
- RFP states: "DN 40, PVC-U 50" → DN 40 corresponds to d = 50 mm
- RFP states: "da 50" → Outer diameter (d) = 50 mm
- When both DN and d given: **Use d for SKU matching**

### Standard Dimension Series

**PVC-U:**
```
d: 16, 20, 25, 32, 40, 50, 63, 75, 90, 110, 125, 160, 200, 225, 250, 315
```

**PE-HD Double-Pipe Systems (AkathermPlus):**
```
System Langmuffe: 160/110, 200/125, 250/160, 315/200
System B:         110/56, 110/63, 125/75, 160/90, 160/110, 200/125, 250/160, 315/200
```

---

## 4. Connection Types (Verbindungsarten)

| German Term | English | Code Indicator | Description |
|-------------|---------|----------------|-------------|
| **Klebemuffe** | Solvent cement socket | 2 (Muffe) | Glued connection - standard for PVC-U |
| **Klebestutzen** | Solvent cement spigot | 0 (Stutzen) | Plain end for insertion |
| **Gewindemuffe** | Threaded socket | 1 (Gewinde) | Female/internal thread - "F" suffix |
| **Gewindestutzen** | Threaded spigot | - | Male/external thread |
| **Außengewinde** | External thread | - | Male thread |
| **Innengewinde** | Internal thread | - | Female thread |
| **Spitzende** | Spigot end | - | Plain end for insertion |
| **Flansch** | Flange | 4, 8, 9 | Bolted connection |
| **Schweißmuffe** | Electrofusion socket | - | Welded (for PE systems) |
| **Heizwendelschweißmuffe** | Electrofusion socket | - | For PE systems |
| **Stumpfschweißen** | Butt welding | - | For PE systems |
| **Verschraubung** | Union connection | 5 | Threaded assembly |
| **Überwurfmutter** | Union nut | - | Compression fitting |
| **LS Stutzen (PE)** | Long spigot for PE welding | 3 | - |
| **LS Stutzen (PP)** | Long spigot for PP welding | 7 | - |

---

## 5. Seal/Gasket Materials (Dichtungswerkstoffe)

| Code | Material | Full German Name | Temperature Range | Applications | Commercial Code Suffix |
|------|----------|------------------|-------------------|--------------|------------------------|
| **EPDM** | Ethylene Propylene Diene | Ethylen-Propylen-Kautschuk | -40°C to +120°C | Water, weak acids/bases, ozone - **DEFAULT** | E |
| **FKM** | Fluoroelastomer (Viton) | Fluorkautschuk | -20°C to +200°C | Oils, fuels, strong acids, aggressive chemicals | F |
| **PTFE** | Polytetrafluoroethylene | Polytetrafluorethylen | -200°C to +260°C | Universal chemical resistance | - |
| **NBR** | Nitrile Rubber | Nitril-Butadien-Kautschuk | -30°C to +100°C | Oils, fuels | - |
| **CR** | Chloroprene (Neoprene) | Chloropren | - | Oils, weathering | - |

**Default Assumption**: If seal material not specified → EPDM

---

## 6. Article Number (SKU) Structure Patterns

### FIP PVC-U Products (11-digit codes)

**Format**: `72105XXXXXX`

| Segment | Position | Meaning |
|---------|----------|---------|
| 72105 | 1-5 | Product family prefix |
| 1 | 6 | Sub-category (01=socket, 13=socket/thread) |
| XX | 7-8 | Seal type (01=EPDM, 20=FKM) |
| YY | 9-10 | Dimension code |
| ZZ | 11-12 | Variant |

**Examples:**
- `72105101050` = Verschraubung, Klebemuffe, EPDM, d50 (BIV050E)
- `72105132050` = Verschraubung, Klebemuffe/Gewindemuffe, EPDM, d50 (BIFV050112E)
- `72105201050` = Verschraubung, Klebemuffe, FKM, d50 (BIV050F)

### FIP Commercial Code Patterns

```
BIV016E = EPDM seal, d16, simple union
BIV016F = FKM seal, d16, simple union
BIFV050112E = Transition union, d50, EPDM
```

| Commercial Code Prefix | Product Type | Description |
|------------------------|--------------|-------------|
| **BIV** | Simple union with socket ends | Verschraubung, Klebemuffe |
| **BIFV** | Union with socket + threaded adapter | Verschraubung, Klebemuffe / Gewindemuffe |

### FRIALEN Products (6-digit codes)

**Format**: `6XXXXX`

| Pattern | Product Category |
|---------|------------------|
| 612XXX | Basic couplers (UB, MB) |
| 615XXX | Extended range, special items |
| 616XXX | Newer products, specialized |
| 617XXX | Latest additions |

**Example**: `612662` = UB SDR 11 d32

### FRIALEN Product Type Codes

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

### AkathermPlus PE-HD Double-Pipe System

**Format**: `XXYYZZZZ` or `XXYYZZZZ-suffix`

| Segment | Meaning |
|---------|---------|
| XX | Product type code (10=Rohr, 12=Winkel, 30=Abzweig, etc.) |
| YY | Outer pipe diameter code |
| ZZZZ | Inner pipe diameter + variant |
| -B | System B (Distanzstück) variant |
| -GH | ThermoPlus variant (with heating band) |

**Examples:**
- `101611100` = Rohr, 160/110 combination
- `1216451145` = Winkel 45°, 160/110
- `3016161111-B` = Abzweig 45°, 160/110, System B

### FIP Catalog Number Format

`XX.XXX.XX` (e.g., 21.051.01)

| Segment | Meaning |
|---------|---------|
| First 2 digits | Product group |
| Middle 3 digits | Product subgroup |
| Last 2 digits | Variant/version |

---

## 7. Product Categories Reference

### Verschraubungen (Unions) - Critical Distinction

| Article Code | German Name | Description | Connection Type | Commercial Code |
|--------------|-------------|-------------|-----------------|-----------------|
| 21.051.01 | Verschraubung, PVC-U, Klebemuffe | Standard union | Both ends: socket | BIV |
| 21.051.02 | Verschraubung, PVC-U, Klebemuffe, EPDM | Standard union, d=50 only | Both ends: socket | BIV |
| 21.051.032 | Verschraubung, PVC-U, Klebemuffe / Gewindemuffe | Transition union | One end: socket, other: threaded | BIFV |

### BIV Series Reference (Dichtung: EPDM)

| d | R₁ | E | H | L | Z | PN | Gewicht [kg] | VE | LS | Commercial Code | Art.-Nr. |
|---|-----|-----|-----|-----|-----|-----|--------------|-----|-----|----------------|----------|
| 16 | 3/4" | 33 | 41 | 14 | 13 | 16 | 0,030 | 300 | MTS | BIV016E | 72105101016 |
| 20 | 1" | 41 | 45 | 16 | 13 | 16 | 0,040 | 180 | MTS | BIV020E | 72105101020 |
| 25 | 1 1/4" | 50 | 51 | 19 | 13 | 16 | 0,070 | 100 | MTS | BIV025E | 72105101025 |
| 32 | 1 1/2" | 58 | 57 | 22 | 13 | 16 | 0,090 | 70 | MTS | BIV032E | 72105101032 |
| 40 | 2" | 72 | 67 | 26 | 15 | 16 | 0,150 | 40 | MTS | BIV040E | 72105101040 |
| 50 | 2 1/4" | 79 | 79 | 31 | 17 | 16 | 0,180 | 90 | MTS | **BIV050E** | **72105101050** |
| 63 | 2 3/4" | 98 | 98 | 38 | 22 | 16 | 0,330 | 45 | MTS | BIV063E | 72105101063 |
| 75 | 3 1/2" | 123 | 110 | 44 | 22 | 10 | 0,560 | 28 | MTS | BIV075E | 72105101075 |
| 90 | 4" | 135 | 125 | 51 | 23 | 10 | 0,750 | 22 | MTS | BIV090E | 72105101090 |
| 110 | 5" | 165 | 140 | 61 | 23 | 10 | 1,300 | 12 | MTS | BIV110E | 72105101110 |

### BIFV Series Reference (Dichtung: EPDM)

| d | R | R₁ | E | H | L | L1 | Z | PN | Gewicht | Commercial Code | Art.-Nr. |
|---|-----|------|-----|-----|-----|-----|-----|-----|---------|----------------|----------|
| 16 | 3/8" | 3/4" | 33 | 41 | 14 | 11,4 | 15,6 | 16 | 0,030 | BIFV016038E | 72105132016 |
| 20 | 1/2" | 1" | 41 | 45 | 16 | 15 | 14 | 16 | 0,040 | BIFV020012E | 72105132020 |
| 25 | 3/4" | 1 1/4" | 50 | 51 | 19 | 16,3 | 15,7 | 16 | 0,070 | BIFV025034E | 72105132025 |
| 32 | 1" | 1 1/2" | 58 | 57 | 22 | 19,1 | 15,9 | 16 | 0,090 | BIFV0321100E | 72105132032 |
| 40 | 1 1/4" | 2" | 72 | 67 | 26 | 21,4 | 19,6 | 16 | 0,150 | BIFV040114E | 72105132040 |
| 50 | 1 1/2" | 2 1/4" | 79 | 72 | 31 | 21,4 | 19,6 | 16 | 0,180 | **BIFV050112E** | **72105132050** |
| 63 | 2" | 2 3/4" | 98 | 88 | 38 | 25,7 | 24 | 16 | 0,320 | BIFV063200E | 72105132063 |
| 75 | 2 1/2" | 3 1/2" | 123 | 108 | 44 | 30,2 | 10 | 10 | 0,560 | BIFV075212E | 72105132075 |
| 90 | 3" | 4" | 140 | 124 | 51 | 33,3 | 40,6 | 10 | 0,750 | BIFV090300E | 72105132090 |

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

## 8. German Technical Terminology - Complete Glossary

### Product Types (Produkttypen)

| German Term | English | Product Category |
|-------------|---------|------------------|
| Verschraubung | Union/Fitting | Demountable pipe connections |
| Rohr/Rohre | Pipe(s) | Straight pipes |
| Bogen | Bend/Elbow | Direction change (typically 90°) |
| Kurzbogen | Short bend | Compact 90° direction change |
| Winkel | Angle fitting | Direction change (various angles) |
| Abzweig | Branch/Tee | Flow splitting |
| T-Stück | Tee | Three-way connection |
| Reduktion | Reducer | Size transition |
| Muffe | Socket/Coupling | Joining fittings |
| Kupplung | Coupling | Pipe joining |
| Endübergang | End transition | System termination |
| Übergang | Transition | Material/size change |
| Flansch | Flange | Bolted connections |
| Bundbuchse | Stub flange / Collar bush | For flange connections |
| Losflansch | Loose flange / Backing flange | Rotatable flange ring |
| Vorschweißbund | Weld-on collar | For welded flange assemblies |
| Bodenablauf | Floor drain | Drainage entry |
| Revisions-T-Stück | Inspection tee | Access points |
| Sattel | Saddle | Branch connection |
| Reparatursattel | Repair saddle | Pipeline repair |
| Kugelhahn | Ball valve | Shut-off device |
| Druckanbohrarmatur | Tapping fitting | Under-pressure connection |
| Druckanbohrventil | Tapping valve | Under-pressure valve |

### Assembly/Connection Terms

| German Term | English | Context |
|-------------|---------|---------|
| Klebemuffe | Solvent cement socket | Glued connection |
| Gewindemuffe | Threaded socket | Female thread |
| Überwurfmutter | Union nut | Part of union assembly |
| Einlegeteil | Insert piece | Threaded insert for transitions |
| Dichtung | Seal / Gasket | Sealing element |
| O-Ring | O-Ring | Specific seal type |
| Flachdichtung | Flat gasket | For flange sealing |
| Druckschlauchtülle | Hose connector | Hose barb fitting |
| Behälteranschluss | Tank connection | Tank/vessel fitting |
| Wanddurchführung | Wall penetration | Through-wall fitting |
| Spitzende | Spigot | Male plain end |
| Anschlag | Stop | Internal stop in coupler |
| Einstecktiefe | Insertion depth | How far pipe enters fitting |

### Service/Scope Terms

| German Term | English | Context |
|-------------|---------|---------|
| liefern | Supply/Deliver | Scope of work |
| montieren | Install/Assemble | Scope of work |
| liefern und montieren | Supply and install | Full scope |
| sonstige Leistung wie vor | Same specification as previous item | Reference to prior line |
| Stück | Piece | Unit of measure |

### Technical Process Terms

| German Term | English | Context |
|-------------|---------|---------|
| Gewinde | Thread | Screw connection |
| Heizwendelschweißen | Electrofusion welding | PE joining method |
| Schälgerät | Pipe scraper | Surface preparation tool |
| Schweißgerät | Welding machine | Joining equipment |

---

## 9. RFP Request Structure and Parsing

### Typical German RFP Pattern

```
[Date] [Product Name in German], [Material], [Dimension Indicator] [Size]
       [Additional specifications]
       [Connection type / Material variant]
       [Service type: liefern/montieren]
```

### Example Deconstruction

```
01.04.2000    Verschraubung aus PVC-U, da 50
              sonstige Leistung wie vor,
              DN 40, PVC-U 50
              liefern und montieren
```

**Extracted Parameters:**
- Position number: 01.04.2000
- Product Type: Verschraubung (Union/Fitting)
- Material: PVC-U
- Outer Diameter (da): 50mm
- Nominal Diameter (DN): 40mm (confirms d50 is correct)
- "sonstige Leistung wie vor" = specifications carry forward from previous item
- "liefern und montieren" = supply and install (scope indicator, not product spec)

### Common RFP Abbreviations

| RFP Text | Interpretation |
|----------|----------------|
| "da 50" | Outer diameter 50mm |
| "DN 40" | Nominal size 40 |
| "PVC-U 50" | PVC-U material, size 50 |
| "Verschraubung" | Union fitting |
| "liefern und montieren" | Supply and install |
| "sonstige Leistung wie vor" | Same specification as previous item |
| "oder gleichwertig" | Or equivalent - suggests flexibility |

---

## 10. Matching Algorithm Logic

### Step 1: Extract Material

```
Search for: PVC-U, PVC-C, PE-HD, PE, PP, PVDF, ABS
Fallback: Check for descriptive terms (nachchloriert → PVC-C)

MATERIAL → CATALOGUE:
- PVC-U, PVC-C, PP, PVDF → FIP products
- PE-HD, PE 100, PE 80 → FRIALEN products
- PE-HD + "Doppelrohr" or "Rohr-in-Rohr" → AkathermPlus
- PE-HD + "Abfluss" (drainage) → Akatherm PE-HD drainage
```

### Step 2: Extract Dimension

```
PRIORITY ORDER:
1. Look for "d XX" or "da XX" → Use XX directly
2. Look for "DN XX" → Convert using DN-to-d table
3. Look for bare number after material code → Likely d value
4. For double-pipe systems, match BOTH outer/inner dimensions

WHEN BOTH DN AND d GIVEN: Use d for matching
```

### Step 3: Identify Product Type

```
Map German product names to article code families:
- Verschraubung → 21.051.XX
- Bogen/Winkel 90° → 21.000.XX / 21.001.XX
- Winkel 45° → 21.015.XX
- T-Stück → 21.020.XX
- Muffe → 21.030.XX
- Reduktion → 21.035.XX
- Kugelhahn → Typ 447/453/454
```

### Step 4: Identify Connection Type

```
DEFAULT for PVC-U fittings: Klebemuffe (socket)
CHECK FOR: Gewinde (thread), Flansch (flange), Stutzen (spigot)

Union type determination:
- Only "Verschraubung" + socket → BIV (21.051.01)
- "Übergang" or transition to thread → BIFV (21.051.032)
- "Gewindemuffe" or threaded sleeve → BIFV variant
- Metal thread adapter ("Metallanschluss") → Übergangsverschraubung series
```

### Step 5: Check Pressure/SDR Requirements

```
Look for: PN XX, SDR XX, bar ratings
DEFAULT for PE: SDR 11 (if not specified)
DEFAULT for fittings: PN 16
```

### Step 6: Identify Seal Material

```
DEFAULT: EPDM (suffix E)
CHECK FOR: FKM/Viton (suffix F), PTFE

Override if:
- Chemical resistance required → FKM
- Oils/fuels application → FKM
- Universal chemical resistance needed → PTFE
```

### Step 7: Select System Variant (AkathermPlus)

```
DEFAULT: Langmuffe (underground/external)
VARIANTS:
- System B (-B suffix): Building interior (space-saving)
- ThermoPlus (-GH suffix): Frost protection/heating needed

CONTEXT CLUES:
- Underground/external installation → Langmuffe
- Building interior → System B
- Frost protection mentioned → ThermoPlus
```

---

## 11. Common Matching Challenges & Solutions

### Challenge 1: DN vs d Confusion

**Problem:** RFP specifies "DN 40" but catalog uses "d 50"
**Solution:** Apply DN-to-d conversion; DN indicates nominal inner diameter, d is outer diameter

### Challenge 2: Incomplete Specifications

**Problem:** Only product name and size given, no material
**Solution:**
- Check project context (industrial → PE-HD, building → PVC-U or PE-HD)
- Look for temperature/chemical requirements
- Default to PVC-U for general drainage

### Challenge 3: Multiple Valid SKUs

**Problem:** Same product available with different seals (EPDM vs FKM)
**Solution:**
- Present both options with clear differentiation
- EPDM = standard/default (lower cost)
- FKM = chemical/oil applications (higher cost)

### Challenge 4: System Variants (AkathermPlus)

**Problem:** Same dimensions available in System Langmuffe vs System B
**Solution:**
- Langmuffe: Underground/external installation
- System B: Building interior (space-saving)
- Look for installation context clues

### Challenge 5: Union Type Ambiguity

**Problem:** "Verschraubung" could be BIV or BIFV
**Solution:**
- If only socket connections mentioned → BIV
- If thread transition needed → BIFV
- If "Übergang" mentioned → BIFV
- If uncertain → provide both options

### Challenge 6: Thread Standards

**Problem:** Thread type not specified
**Solution:**
- ISO 228 = parallel thread (Zylindrisch) - standard
- ISO 7-1 = tapered thread (Konisch) - specific applications

---

## 12. Example Matching Scenarios

### Scenario A: Standard PVC-U Union

**RFP Input:**
```
Verschraubung aus PVC-U, da 50
DN 40, PVC-U 50
liefern und montieren
```

**Resolution:**
1. Material: PVC-U → FIP catalogue
2. Product: Verschraubung (Union)
3. Size: da 50 = d 50mm (DN 40 confirms)
4. Connection: Not specified → Default to Klebemuffe
5. Seal: Not specified → Default to EPDM

**Match:**
- **Primary:** BIV050E (72105101050) - Simple union, socket/socket, EPDM
- **Alternative:** BIFV050112E (72105132050) - If thread connection needed

### Scenario B: PE Electrofusion Coupler

**RFP Input:**
```
PE-Schweißmuffe d110, SDR 11
```

**Resolution:**
1. Material: PE → FRIALEN catalogue
2. Product: Schweißmuffe (Coupler)
3. Size: d110
4. SDR: 11

**Match:**
- UB SDR 11 d110: Art.-Nr. **612668**

### Scenario C: Double-Pipe System

**RFP Input:**
```
Abzweig 45°, Doppelrohr 160/110, PE-HD
```

**Resolution:**
1. Material: PE-HD + "Doppelrohr" → AkathermPlus catalogue
2. Product: Abzweig 45° (45° branch)
3. Dimensions: 160/110 (outer/inner)
4. System: Not specified → check context

**Match:**
- **Standard:** 3016451110 - Abzweig 45°, 160/110, Langmuffe
- **Alternative:** 3016451110-B - System B variant

---

## 13. Validation Checklist

Before finalizing SKU selection, verify:

- [ ] Material code matches RFP specification
- [ ] Dimension (d) correctly interpreted (not confused with DN)
- [ ] Product type matches request (union type: BIV vs BIFV)
- [ ] Connection type appropriate for application
- [ ] Seal material suitable for medium (water, chemicals, etc.)
- [ ] Pressure rating (PN) meets requirements if specified
- [ ] SDR rating compatible with application
- [ ] System variant matches installation context (for double-pipe)
- [ ] Article number exists in current catalog
- [ ] Stock status checked (MTS = available, MTO = lead time)
- [ ] Thread standard correct if applicable (ISO 228 vs ISO 7-1)

---

## 14. Special Product Notes

### AkathermPlus Double-Pipe Systems

- Used for hazardous wastewater protection
- Always specify BOTH outer and inner pipe dimensions
- Three system variants: Langmuffe, System B, ThermoPlus
- Leakage monitoring options available
- Temperature range: -40°C to +80°C (short-term +100°C)
- Pressure: Up to 0.5 bar (gravity drainage)

### PVC-U Fittings (FIP)

- ISO 228 thread standard for threaded variants
- EPDM standard, FKM on request
- PN16 typical for fittings
- Solvent cement connection standard
- Operating temperature: 0°C to +60°C

### Hydrogen (H2) Ready Products

Products marked with H2 symbol are certified for 100% hydrogen applications up to MOP 10 bar.

**Certifications:**
- DBI Gastechnisches Institut GmbH
- Kiwa Gastec per AR 214

When RFP specifies hydrogen application, filter for H2-certified products only.

### Catalog Reference Codes

| Code | Type | Meaning |
|------|------|---------|
| MTS | Stock Status | Make-to-Stock (typically available) |
| MTO | Stock Status | Make-to-Order (lead time applies) |
| RG | Pricing | Discount group (for pricing tiers) |
| VE | Packaging | Packaging unit quantity |
| LS | Availability | Stock level indicator |

---

## 15. Red Flags / Ambiguity Signals

When these appear, request clarification or provide multiple options:

- DN given without d (conversion may be ambiguous)
- Material not clearly specified
- Connection type missing
- "oder gleichwertig" (or equivalent) - suggests flexibility
- Old date formats or standards references
- Pressure requirements that don't match standard SDR values
- Mixed metric and imperial units
- Hydrogen application mentioned (requires H2-certified products)
- Chemical resistance requirements (may need FKM seal)
- High temperature requirements (may exclude PVC-U)

