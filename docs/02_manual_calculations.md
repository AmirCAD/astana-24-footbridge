# Stage 2 — Manual calculations

**Updated by Stage 3.** The [Stage 3 Robot analysis](03_robot_analysis.md) revises some values below: top chord ratio 0.80 → 0.83 (soft joints 0.91), post moment 39.9 → 41.2 kNm (ratio 0.83 → 0.85, soft joints 0.95), bottom chord design tension 876 → 884 kN, and plan bracing ratio 0.67 → 0.71. The tables here keep the hand-calculation values.

## 1. Results

**All Stage 1 sections still pass, but wind-leading ULS-02, not pedestrian-leading ULS-01, governs the chords and end diagonals.** The highest ratio is 0.83 (U-frame posts). Study calculations, 30 November 2026.

| Member | Stage 1 N\_Ed, kN | Stage 2 N\_Ed, kN | Governing | Section | Ratio |
| --- | --- | --- | --- | --- | --- |
| Top chord TC-03 | −668 | −764 | ULS-02 | SHS 180×180×8 | 0.80 |
| Bottom chord BC-03, BC-04 | +627 | +876 | ULS-02 with plan wind | SHS 150×150×8 | 0.68 (net) |
| End diagonal DG-01 | −374 | −428 | ULS-02 | SHS 120×120×8 | 0.64 |
| Inner diagonal, compression DG-03 | −176 | −184 | ULS-02 | SHS 100×100×6 | 0.56 |
| Inner diagonal, tension DG-02 | +273 | +306 | ULS-02 | SHS 100×100×6 | 0.39 |
| Vertical VT-01, VT-03 | +67 | +76 | ULS-02 | SHS 120×120×8 | 0.06 axial |
| U-frame post bending | – | 39.9 kNm | ULS-02 | SHS 120×120×8 | 0.83 |
| Plan bracing | ±105 | ±106 | 1.5 W + longitudinal force | SHS 90×90×5 | 0.67 |
| Vertical reaction per bearing | 267 | 306 | ULS-02 | – | – |

Three findings change later stages:

1. Vertical wind, wind overturning and their eccentricity add 5.55 kN/m to one truss.
2. Bearing B is now free in X, which removes a ±128 kN wind couple. Bearing A takes all longitudinal force, up to 106 kN factored.
3. DG-04 and DG-05 can reverse into 7 kN compression under partial-length pedestrian loading.

Signs: + tension, − compression. Members are named for the left half; the right half mirrors it.

## 2. Loads on one truss

**Each truss takes half the deck load as equal joint loads P at B1–B7 and P/2 at B0 and B8.**

```math
g_k = \frac{20.34}{2} = 10.17\ \text{kN/m} \qquad q_k = \frac{4.22 \times 3.0}{2} = 6.33\ \text{kN/m} \qquad P = w \cdot a
```

Snow is 1.92 kN/m per truss. Transverse wind is F\_y = 119.9 kN with an overturning moment of 113.3 kNm about bottom chord level. Vertical wind is F\_z = ±131.0 kN.

```math
w_v = \underbrace{\frac{F_z}{2L}}_{2.73} + \underbrace{\frac{M_y}{B L}}_{1.39} + \underbrace{\frac{F_z (b/4)}{B L}}_{1.44} = 5.55\ \text{kN/m}
```

| Case | Factors g / q / wind / snow | w, kN/m | P, kN |
| --- | --- | --- | --- |
| Permanent G | 1 / 0 / 0 / 0 | 10.17 | 30.51 |
| Pedestrian Q | 0 / 1 / 0 / 0 | 6.33 | 19.00 |
| ULS-01 | 1.35 / 1.35 / 0 / 0 | 22.28 | 66.84 |
| ULS-01W | 1.35 / 1.35 / 0.45 / 0 | 24.78 | 74.33 |
| **ULS-02** | 1.35 / 0.54 / 1.5 / 0 | **25.48** | **76.44** |
| ULS-04 | 1.35 / 0 / 0.45 / 1.5 | 19.11 | 57.32 |
| ULS-06 uplift | 1.00 / 0 / −1.5 / 0 | 1.84 | 5.52 |
| Crowd check, 5.0 kN/m² with ULS-01W | 1.35 / 1.60 / 0.45 / 0 | 26.35 | 79.06 |

