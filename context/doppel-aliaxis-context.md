# Aliaxis Product Catalog Context for RFP-to-SKU Matching

## 1. Understanding RFP Request Structure

German RFP requests typically follow this pattern:
```
[Date] [Product Name in German], [Material], [Dimension Indicator] [Size]
       [Additional specifications]
       [Connection type / Material variant]
       [Service type: liefern/montieren]
```

### Example Deconstruction:
```
01.04.2000    Verschraubung aus PVC-U, da 50
              sonstige Leistung wie vor,
              DN 40, PVC-U 50
              liefern und montieren
```

**Extracted Parameters:**
- Product Type: Verschraubung (Union/Fitting)
- Material: PVC-U
- Outer Diameter (da): 50mm
- Nominal Diameter (DN): 40mm

---

## 2. German Technical Terminology Mapping

### Product Types (Produkttypen)
| German Term | English | Product Category |
|-------------|---------|------------------|
| Verschraubung | Union/Fitting | Pipe connections |
| Rohr/Rohre | Pipe(s) | Straight pipes |
| Bogen | Bend/Elbow | Direction change |
| Winkel | Angle fitting | Direction change |
| Abzweig | Branch/Tee | Flow splitting |
| Reduktion | Reducer | Size transition |
| Muffe | Socket/Coupling | Joining |
| Endübergang | End transition | System termination |
| Flansch | Flange | Bolted connections |
| Bodenablauf | Floor drain | Drainage entry |
| Revisions-T-Stück | Inspection tee | Access points |

### Connection Types (Verbindungsarten)
| German Term | English | Code Indicator |
|-------------|---------|----------------|
| Klebemuffe | Solvent/cement socket | Standard for PVC-U |
| Gewindemuffe | Threaded socket | "F" suffix in some codes |
| Heizwendelschweißmuffe | Electrofusion socket | For PE systems |
| Stumpfschweißen | Butt welding | For PE systems |

### Materials (Werkstoffe)
| Abbreviation | Full Name | Application |
|--------------|-----------|-------------|
| PVC-U | Unplasticized PVC | Pressure/drainage, chemical resistant |
| PE-HD / PE80 | High-density Polyethylene | Industrial drainage, chemical resistant |
| PP | Polypropylene | High temperature applications |
| PVDF | Polyvinylidene fluoride | Aggressive chemicals |

### Sealing Materials (Dichtungsmaterialien)
| Code | Material | Application |
|------|----------|-------------|
| EPDM | Ethylene Propylene Diene | Standard, water, weak acids/bases |
| FKM | Fluoroelastomer (Viton) | Oils, fuels, aggressive chemicals |
| CR | Chloroprene (Neoprene) | Oils, weathering |

---

## 3. Dimension Terminology

### Critical Dimension Indicators
| Indicator | Meaning | Usage |
|-----------|---------|-------|
| d | Outer diameter (mm) | Primary identifier in catalogs |
| da | Outer diameter (Außendurchmesser) | Same as "d" |
| di | Inner diameter (Innendurchmesser) | For flow calculations |
| DN | Nominal diameter | Approximate inner passage |
| e | Wall thickness (mm) | Pressure rating related |
| L | Total length (mm) | Fitting dimensions |
| PN | Pressure nominal (bar) | Pressure rating |

### Standard Dimension Series (PVC-U)
```
d: 16, 20, 25, 32, 40, 50, 63, 75, 90, 110, 125, 160, 200, 225, 250, 315
```

### Standard Dimension Series (PE-HD Double-Pipe Systems)
**Outer/Inner Pipe Combinations:**
```
System Langmuffe: 160/110, 200/125, 250/160, 315/200
System B:         110/56, 110/63, 125/75, 160/90, 160/110, 200/125, 250/160, 315/200
```

---

## 4. Article Number (SKU) Structure Patterns

### PVC-U Fittings (FIP Brand)
**Pattern:** `721051XXYYZZ`

| Segment | Position | Meaning |
|---------|----------|---------|
| 72105 | 1-5 | Product family prefix |
| 1 | 6 | Sub-category (01=socket, 13=socket/thread) |
| XX | 7-8 | Seal type (01=EPDM, 20=FKM) |
| YY | 9-10 | Dimension code |
| ZZ | 11-12 | Variant |

**Examples:**
- `72105101050` = Verschraubung, Klebemuffe, EPDM, d50
- `72105132050` = Verschraubung, Klebemuffe/Gewindemuffe, EPDM, d50
- `72105201050` = Verschraubung, Klebemuffe, FKM, d50

