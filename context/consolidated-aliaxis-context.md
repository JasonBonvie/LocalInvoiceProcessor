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

### SDR Reference

| SDR | Typical Use | Max Pressure (Water) |
|-----|-------------|---------------------|
| **SDR 11** | Most common (default if unspecified) | 16 bar |
| **SDR 17** | Medium pressure | 10 bar |
| **SDR 17.6** | Medium pressure | 10 bar |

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