Adding all three wind terms at once is deliberately conservative; confirm the vertical force and its eccentricity in EN 1991-1-4. The crowd case raises top chord force by only 3.4 % over ULS-02 (791 against 764 kN), so it does not change any section.

## 3. Reactions, shear force and bending moment

**For one truss as an equivalent simply supported beam, pedestrian load gives R = 76 kN and M = 456 kNm; ULS-02 gives 306 kN and 1834 kNm.**

![Load scheme, ULS-02](../07_VISUALIZATION/A24_load_scheme_ULS02.svg)

![Shear force and bending moment](../07_VISUALIZATION/A24_shear_moment.svg)

```math
\sum M_B = 0:\; R_A = \frac{wL}{2} \qquad V(x) = w\left(\frac{L}{2} - x\right) \qquad M(x) = \frac{w\,x\,(L-x)}{2} \qquad M_{max} = \frac{wL^2}{8}
```

These diagrams describe the whole truss. With loads at joints, the real shear is stepped and constant in each panel: 3.5P, 2.5P, 1.5P and 0.5P. The support joint load P/2 goes straight into the bearing, so the truss itself sees R − P/2 = 3.5P.

## 4. Method of joints, checked by sections

**Every force is a fixed multiple of the joint load P, so one hand solution serves all uniform load cases.** Geometry: diagonal length 3.842 m, sin θ = 2.4/3.842 = 0.6247, cos θ = 0.7809. Start from the 3.5P net support force at B0 and assume every unknown member is in tension.

| Joint | Equation | Result |
| --- | --- | --- |
| B0 | ΣFy: DG01 sin θ + 3.5P = 0 | DG01 = −5.603P |
| B0 | ΣFx: BC01 + DG01 cos θ = 0 | BC01 = +4.375P |
| B1 | ΣFx; ΣFy: VT01 − P = 0 | BC02 = +4.375P; VT01 = +P |
| T1 | ΣFy: (DG01 + DG02) sin θ + VT01 = 0 | DG02 = +4.002P |
| T1 | ΣFx: TC01 = cos θ (DG01 − DG02) | TC01 = −7.500P |
| T2 | ΣFy; ΣFx | VT02 = 0; TC02 = −7.500P |
| B2 | ΣFy: (DG02 + DG03) sin θ + VT02 = P | DG03 = −2.401P |
| B2 | ΣFx: BC03 = BC02 + cos θ (DG02 − DG03) | BC03 = +9.375P |
| B3 | ΣFx; ΣFy | BC04 = +9.375P; VT03 = +P |
| T3 | ΣFy: (DG03 + DG04) sin θ + VT03 = 0 | DG04 = +0.800P |
| T3 | ΣFx: TC03 = TC02 + cos θ (DG03 − DG04) | TC03 = −10.000P |
| T4 | ΣFy | VT04 = 0 |
| B4 check | 2 × DG04 sin θ − P = 0 | Satisfied exactly |

**Method of sections.** Cut through a panel and take moments where the other two cut members meet.

```math
TC_{03}:\; \sum M_{B4}=0 \Rightarrow N = -\frac{3.5P(12) - P(9+6+3)}{2.4} = -10P
```

```math
BC_{03}:\; \sum M_{T3}=0 \Rightarrow N = +\frac{3.5P(9) - P(6+3)}{2.4} = +9.375P
```

```math
DG_{03}:\; \sum F_y=0 \Rightarrow N \sin\theta = -(3.5P - 2P) \Rightarrow N = -2.401P
```

Both methods agree for all chords and diagonals.

## 5. Member forces

**Under ULS-02 the middle top chord carries 764 kN compression and the end diagonals 428 kN.** Axial forces below are in kN, from vertical loads only.

![Axial forces, ULS-02](../07_VISUALIZATION/A24_axial_forces_ULS02.svg)

