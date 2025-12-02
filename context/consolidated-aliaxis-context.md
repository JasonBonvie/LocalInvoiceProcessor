# Aliaxis Product Catalogue - Domain Reference

## 1. Material-to-Catalogue Mapping

| Material | Primary Catalogue | Notes |
|----------|-------------------|-------|
| PVC-U | FIP | - |
| PVC-C | FIP | - |
| PP / PP-H | FIP | - |
| PVDF | FIP | - |
| PE-HD / PE 100 | FRIALEN | AkathermPlus for double-pipe |
| PE 80 | FRIALEN | - |

---

## 2. Material Specifications

| Code | Full Name (German) | Temp. Range | Key Applications |
|------|---------------------|-------------|------------------|
| **PVC-U** | Polyvinylchlorid, weichmacherfrei | 0°C to +60°C | Chemical processing, water treatment |
| **PVC-C** | Polyvinylchlorid, nachchloriert | up to 80°C | Higher temp applications |
| **PE-HD / PE 100** | Polyethylen hoher Dichte | -40°C to +60°C | Industrial drainage, gas/water |
| **PE 100-RC** | PE mit erhöhter Rissbeständigkeit | -40°C to +60°C | Trenchless installation |
| **PP-H / PP-R** | Polypropylen | up to 80°C | Chemical processing |
| **PVDF** | Polyvinylidenfluorid | up to 140°C | Extreme chemical resistance |

### Material Recognition in RFP Text
- **Full names**: "Polyvinylchlorid", "Hart-PVC"
- **Abbreviated**: "PVC-U", "PVDF", "PE-HD"
- **Descriptive**: "nachchloriert" (post-chlorinated = PVC-C)

---

## 3. Dimension System

### Critical Dimension Parameters

| Parameter | German Term | Description |
|-----------|-------------|-------------|
| **d** | Außendurchmesser | Outer diameter (mm) - PRIMARY identifier |
| **da** | Außendurchmesser | Outer diameter (same as d) |
| **DN** | Nennweite | Nominal diameter (approximate inner bore) |
| **d1, d2** | - | For reducers: d1 = larger, d2 = smaller |
| **PN** | Nenndruck | Nominal pressure (bar): 6, 10, 16 |
| **SDR** | Standard Dimension Ratio | Diameter-to-wall thickness ratio |

### SDR Reference and PN-to-SDR Mapping (CRITICAL)

**Formula (ISO 4427 / EN 12201):**
```
PN = (20 × σ) / (SDR - 1)
Where σ = design stress = MRS / safety factor
For PE100: σ = 10 MPa / 1.25 = 8 MPa
```

**Complete PN-SDR Reference Table for PE100:**

| PN (bar) | SDR | Series | Wall Thickness | Use Case |
|----------|-----|--------|----------------|----------|
| PN 5 | SDR 33 | S16 | Thinnest | Low pressure drainage |
| PN 6.4 | SDR 26 | S12.5 | Thin | Low pressure |
| PN 8 | SDR 21 | S10 | Medium-thin | Medium-low pressure |
| **PN 10** | **SDR 17** | **S8** | **Medium** | **Standard pressure (MOST RFPs)** |
| PN 10 | SDR 17.6 | S8.3 | Medium | PP-H alternative for PN10 |
| PN 12.5 | SDR 13.6 | S6.3 | Medium-thick | Medium-high pressure |
| **PN 16** | **SDR 11** | **S5** | **Thick** | **High pressure** |
| PN 20 | SDR 9 | S4 | Thicker | Very high pressure |
| PN 25 | SDR 7.4 | S3.2 | Thickest | Maximum pressure |

**⚠️ CRITICAL RULE:**
- **PN 10 → ALWAYS use SDR 17** (NOT SDR 11!)
- **PN 16 → Use SDR 11**
- Lower SDR = thicker wall = higher pressure rating
- SDR 11 for PN10 is WRONG (overkill and more expensive)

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