### PE-HD Double-Pipe System (AkathermPlus)
**Pattern:** `XXYYZZZZ` or `XXYYZZZZ-suffix`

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

---

## 5. Product Catalog Structure (FIP/Aliaxis)

### Catalog Number Format
`XX.XXX.XX` (e.g., 21.051.01)

| Segment | Meaning |
|---------|---------|
| First 2 digits | Product group |
| Middle 3 digits | Product subgroup |
| Last 2 digits | Variant/version |

### Product Table Column Meanings
| Column | German | Meaning |
|--------|--------|---------|
| d | Durchmesser | Diameter (mm) |
| R / R₁ | - | Thread size or radius |
| E | Einbautiefe | Installation depth |
| H | Höhe | Height |
| L | Länge | Length |
| Z | - | Additional dimension |
| PN | Nenndruck | Nominal pressure |
| Gewicht | Gewicht | Weight (kg) |
| VE | Verpackungseinheit | Packaging unit |
| LS | Lagerstufe | Stock level |
| RG | Rabattgruppe | Discount group |
| Art.-Nr. | Artikelnummer | Article/SKU number |
| Commercial Code | Handelscode | Alternative product code |

---

## 6. Matching Algorithm Logic

### Step 1: Extract Key Parameters from RFP
```
1. Product type (Verschraubung, Rohr, Bogen, etc.)
2. Material (PVC-U, PE-HD, PP, etc.)
3. Dimension (d, da, DN values)
4. Connection type (Klebemuffe, Gewindemuffe, etc.)
5. Sealing material if specified (EPDM, FKM)
6. Special requirements (pressure rating, temperature, etc.)
```

### Step 2: Determine Product Family
```
IF material = "PVC-U" AND product_type = "Verschraubung":
    → Search in catalog 21.051.xx series
    
IF material = "PE-HD" AND context includes "Doppelrohr" or "Rohr-in-Rohr":
    → Search in AkathermPlus catalog
    
IF material = "PE-HD" AND context includes "Abfluss" (drainage):
    → Search in Akatherm PE-HD drainage catalog
```

### Step 3: Match Dimensions
```
PRIORITY ORDER:
1. Match exact "d" (outer diameter) value
2. If "DN" given without "d", use DN-to-d conversion table
3. For double-pipe systems, match both outer/inner dimensions

DN-to-d APPROXIMATE MAPPING (PVC-U):
DN 15 → d 20
DN 20 → d 25
DN 25 → d 32
DN 32 → d 40
DN 40 → d 50
DN 50 → d 63
DN 65 → d 75
DN 80 → d 90
DN 100 → d 110
DN 125 → d 140
DN 150 → d 160
```

### Step 4: Select Variant
```
DEFAULT ASSUMPTIONS (if not specified):
- Sealing: EPDM (standard applications)
- Connection: Klebemuffe for PVC-U
- System: Langmuffe for PE-HD double-pipe

OVERRIDE IF:
- Chemical resistance required → FKM sealing
- Thread connection mentioned → Gewindemuffe variant
- Building installation context → System B
- Frost protection/heating needed → ThermoPlus (-GH)
```

---

## 7. Common Matching Challenges & Solutions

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

---

## 8. Quality Verification Checklist

Before confirming SKU match, verify:

□ Material matches RFP specification
□ Dimension (d) matches or correctly converted from DN
□ Connection type appropriate for application
□ Sealing material suitable for medium (water, chemicals, etc.)
□ Pressure rating (PN) meets requirements if specified
□ System variant matches installation context
□ Article number exists in current catalog

---

## 9. Example Matching Walkthrough

**RFP Input:**
```
Verschraubung aus PVC-U, da 50
DN 40, PVC-U 50
liefern und montieren
```

**Extraction:**
- Product: Verschraubung (Union)
- Material: PVC-U
- Outer diameter: 50mm (da 50)
- DN reference: 40 (confirms d50 is correct)

**Catalog Search:**
- Product family: 21.051.xx (PVC-U Verschraubungen)
- Sub-type: 21.051.01 (Klebemuffe, standard) OR 21.051.032 (Klebemuffe/Gewindemuffe)

**Dimension Match:**
- Find row where d = 50

**SKU Candidates:**
1. `72105101050` - BIV050E - Verschraubung, Klebemuffe, EPDM, d50
2. `72105132050` - BIFV050112E - Verschraubung, Klebemuffe/Gewindemuffe, EPDM, d50

**Recommendation:**
- Primary: `72105101050` (standard Klebemuffe)
- Alternative: `72105132050` (if thread connection needed)

---

## 10. Product-Specific Context Notes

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