| Members (left half) | N / P | G | Q | ULS-01 | ULS-02 | Action |
| --- | --- | --- | --- | --- | --- | --- |
| TC-01, TC-02 | −7.500 | −228.8 | −142.5 | −501.3 | −573.3 | Compression |
| TC-03 | −10.000 | −305.1 | −190.0 | −668.4 | −764.4 | Compression |
| BC-01, BC-02 | +4.375 | 133.5 | 83.1 | 292.4 | 334.4 | Tension |
| BC-03, BC-04 | +9.375 | 286.0 | 178.1 | 626.6 | 716.6 | Tension |
| DG-01 | −5.603 | −170.9 | −106.5 | −374.5 | −428.3 | Compression |
| DG-02 | +4.002 | 122.1 | 76.0 | 267.5 | 305.9 | Tension |
| DG-03 | −2.401 | −73.3 | −45.6 | −160.5 | −183.5 | Compression |
| DG-04 | +0.800 | 24.4 | 15.2 | 53.5 | 61.2 | Tension |
| VT-01, VT-03 | +1.000 | 30.5 | 19.0 | 66.8 | 76.4 | Tension |
| VT-02, VT-04 | 0 | 0 | 0 | 0 | 0 | Brace the top chord |

## 6. Partial-length pedestrian loading

**Loading only the adverse length raises the central diagonal force from 53.5 to 85.7 kN and also produces a small reversal.** The influence line of shear in panel k has ordinates −j/8 left of the panel and 1 − j/8 to the right. It crosses zero at x₀.

```math
x_0 = a(k-1) + \frac{a(k-1)}{7} \qquad q_{fk} = 2 + \frac{120}{L_{loaded} + 30} \le 5.0\ \text{kN/m}^2
```

| Panel (member) | x₀, m | Loaded length +, m | q on one truss, kN/m | N with that length, kN | Opposite pattern, kN |
| --- | --- | --- | --- | --- | --- |
| 1 (DG-01) | 0 | 24.00 | 6.33 | −374.5 | −170.9 |
| 2 (DG-02) | 3.43 | 20.57 | 6.56 | +274.2 | +118.6 |
| 3 (DG-03) | 6.86 | 17.14 | 6.82 | −177.8 | −59.4 |
| 4 (DG-04) | 10.29 | 13.71 | 7.12 | +85.7 | **−6.7** |

Column 5 uses 1.35 G + 1.35 q. Column 6 loads the other part of the span with permanent load taken as favourable (1.00 G). The loaded length for column 6 is x₀.

For VT-01 and VT-03 the loaded length is 6 m, so q = 5.0 kN/m² and N = 71.6 kN. ULS-02 (76.4 kN) still governs. DG-04 and DG-05 need a compression and slenderness check; 6.7 kN against 330 kN capacity is negligible.

## 7. Wind and longitudinal force on the plan truss

**With only bearing A holding X, the plan truss is statically determinate and the largest bracing force is 106 kN factored.** The bottom chords are the flanges (3.4 m apart), cross girders are posts, with one diagonal per panel. A holds X and Y, C holds Y.

**Transverse wind**, w\_h = 119.9 / 24 = 4.99 kN/m, solved by sections:

```math
V_i = \frac{F_y}{2} - w_h a (i - 0.5) \qquad N_{diag} = \mp\frac{V_i}{\sin\alpha} \qquad N_{chord} = \pm\frac{M(x_c)}{B},\; M(x) = \frac{w_h x (L-x)}{2}
```

**Longitudinal force H**, half on each bottom chord, enters at A only. It acts 1.7 m off that bearing, so A and C carry a small Y couple:

```math
R_{Y} = \pm\frac{H B/2}{L} \qquad N_{diag} = \pm\frac{H B/2}{L \sin\alpha} = \pm 0.094H
```

```math
N_{L,i} = H\left(1 - \frac{x_L}{2L} - \frac{i-0.5}{2n}\right) \qquad N_{R,i} = H\left(\frac{x_R}{2L} - \frac{i-0.5}{2n}\right)
```

Here x\_L = i·a and x\_R = (i−1)·a in odd panels; the two swap in even panels. n = 8.

Wind forces are characteristic, in kN, for wind toward +Y (reverse the signs for −Y). The last two columns are chord forces per unit H.