**Interpretation Rules**:
- RFP states: "DN 40, PVC-U 50" → DN 40 corresponds to d = 50 mm
- RFP states: "da 50" → Outer diameter (d) = 50 mm
- When both DN and d given: **Use d for SKU matching**

---

## 4. Connection Types (Verbindungsarten)

| German Term | English | Description |
|-------------|---------|-------------|
| **Klebemuffe** | Solvent cement socket | Glued connection - standard for PVC-U |
| **Klebestutzen** | Solvent cement spigot | Plain end for insertion |
| **Gewindemuffe** | Threaded socket | Female/internal thread |
| **Gewindestutzen** | Threaded spigot | Male/external thread |
| **Flansch** | Flange | Bolted connection |
| **Schweißmuffe** | Electrofusion socket | Welded (for PE systems) |
| **Heizwendelschweißmuffe** | Electrofusion socket | For PE systems |
| **Stumpfschweißen** | Butt welding | For PE systems |
| **Verschraubung** | Union connection | Threaded assembly |
| **LS Stutzen** | Long spigot | For PE/PP welding |

---

## 4.1 Insert Material Types (Einlegeteil-Materialien)

**CRITICAL: Products with inserts (LS-Stutzen) come in different material variants!**

| Insert Material | Catalogue Term | Search Term |
|-----------------|----------------|-------------|
| PE / PE100 | PE100-LS-Stutzen, PE-LS-Stutzen | "PE-LS-Stutzen", "PE100-LS-Stutzen" |
| PP | PP-LS-Stutzen | "PP-LS-Stutzen" |

### Insert Material Detection from RFP

| RFP Text | Insert Material | Verify in Catalogue |
|----------|-----------------|---------------------|
| "Einlegeteile aus PE zum Stumpfschweißen" | PE | "PE-LS-Stutzen" or "PE100-LS-Stutzen" |
| "PE zum Stumpfschweißen" | PE | "PE-LS-Stutzen" or "PE100-LS-Stutzen" |
| "PE-Einlegeteile" | PE | "PE-LS-Stutzen" or "PE100-LS-Stutzen" |
| "PP-Stutzen" | PP | "PP-LS-Stutzen" |
| "PP zum Schweißen" | PP | "PP-LS-Stutzen" |

### "wie vor" Inheritance Rule for Insert Material

When a product uses "wie vor" reference, the insert material MUST be inherited:
- Parent: "Einlegeteile aus PE zum Stumpfschweißen"
- Child: "wie vor, jedoch DN 32"
- **Result: Child INHERITS "PE" insert material!**

### Multi-Variant Chunk Warning

Many catalogue chunks contain MULTIPLE insert material variants in the same document.
When searching for products with specific insert materials:

1. **Don't take the first SKU you see** - verify it matches the required insert material
2. **Look for "Anschluss:" lines** that match: "PE-LS-Stutzen" vs "PP-LS-Stutzen"
3. **Extract SKU only from the correct section** matching the RFP requirement

---

## 5. Seal/Gasket Materials

| Code | Material | Temperature Range | Applications |
|------|----------|-------------------|--------------|
| **EPDM** | Ethylene Propylene Diene | -40°C to +120°C | Water, weak acids/bases - **DEFAULT** |
| **FKM** | Fluoroelastomer (Viton) | -20°C to +200°C | Oils, fuels, strong acids |
| **PTFE** | Polytetrafluoroethylene | -200°C to +260°C | Universal chemical resistance |

**Default Assumption**: If seal material not specified → EPDM

---

## 6. German Technical Terminology - Product Types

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
| Flansch | Flange | Bolted connections |
| Bundbuchse | Stub flange | For flange connections |
| Losflansch | Loose flange | Rotatable flange ring |
| Kugelhahn | Ball valve | Shut-off device |
| Membranventil | Diaphragm valve | Flow control |
| Absperrklappe | Butterfly valve | Shut-off device |
| Rückschlagventil | Check valve | Backflow prevention |
| Einlegeteil | Insert piece | Threaded insert for transitions |
| Dichtung | Seal / Gasket | Sealing element |

---

## 7. RFP Parsing Notes

