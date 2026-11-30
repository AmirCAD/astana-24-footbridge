# Stage 1 — Design basis

Study project for an engineering portfolio. Not approved construction documentation.

## 1. Design decision

**Baseline: a 24 m simply supported, half-through (pony) Warren truss with verticals, trusses 3.40 m apart and 2.40 m high.** Preliminary sections pass a first screening (highest value 0.70). The first vertical frequency is about 4.0 Hz, so a vibration comfort check is required.

| Item | Revision A value |
| --- | --- |
| Name and use | ASTANA 24, footbridge over an urban road, no vehicle access |
| Span, panels | 24.0 m, 8 × 3.0 m |
| Widths | 3.00 m clear walkway, 3.20 m slab, 3.40 m truss centres, 3.58 m overall |
| Deck | 150 mm reinforced concrete on 3 stringers and 9 cross girders, non-composite |
| Supports | 4 bearings: one fixed, one guided, two free |
| Design working life | 100 years |

### Changes to the starting brief

| Brief | Revision A | Why it matters |
| --- | --- | --- |
| Top chord stability listed generally | Open U-frame system, no top bracing | Verticals must be moment-connected to cross girders. An all-pinned 3D model is a mechanism. |
| Accidental loads named only in general | Added as accidental action | Clearance under the soffit decides whether it applies. |
| Concrete C30/37 | C35/45, air-entrained | De-icing salt and freeze-thaw exposure. |
| Combinations G + Wind, G + Temperature | Pedestrian load added as leading or accompanying | The first list can miss governing cases. |
| S355, thickness limits to be checked | Strength by thickness and product standard, toughness checked at low temperature | Design air temperature is −41 °C. |
| Standards list | Added EN 1991-1-1, 1-5, 1-6, 1-7, 1993-1-10, 1997, 1337, 1090-2 | Self-weight, temperature, execution, impact, toughness, bearings. |

## 2. Codes and standards

Only the rows marked **Read** were checked against the Kazakhstan text for this revision. Other clause numbers come from the parent Eurocode and need checking against the current RK edition and national annex.