| Panel | Wind: left chord | Wind: right chord | Wind: diagonal | Per H: left chord | Per H: right chord |
| --- | --- | --- | --- | --- | --- |
| 1 | +46.3 | 0 | −69.9 | 0.906 | −0.031 |
| 2 | +46.3 | −79.3 | +50.0 | 0.844 | +0.031 |
| 3 | +99.2 | −79.3 | −30.0 | 0.656 | −0.031 |
| 4 | +99.2 | −105.8 | +10.0 | 0.594 | +0.031 |
| 5 | +99.2 | −105.8 | +10.0 | 0.406 | −0.031 |
| 6 | +99.2 | −79.3 | −30.0 | 0.344 | +0.031 |
| 7 | +46.3 | −79.3 | +50.0 | 0.156 | −0.031 |
| 8 | +46.3 | 0 | −69.9 | 0.094 | +0.031 |

| Governing effect | Calculation | Force |
| --- | --- | --- |
| Bottom chord tension, left panel 3, ULS-02 | 716.6 + 1.5 × 99.2 + 0.656 × 16.4 | **+876 kN** |
| Bottom chord compression, uplift, right panel 4 | 51.8 − 1.5 × 105.8 | **−107 kN** |
| End bracing diagonal | 1.5 × 69.9 + 0.094 × 16.4 | **±106 kN** |
| BC-01 with longitudinal wind, H = 106.3 kN | 334.4 + 0.906 × 106.3 | +431 kN, does not govern |
| BC-01 uplift with longitudinal wind, H = 89.9 kN | 24.2 − 0.906 × 89.9 | −57 kN, does not govern |

The 16.4 kN is the pedestrian longitudinal force in ULS-02 (0.54 × 30.4).

**Why B was freed:** with A and B both holding X, transverse wind produced an 85 kN characteristic couple (±128 kN factored) and 129 kN in the bracing.

## 8. Member selection and buckling checks

**The preliminary sections are confirmed for member resistance; lighter alternatives fail or leave too little margin for the joint checks.** Buckling curve a (hot finished), α = 0.21, γM1 = 1.10, λ₁ = 76.4. All sections are class 1 in compression (largest c/t = 19.5, limit 26.8).

```math
\bar\lambda = \frac{L_{cr}/i}{\lambda_1} \qquad \Phi = 0.5\,[1 + \alpha(\bar\lambda - 0.2) + \bar\lambda^2] \qquad \chi = \frac{1}{\Phi + \sqrt{\Phi^2 - \bar\lambda^2}} \qquad N_{b,Rd} = \frac{\chi A f_y}{\gamma_{M1}}
```

**Worked example, end diagonal DG-01, SHS 120×120×8:** L\_cr = 3842 mm, i = 45.5 mm, λ̄ = 3842 / (45.5 × 76.4) = 1.106, Φ = 1.207, χ = 0.592. N\_b,Rd = 0.592 × 3515 × 355 / 1.10 = 671 kN. Ratio 428 / 671 = **0.64**.

| Check | L\_cr, m | λ̄ | χ | N\_Ed, kN | N\_Rd, kN | Ratio |
| --- | --- | --- | --- | --- | --- | --- |
| Top chord, in plane | 2.70 | 0.505 | 0.923 | 764 | 1618 | 0.47 |
| Top chord, out of plane (U-frame) | 6.29 | 1.176 | 0.545 | 764 | 957 | 0.80 |
| End diagonal | 3.84 | 1.106 | 0.592 | 428 | 671 | 0.64 |
| Inner diagonal, compression | 3.84 | 1.317 | 0.461 | 184 | 330 | 0.56 |
| Plan bracing | 4.53 | 1.718 | 0.294 | 106 | 159 | 0.67 |
| Bottom chord, uplift compression | 3.00 | 0.680 | 0.857 | 107 | 1237 | 0.09 |
| Bottom chord, gross tension | – | – | – | 876 | 1589 | 0.55 |
| Bottom chord, net section at splice | – | – | – | 876 | 1287 | 0.68 |
| Inner diagonal, tension | – | – | – | 306 | 787 | 0.39 |
| Vertical, tension | – | – | – | 76 | 1248 | 0.06 |

The net section assumes A\_net / A = 0.85 and N\_u,Rd = 0.9 A\_net f\_u / γM2. A welded joint without holes does not need this reduction.