### "wie vor" Pattern
- "wie vor" or "Leistung wie vor" = specifications carry forward from previous item
- "jedoch" = BUT with changes (typically only dimensions change)

### Common Abbreviations
| RFP Text | Interpretation |
|----------|----------------|
| "da 50" | Outer diameter 50mm |
| "DN 40" | Nominal size 40 |
| "liefern und montieren" | Supply and install (scope, not product spec) |

---

## 8. Product Selection Rules (CRITICAL)

### 8.1 FRIALONG Size Constraints

**FRIALONG (Langmuffe mit Anschlag) is ONLY available up to d63!**

| Size Range | Product | Notes |
|------------|---------|-------|
| d ≤ 63 | FRIALONG | Available |
| d > 63 | FRIALEN Muffe AM or UB | Use SDR 17 for PN10 |

**Rule:** For electrofusion couplers (Elektromuffe/Schweißmuffe) with d > 63:
- **NEVER** search for FRIALONG
- Search for: "FRIALEN Muffe AM SDR17 d[X]" or "FRIALEN UB SDR17 d[X]"

### 8.2 Connection Type Verification (General Principle)

When matching products with specific connection types, verify the catalogue product DESCRIPTION matches the RFP requirement:

| RFP Requirement | Look for in Catalogue | Reject if |
|-----------------|----------------------|-----------|
| "PE zum Stumpfschweißen" | "PE-LS-Stutzen", "PE100-LS-Stutzen" | "PP-LS-Stutzen" |
| "PP-Anschluss" | "PP-LS-Stutzen" | "PE-LS-Stutzen" |
| "Klebemuffe" | "Klebemuffe", "zum Kleben" | "Schweißmuffe" |
| "Verschraubung" | "Verschraubung" | other types |
| "Festflansch" | "Festflansch", "Flanschanschluss" | "LS-Stutzen" |

**Key Rule:** Read the actual product DESCRIPTION text in the catalogue, don't rely on SKU patterns alone.

### 8.3 Fitting Form Preference (kurz vs. lang)

**Default: Always prefer "kurz" (short) version**

| Product Type | Default | Search Priority |
|--------------|---------|-----------------|
| Reduktion | kurz, zentrisch | RBE17 series |
| Vorschweißbund | kurz | QBE17 series |
| Bogen | kurz | GBE17 series |

**Rule:** Only use "lang" (long) if explicitly requested in RFP or for outdoor applications

### 8.4 Flange Type Differentiation

| RFP Term | Correct Product | DO NOT USE |
|----------|-----------------|------------|
| "Vorschweißbund" | PE Vorschweißbund (welded) | FRIAGRIP Flanschadapter |
| "Flanschverbindung PE" | Vorschweißbund + Losflansch | FRIAGRIP (metal adapter) |
| "Bundbuchse" | Vorschweißbund | FRIAGRIP |

**Key Distinction:**
- **Vorschweißbund** = PE part for butt welding to PE pipes
- **FRIAGRIP Flanschadapter** = Metal grip ring for pipes WITHOUT welding

---

## 9. Application-Based Product Selection

### 9.1 Swimming Pool (Schwimmbad/Freibad/Badewasser)

| Product Type | Preferred Product | Seal Material |
|--------------|-------------------|---------------|
| PVC-U Kugelhahn | **VEE-Easyfit** | EPDM |
| PVC-U Kugelhahn | VKD DualBlock | Only if VEE not available |

**Search Priority for PVC-U ball valves in swimming pool:**
1. "VEE Easyfit PVC-U Klebemuffe EPDM d[X]"
2. "VEE Kugelhahn PVC-U d[X]"
3. Then: "VKD DualBlock PVC-U d[X]"

### 9.2 Chemical Applications (Chemie/Säure/Lauge)

| Product Type | Preferred Product | Seal Material |
|--------------|-------------------|---------------|
| Ball valves | VKD DualBlock | FKM or PTFE |
| Diaphragm valves | DIALOCK | FKM or PTFE |

### 9.3 Application Detection Keywords