| Standard | Used for | Clauses | Check |
| --- | --- | --- | --- |
| [NTP RK 01-02.1-2012](https://new-shop.ksm.kz/media/egfntd/ntdgo/01-02.1-2012.pdf) (to EN 1991-2) | Footbridge loads, groups, ψ factors, dynamics | 6.1–6.4, Table 6.1, A.1.4, Table A.2 | Read |
| [NTP RK 01-01-5.1-2013](https://new-shop.ksm.kz/media/egfntd/ntdgo/01_01_5.1_2013.pdf) (to EN 1991-1-5) | Bridge temperature, bearing movement | 9, Table B.1 | Read |
| [SP RK 2.04-01-2017](https://new-shop.ksm.kz/media/egfntd/ntdgo/%D0%A1%D0%9F_%D0%A0%D0%9A_2.04-01-2017.pdf) | Climate data for Astana | Temperature table | Read |
| [SN RK 3.03-12-2013](https://new-shop.ksm.kz/media/egfntd/ntdgo/3_03_12_2013.pdf) Bridges and culverts | General bridge requirements | 5.2, 6.2 (no numeric footbridge deflection limit found) | Read in part |
| SN RK EN 1990, Annex A2 | Combinations, comfort criteria | 6.4, A2.2.3, A2.4.3 | To check |
| SP RK EN 1991-1-1, -1-6 | Self-weight, execution | -1-1: 5, Annex A; -1-6: 4 | To check |
| SP RK EN 1991-1-3, NTP RK 01-01-3.1 | Snow | 4, 5, national annex | Values second-hand |
| SP RK EN 1991-1-4 and national annex | Wind | 4, 7, 8 | Values second-hand |
| SP RK EN 1991-1-7 | Vehicle impact | 4.3.2 | To check |
| SP RK EN 1992-1-1, 1992-2 | Deck slab, durability, cracking | 4, 6, 7 | To check |
| SP RK EN 1993-1-1, 1993-2 | Members, bridge rules, U-frames | 1-1: 3, 5, 6; part 2: 6.3.4, 7 | To check |
| SP RK EN 1993-1-8 | Bolts, welds, hollow section joints | 3, 4, 7 | To check |
| SP RK EN 1993-1-9, 1993-1-10 | Fatigue screening, toughness | 1-10: 2 | To check |
| SP RK EN 1997-1 | Foundations | 6 | Needs ground data |
| SP RK EN 1998, SP RK 2.03-30-2017 | Seismic screening | Site zoning | Screened out, second-hand |
| EN 1337, EN 1090-2 | Bearings, steel execution | General | To check |
| NTP RK 03-02.1-2012 | Steel bridge practice | Modelling, stability | Not opened |

## 3. Geometry and node coordinates

**Axes: X along the span from the fixed end, Y transverse (positive to the left truss), Z up from the bottom chord axis.** Units are mm. Each truss has 16 joints and 29 members. In the plane model m + r = 29 + 3 = 2j = 32, so it is statically determinate.

*Figure not included in this copy: side elevation with joint labels. Joint coordinates are in the table below; the 3D wireframe is in [the DXF file](../03_ROBOT_ANALYSIS/A24_wireframe_revA.dxf).*

| Joint | X | Z | Left truss node (Y = +1700) | Right truss node (Y = −1700) |
| --- | --- | --- | --- | --- |
| B0 | 0 | 0 | 101 | 201 |
| B1 | 3000 | 0 | 102 | 202 |
| B2 | 6000 | 0 | 103 | 203 |
| B3 | 9000 | 0 | 104 | 204 |
| B4 | 12000 | 0 | 105 | 205 |
| B5 | 15000 | 0 | 106 | 206 |
| B6 | 18000 | 0 | 107 | 207 |
| B7 | 21000 | 0 | 108 | 208 |
| B8 | 24000 | 0 | 109 | 209 |
| T1 | 3000 | 2400 | 121 | 221 |
| T2 | 6000 | 2400 | 122 | 222 |
| T3 | 9000 | 2400 | 123 | 223 |
| T4 | 12000 | 2400 | 124 | 224 |
| T5 | 15000 | 2400 | 125 | 225 |
| T6 | 18000 | 2400 | 126 | 226 |
| T7 | 21000 | 2400 | 127 | 227 |

Stringer nodes sit on the cross girders at X = 0 to 24000 in 3000 steps and Z = 0: nodes 301–309 (Y = +1200), 401–409 (Y = 0), 501–509 (Y = −1200). The model has 59 nodes and 126 bars.

| Level (Z, mm) | Value |
| --- | --- |
| Underside of cross girder (soffit) | −135 |
| Bottom chord and cross girder axis | 0 |
| Top of cross girder and stringer | +135 |
| Top of slab | +285 |
| Walking surface | +325 |
| Top chord axis | +2400 (2.08 m above the walking surface) |

*Figure not included in this copy: typical cross section at a panel point. Its levels are in the table above.*

## 4. Structural system and element schedule

**Load path: slab → stringers → cross girders → bottom chord joints → web members and chords → bearings.** Transverse and longitudinal forces go through the plan bracing in the bottom chord plane. The top chord is held sideways only by the U-frames at X = 3 to 21 m.

| Element | Marks | Count | Total length, m | Preliminary section |
| --- | --- | --- | --- | --- |
| Top chord | TC-L/R-01–06 | 12 | 36.0 | SHS 180×180×8 |
| Bottom chord | BC-L/R-01–08 | 16 | 48.0 | SHS 150×150×8 |
| End diagonals | DG-L/R-01, 08 | 4 | 15.4 | SHS 120×120×8 |
| Inner diagonals | DG-L/R-02–07 | 12 | 46.1 | SHS 100×100×6 |
| Verticals (U-frame posts) | VT-L/R-01–07 | 14 | 33.6 | SHS 120×120×8 |
| Cross girders (4 segments each) | CG-01a–09d | 9 girders | 30.6 | IPE 270 |
| Stringers | ST1/2/3-01–08 | 24 | 72.0 | IPE 160 |
| Plan bracing | LB-01–08 | 8 | 36.3 | SHS 90×90×5 |
| Deck slab | DS | 1 | 24 × 3.20 m | 150 mm reinforced concrete |
| Bearings | A–D | 4 | – | Pot or elastomeric, selected in Stage 4 |
| Parapets | PR | 2 lines | 48 | 1.10 m high with infill |
| Abutments and foundations | AB, FD | 2 | – | Concept only until ground data exist |

Steel in the listed bars is 8.1 t, or 8.9 t with a 10 % joint allowance. Verticals T2, T4 and T6 carry no axial force from deck loads but must stay: they restrain the top chord.

Stairs, ramps and lifts needed for access are outside this study.

## 5. Materials

| Item | Selection | Key values |
| --- | --- | --- |
| Hollow sections | S355J2H, EN 10210, hot finished | f\_y = 355 MPa (t ≤ 16), 345 (16–40); f\_u = 470 MPa |
| Rolled sections and plates | S355J2+N, EN 10025-2 | Same thickness rule |
| Elastic constants | Structural steel | E = 210 000 MPa, G = 81 000 MPa, ν = 0.3, ρ = 7850 kg/m³, α = 12×10⁻⁶ /K |
| Concrete | C35/45, air-entrained, XF4; waterproofed top face | f\_ck = 35 MPa, E\_cm = 34 000 MPa |
| Reinforcement | B500B | f\_yk = 500 MPa |
| Cover | Provisional c\_nom = 45 mm | Check that 150 mm fits two bar meshes and this cover |
| Bolts | Class 8.8 or 10.9, hot-dip galvanised | f\_ub = 800 or 1000 MPa |
| Welds | Matching S355 consumables, low-temperature toughness | β\_w = 0.9 |
| Corrosion protection | Category C4 assumed; galvanising plus paint | Hollow sections sealed or vented to suit the process |

**Partial factors:** γM0 = 1.00, γM1 = 1.10 (bridges), γM2 = 1.25, γC = 1.5, γS = 1.15. Confirm each against the national annex.

**Toughness:** the service temperature is near −45 to −50 °C. Keep J2 grades to t ≤ 20 mm and prove them by EN 1993-1-10. Use NL or NLH grade for welded gussets if that check fails.

## 6. Characteristic actions

**Permanent load is 20.3 kN/m for the whole bridge; the uniform pedestrian load is 12.7 kN/m (4.22 kN/m²).**

| Action | Value | Basis |
| --- | --- | --- |
| G1 + G2 steel, with 10 % for joints | 3.64 kN/m | Preliminary sections |
| G3 slab | 12.00 kN/m | 0.15 × 3.20 × 25 |
| G4 surfacing and waterproofing | 3.20 kN/m | 1.0 kN/m², assumed |
| G5 parapets, G6 services, G7 other | 1.00 + 0.20 + 0.30 kN/m | Assumed |
| Uniform pedestrian q\_fk (L = 24 m) | 2 + 120/(24 + 30) = 4.22 kN/m²; 304 kN total | NTP 01-02.1 cl. 6.1.2 |
| Same, per truss | 6.33 kN/m | Symmetric loading |
| Same, stringers and cross girders | 5.0 kN/m² | Upper limit for short loaded length |
| Concentrated Q\_fwk | 10 kN on 100 × 100 mm | cl. 6.1.3 |
| Horizontal Q\_flk, along the deck | 30.4 kN | cl. 6.2: 10 % of uniform load |
| Service vehicle (gr2) | Not applied | Access barred; stairs or bollards must enforce it |
| Snow on deck | 1.20 kN/m² = 0.8 × 1.5 | Region III value, second-hand |
| Wind velocity pressure | q\_p = 1.69 kN/m² | v\_b = 35 m/s, terrain II, z = 8 m |
| Wind across the bridge | 120 kN (about 5.0 kN/m) | Preliminary areas and coefficients |
| Wind along the bridge | 60 kN | 50 % of transverse, truss bridge |
| Wind vertical | ±131 kN | c\_f,z = ±0.9 |
| Uniform bridge temperature | −44 to +55 °C, from T0 = +10 °C | See note |
| Construction load | 1.0 kN/m² | Assumed |
| Vehicle impact on superstructure | 0 only if clearance ≥ 6.0 m | EN 1991-1-7, to check |
| Seismic | Not applied | Site reported non-seismic |

**Temperature note:** [Table B.1 of NTP 01-01-5.1](https://new-shop.ksm.kz/media/egfntd/ntdgo/01_01_5.1_2013.pdf) gives −41 and +29.5 °C for Astana (0.98 daily values). This basis keeps −41 °C and raises the maximum to the recorded +41.6 °C from SP RK 2.04-01-2017, which is conservative. Steel truss rule: T\_e,min = T\_min − 3, T\_e,max = T\_max + 16 − 3.

**Wind and snow:** region IV (35 m/s, 0.77 kPa) and snow region III (1.5 kPa) are quoted in an [Astana building design file](https://www.gov.kz/uploads/2023/2/16/3c7f2475f3fe9701530ef7bf89242cbb_original.1778971.pdf), which also reports the site as non-seismic. Confirm them in the national annexes.

**Loading rule:** uniform load, concentrated load and service vehicle never act together. Apply the uniform load only on lengths that make the effect worse.

## 7. Preliminary member sections

**All listed members pass a first screening under factored loads; the highest value is 0.70 (top chord, sideways buckling).** These numbers justify the starting sections only. The [Stage 2 calculations](02_manual_calculations.md) supersede them: wind-leading ULS-02 governs, bearing reactions reach 306 kN and bearing B is now free in X.

| Member | Section | A, cm² / i, mm | N\_Ed, kN | N\_Rd, kN | N\_Ed / N\_Rd |
| --- | --- | --- | --- | --- | --- |
| Top chord, in plane (L\_cr 2.70 m) | SHS 180×180×8 | 54.4 / 70.0 | −668 | 1619 | 0.41 |
| Top chord, U-frame (L\_cr 6.29 m) | SHS 180×180×8 | 54.4 / 70.0 | −668 | 957 | 0.70 |
| Bottom chord, tension | SHS 150×150×8 | 44.8 / 57.7 | +627 | 1589 | 0.39 |
| End diagonal (L\_cr 3.84 m) | SHS 120×120×8 | 35.2 / 45.5 | −374 | 671 | 0.56 |
| Inner diagonal, compression | SHS 100×100×6 | 22.2 / 38.2 | −176 | 330 | 0.53 |
| Inner diagonal, tension | SHS 100×100×6 | 22.2 / 38.2 | +273 | 787 | 0.35 |
| Vertical, tension | SHS 120×120×8 | 35.2 / 45.5 | +67 | 1248 | 0.05 |
| Plan bracing end diagonal, wind | SHS 90×90×5 | 16.7 / 34.5 | ±105 | 159 | 0.66 |

| Beam | Section | M\_Ed, kNm | M\_pl,Rd, kNm | M\_Ed / M\_Rd |
| --- | --- | --- | --- | --- |
| Stringer, 3.0 m span | IPE 160 | 18 | 44 | 0.41 |
| Cross girder, 3.4 m span | IPE 270 | 61 | 172 | 0.35 |

**Method:** compression uses buckling curve a (α = 0.21) and γM1 = 1.10; tension and bending use γM0 = 1.00. Truss forces come from a pin-jointed model of one truss under 1.35 G + 1.35 q, with full and partial-length loading. Bracing force comes from 1.5 W.

**U-frame check:** a post and half a cross girder deflect 3.83 mm per kN at top chord level. This gives a support stiffness of 261 kN/m every 3 m and a critical force N\_cr = 2√(c·EI) = 1395 kN. With 30 % more joint flexibility the top chord value rises from 0.70 to 0.77.

**Not yet included:** net sections, joint eccentricity and secondary moments, U-frame forces on posts, wind and temperature combined with axial force, fatigue and hollow-section joint resistance. The joint checks may force wider or thicker walls.

## 8. Support scheme and analysis model

**One bearing is fixed, one is guided and two are free, so the plan supports are statically determinate.**

| Bearing | Joint (node) | Type | UX | UY | UZ |
| --- | --- | --- | --- | --- | --- |
| A | L-B0 (101) | Fixed | held | held | held |
| B | R-B0 (201) | Free | free | free | held |
| C | L-B8 (109) | Guided, free in X | free | held | held |
| D | R-B8 (209) | Free | free | free | held |

All rotations are free. Vertical reaction per bearing is about 122 kN permanent and 76 kN pedestrian, or 267 kN factored. Calculated longitudinal movement from the installation position is +18.6 / −21.3 mm (setting margin 20 K); specify at least ±30 mm. Bearing A alone takes the longitudinal force: 30.4 kN characteristic from pedestrians, up to 106 kN factored with longitudinal wind. Bearing B was freed in X after the Stage 2 plan analysis, which removes a wind couple of ±128 kN.

| Model | Purpose | Joints and members |
| --- | --- | --- |
| M1: plane truss | Check hand calculations | Left truss only, all pins, loads at B0–B8 |
| M2: 3D frame | Design forces, stability, modes | Chords continuous; diagonals pinned; posts rigid to cross girders about X; stringers and plan bracing pinned |
| M3: deck sensitivity | Effect of slab stiffness | M2 plus slab shells, no composite action in design |

In M2 the slab is a load only. End cross girders also serve as jacking points for bearing replacement. Rerun M2 with realistic joint stiffness, eccentricities and top chord imperfections.

## 9. Load combinations and acceptance criteria

**Strength combinations use EN 1990 equation 6.10 with γG = 1.35 (1.00 if favourable), γQ = 1.35 for pedestrians and 1.50 for other actions.** The footbridge ψ factors for gr1 (0.4, 0.4, 0) are confirmed in NTP 01-02.1 Table A.2. Wind (0.3, 0.2, 0) and temperature (0.6, 0.6, 0.5) are Eurocode recommended values to confirm.

| Combination | Factored actions (G always included) |
| --- | --- |
| ULS-01 / 01T / 01W | 1.35 gr1; then add 0.9 T, or 0.45 W |
| ULS-02 wind leading | 1.5 W + 0.54 gr1 |
| ULS-03 temperature leading | 1.5 T + 0.54 gr1 |
| ULS-04 snow | 1.5 S + 0.45 W, no pedestrians |
| ULS-05 local | 1.35 Q\_fwk |
| ULS-06 uplift | 1.00 G + 1.5 W; separate static equilibrium check |
| ACC-01 impact | 1.00 G + F\_impact + 0.4 gr1, only if clearance < 6.0 m |
| STAGE-01 construction | 1.5 construction load + 1.2 W, stage self-weight |
| SLS-01 / 01W characteristic | gr1 + 0.6 T; or gr1 + 0.3 W |
| SLS-02 / 02W / 02T frequent | 0.4 gr1 + 0.5 T; or 0.2 W + 0.5 T; or 0.6 T |
| SLS-03 quasi-permanent | 0.5 T |
| MODAL-01 | Mass from permanent loads; second run with pedestrian mass |

Groups gr1 (uniform load) and gr2 (service vehicle) are alternatives. Wind and temperature are not taken together. Snow with pedestrians depends on the national annex.

| Criterion | Limit in this basis | Status |
| --- | --- | --- |
| Member and joint utilisation | ≤ 1.00 (design target ≤ 0.90) | Code limit; target is a project choice |
| Deflection from pedestrians | ≤ L/400 = 60 mm | Project choice; no RK value confirmed |
| Camber | About the permanent deflection, near 20 mm | Project choice |
| Slab crack width | ≤ 0.30 mm | Confirm in EN 1992-2 annex |
| Comfort check needed if | f\_vertical < 5 Hz, f\_lateral or torsional < 2.5 Hz | EN 1990 A2.4.3, to check |
| Peak acceleration, vertical | ≤ 0.7 m/s² | Same |
| Peak acceleration, lateral | ≤ 0.2 m/s² normal, 0.4 m/s² crowd | Same |

**First screening:** permanent deflection 19.3 mm, pedestrian deflection 12.0 mm (L/2000), first vertical frequency about 4.0 Hz. Walking excites 1–3 Hz (cl. 6.4), and its second harmonic can reach 4 Hz. Plan the acceleration analysis in Stage 3.

## 10. Input data for Excel and Robot

**Two files accompany this document, in the 01\_DESIGN\_BASIS and 03\_ROBOT\_ANALYSIS folders.**

| File | Content |
| --- | --- |
| 01\_DESIGN\_BASIS / A24\_inputs\_revA.xlsx | Inputs, Sections, Nodes, Members, Quantities, Supports, LoadCases, NodalLoads\_2D, Combinations |
| 03\_ROBOT\_ANALYSIS / A24\_wireframe\_revA.dxf | 126 bar lines on 7 layers by member group, with node numbers, in mm |

Inputs, member lengths and quantities are live formulas. LoadCases and Combinations are revision A values and do not update themselves.

| Robot load case | Value to enter |
| --- | --- |
| LC01 self-weight | Automatic, factor 1.10 |
| LC02 superimposed dead | Stringers S1, S3: 5.45 kN/m; S2: 5.80 kN/m |
| LC03 pedestrian | S1, S3: 3.80 kN/m; S2: 5.07 kN/m |
| LC05 horizontal | 0.42 kN/m along X on each stringer |
| LC06 wind, LC07 snow, LC08 temperature | Per chord and stringer values in sheet LoadCases |

Setup order:

1. Import the DXF in mm, or type nodes and bars from the workbook.
2. Assign sections, steel grade and the releases listed in sheet Members.
3. Check that bar local axes put the IPE strong axis in vertical bending.
4. Apply the four supports in global axes.
5. Run M1 first. Under q\_1 alone each support reaction must be 76 kN.
6. Under 10.17 kN/m permanent load per truss each reaction must be 122 kN. Then build M2.

In M2, do not add G1 or G2 as separate loads: self-weight already includes them.

## 11. Open items

Decide before Stage 2:

- [ ] Soffit clearance: 6.0 m (recommended, removes the impact case) or lower with an impact design
- [ ] Crowd loading: keep q\_fk = 4.22 kN/m², or also check load model 4 (5.0 kN/m²) as cl. 6.1.2 allows

Verify against official texts:

- [ ] Current editions in the AGSK-1 list and all national annexes
- [ ] Wind region and v\_b, snow region and shape coefficient, drifting between trusses
- [ ] ψ factors for wind, snow and temperature; equation 6.10 or 6.10a/b
- [ ] Partial factors for bridges, especially γM1
- [ ] Clearance, impact force, deflection limit, comfort criteria and parapet height
- [ ] Seismic zoning of the site
- [ ] Section availability and properties from a supplier catalogue

Needed later:

- [ ] Ground investigation before abutment and foundation design
- [ ] Fatigue screening, including wind-induced vibration of members
- [ ] Erection sequence and temporary stability of unbraced trusses

**Next step, Stage 2:** reactions, joint and section methods for model M1, the member force table, then member checks.