| Member | Section tried | Ratio | Decision |
| --- | --- | --- | --- |
| Top chord | SHS 150×150×8 | 1.04 | Fails |
| Top chord | SHS 150×150×10 | 0.93 | Above 0.90 target, and heavier than SHS 180 |
| Top chord | SHS 180×180×8 | 0.80 | Selected |
| End diagonal | SHS 100×100×6 | 1.30 | Fails |
| End diagonal | SHS 120×120×6 | 0.81 | Adequate; possible saving after joint design |
| End diagonal | SHS 120×120×8 | 0.64 | Selected |
| Inner diagonal | SHS 80×80×6 | 1.07 | Fails |
| Inner diagonal | SHS 100×100×6 | 0.56 | Selected |
| Bottom chord | SHS 120×120×8 | 0.87 (net) | Adequate; little reserve for joints and wind bending |
| Bottom chord | SHS 150×150×8 | 0.68 (net) | Selected |

With 30 % extra joint flexibility the top chord ratio is 0.88. With the 5.0 kN/m² crowd load as well it reaches about 0.91, so measure joint stiffness carefully in Stage 3.

## 9. U-frame posts and cross girders

**Each post must transfer about 40 kNm into its cross girder; this joint is the critical one for Stage 4 (connection C04).**

```math
\delta = \frac{h^3}{3EI_v} + \frac{h^2 B}{2EI_q} = 3.83\ \text{mm/kN} \qquad c = \frac{1}{\delta a} \qquad N_{cr} = 2\sqrt{cEI} = 1395\ \text{kN}
```

```math
F_U = \frac{N_{Ed}}{100} + \frac{F_w}{1 - N_{Ed}/N_{cr}} = 7.64 + 2.21 \times 4.05 = 16.6\ \text{kN} \qquad M = F_U h = 39.9\ \text{kNm}
```

| Element | Effect | Resistance | Ratio |
| --- | --- | --- | --- |
| Post SHS 120×120×8, bending + 76 kN axial | 39.9 kNm | 52.0 kNm plastic | 0.83 |
| Cross girder IPE 270, deck + frame moment | 60.9 + 39.9 kNm | 171.8 kNm | 0.59 |
| Alternative post SHS 120×120×6 | 39.9 kNm | 40.7 kNm | 0.98, rejected |

N\_Ed/100 is used as a cautious imperfection force. Check it against the U-frame rule in EN 1993-2 clause 6.3.4, and replace the linear interaction with the member interaction formulae of EN 1993-1-1 clause 6.3.3. The cross girder moments are added directly although their worst cases differ, which is also cautious.

## 10. Deflection and frequency

**Midspan deflection is 19.3 mm from permanent load and 12.0 mm from pedestrians, well inside the 60 mm limit.** The unit load method applies 1 kN at B4 and sums every member.

```math
\delta = \sum \frac{N\,n\,L}{EA}
```

| Members (quantity) | L, m | A, cm² | N\_G, kN | n | δ\_G, mm | δ\_Q, mm |
| --- | --- | --- | --- | --- | --- | --- |
| TC-01, 02 and mirror (4) | 3.000 | 54.35 | −228.8 | −1.250 | 3.01 | 1.87 |
| TC-03 and mirror (2) | 3.000 | 54.35 | −305.1 | −2.500 | 4.01 | 2.50 |
| BC-01, 02 and mirror (4) | 3.000 | 44.75 | 133.5 | +0.625 | 1.07 | 0.66 |
| BC-03, 04 and mirror (4) | 3.000 | 44.75 | 286.0 | +1.875 | 6.85 | 4.26 |
| DG-01 and mirror (2) | 3.842 | 35.15 | −170.9 | −0.800 | 1.42 | 0.89 |
| DG-02 and mirror (2) | 3.842 | 22.17 | 122.1 | +0.800 | 1.61 | 1.00 |
| DG-03 and mirror (2) | 3.842 | 22.17 | −73.3 | −0.800 | 0.97 | 0.60 |
| DG-04 and mirror (2) | 3.842 | 22.17 | 24.4 | +0.800 | 0.32 | 0.20 |
| All verticals (7) | 2.400 | 35.15 | – | 0 | 0 | 0 |
| **Total, 29 members** |  |  |  |  | **19.26** | **11.99** |

Each row includes all the members named. Chords give 14.9 mm of the permanent value; diagonals add 4.3 mm. The equivalent beam formula gives 14.8 mm, so it underestimates the truss by 23 %.