| Keywords in RFP | Application | Consequences |
|-----------------|-------------|--------------|
| Schwimmbad, Freibad, Badewasser, Beckenwasser | SWIMMING_POOL | VEE + EPDM |
| Chemie, Säure, Lauge, aggressive Medien | CHEMICAL | VKD + FKM/PTFE |
| Trinkwasser, Hausinstallation | POTABLE_WATER | Certified products |
| Abwasser, Kanal | WASTEWATER | FRIAFIT series |

---

## 10. VKD DualBlock PP-H Variants (CRITICAL for SKU Selection)

### Complete SKU Pattern Reference

VKD DualBlock PP-H ball valves come in MULTIPLE variants based on connection type.
**Choosing the wrong variant results in incorrect SKUs!**

| SKU Pattern | Commercial Code | German Name | Connection Type | When to Use |
|-------------|-----------------|-------------|-----------------|-------------|
| **127447030xxx** | VKDBEM | PE100-LS-Stutzen | PE long spigot | "PE Stumpfschweißen", "Einlegeteile aus PE" |
| 127447031xxx | VKDBEM-F | PE100-LS-Stutzen FKM | PE long spigot + FKM seal | Same + FKM specified |
| 127447070xxx | VKDBM | PP-LS-Stutzen | PP long spigot | "PP Schweißen" |
| 127447071xxx | VKDBM-F | PP-LS-Stutzen FKM | PP long spigot + FKM seal | Same + FKM specified |
| 127447011xxx | VKDFM | Messing Gewinde | Brass thread | "Gewinde", "Messing" |
| 127447080xxx | VKDOM | Festflansch | Fixed flange | "Flansch" |

### ⚠️ NON-EXISTENT PATTERNS (Hallucination Prevention)

**These SKU patterns DO NOT EXIST in the catalogue - NEVER use them:**

| Pattern | Status |
|---------|--------|
| 127447040xxx | ❌ DOES NOT EXIST |
| 127447050xxx | ❌ DOES NOT EXIST |
| 127447060xxx | ❌ DOES NOT EXIST |

### SKU Selection Decision Tree

```
RFP says "Einlegeteile aus PE zum Stumpfschweißen"?
├── YES → Use 127447030xxx (VKDBEM, PE100-LS-Stutzen)
│         With FKM seal? → 127447031xxx
└── NO → RFP says "PP Schweißen" or "PP-LS-Stutzen"?
         ├── YES → Use 127447070xxx (VKDBM, PP-LS-Stutzen)
         │         With FKM seal? → 127447071xxx
         └── NO → RFP says "Gewinde" or "Messing"?
                  ├── YES → Use 127447011xxx (VKDFM)
                  └── NO → RFP says "Flansch"?
                           ├── YES → Use 127447080xxx (VKDOM)
                           └── NO → Default: 127447030xxx (PE is most common)
```

### Chunk Multi-Variant Warning

Catalogue chunk 124 contains ALL VKD PP-H variants in one document!
When searching for VKD products:

1. **Don't take the first SKU you see** - verify it matches the required connection type
2. **Look for section headers** like "27.447.3X.1" (PE100-LS-Stutzen) or "27.447.7X.1" (PP-LS-Stutzen)
3. **Read the "W Anschluss:" line** to confirm the connection type
4. **Extract SKU only from the correct section**

### Complete VKD PP-H with PE100-LS-Stutzen (VKDBEM) Reference

| d (mm) | DN | EPDM Seal SKU | FKM Seal SKU |
|--------|-----|---------------|--------------|
| 20 | 15 | 127447030020 | 127447031020 |
| 25 | 20 | 127447030025 | 127447031025 |
| 32 | 25 | 127447030032 | 127447031032 |
| 40 | 32 | 127447030040 | 127447031040 |
| 50 | 40 | 127447030050 | 127447031050 |
| 63 | 50 | 127447030063 | 127447031063 |
| 75 | 65 | 127447030075 | 127447031075 |
| 90 | 80 | 127447030090 | 127447031090 |
| 110 | 100 | 127447030110 | 127447031110 |