| Serviceability item | Value | Limit |
| --- | --- | --- |
| Pedestrian deflection | 12.0 mm (L/2000) | 60 mm |
| Pedestrian + 0.3 wind | 15.1 mm | 60 mm |
| Camber to specify | about 20 mm | – |
| f₁ estimate, 17.8/√δ\_G | 4.06 Hz | Comfort check needed below 5 Hz |
| f₁ with 0.7 kN/m² of people | 3.86 Hz | Same |

These frequencies are estimates. Both lie inside the 3.2–4.8 Hz range of the second walking harmonic, so Stage 3 must compute modes and accelerations.

## 11. Bearing reactions

**Bearing A takes up to 106 kN longitudinally; the largest factored vertical reaction is 306 kN and no bearing lifts.**

| Characteristic, kN | A (holds X, Y, Z) | B (holds Z) | C (holds Y, Z) | D (holds Z) |
| --- | --- | --- | --- | --- |
| Permanent, vertical | 122.0 | 122.0 | 122.0 | 122.0 |
| Pedestrian, vertical | 76.0 | 76.0 | 76.0 | 76.0 |
| Snow, vertical | 23.0 | 23.0 | 23.0 | 23.0 |
| Wind vertical, loaded side | ±66.6 | ±66.6 | ±66.6 | ±66.6 |
| Transverse wind, Y | 59.9 | 0 | 59.9 | 0 |
| Pedestrian longitudinal, X | 30.4 | 0 | 0 | 0 |
| Pedestrian longitudinal, Y couple | +2.2 | 0 | −2.2 | 0 |
| Longitudinal wind, X | 59.9 | 0 | 0 | 0 |

| Factored, kN | Value | Combination |
| --- | --- | --- |
| Vertical maximum, any bearing | 306 | ULS-02 |
| Vertical minimum, any bearing | +22 | ULS-06 |
| Static equilibrium, 0.95 G − 1.5 W | +16 | Uplift check |
| X at A, largest | 106 | 1.5 longitudinal wind + 0.54 pedestrian; Y at A and C then 7.5 |
| Y at A and C, largest | 91 | ULS-02 transverse wind; X at A then 16 |

Bearing B must slide in both directions. Transverse thermal movement across 3.4 m is about 3 mm; longitudinal movement at C and D is +18.6 / −21.3 mm.

## 12. Robot comparison and open items

**Enter Robot results for model M1 next to these hand values; the target difference is within 5 %.**

| Quantity (M1) | Hand | Robot | Difference |
| --- | --- | --- | --- |
| Support reaction, pedestrian load, kN | 76.0 |  |  |
| Support reaction, permanent load, kN | 122.0 |  |  |
| TC-03, ULS-02, kN | −764.4 |  |  |
| BC-04, ULS-02 vertical only, kN | +716.6 |  |  |
| DG-01, ULS-02, kN | −428.3 |  |  |
| DG-02, ULS-02, kN | +305.9 |  |  |
| VT-01, ULS-02, kN | +76.4 |  |  |
| Midspan deflection, permanent, mm | 19.26 |  |  |
| Midspan deflection, pedestrian, mm | 11.99 |  |  |
| First vertical frequency, Hz (estimate) | 4.06 |  |  |

**How the numbers were checked:** a separate stiffness-method solver reproduces all truss forces, partial-load forces and the plan truss under wind and longitudinal force. Deflections agree within 0.002 mm. This confirms the arithmetic, not the load assumptions or code rules.

**Files:** 02\_MANUAL\_CALCULATIONS / A24\_stage2\_revA.xlsx (live formulas) and three SVG diagrams in 07\_VISUALIZATION.

Open items:

- [ ] Stage 4: design bearing A for 106 kN longitudinal and let B slide in both directions
- [ ] Confirm soffit clearance; the crowd load check does not change any section
- [ ] Verify the simultaneous wind components and ψ factors in EN 1991-1-4 and EN 1990
- [ ] Verify U-frame force (EN 1993-2) and member interaction (EN 1993-1-1 cl. 6.3.3)
- [ ] Reproduce joints B0 to T3 and one buckling check by hand for the portfolio
- [ ] Stage 3: Robot models M1 and M2, modes and accelerations
- [ ] Stage 4: connections C01–C04, deck slab, bearings and foundations
