# Constructing and interpreting a lactate curve in cycling

Lecture notes. 23 December 2026. Follows [Inside the mitochondrion](02-mitochondria.md) and develops the lactate ideas in [How a cyclist makes energy](01-energy-systems.md).

A **lactate curve** is a graph of blood lactate concentration against external workload—here, power in watts—under a specified exercise protocol. It is not a universal map of “aerobic” and “anaerobic” fitness. The same rider can produce different curves when stage duration, power increments, feeding, fatigue, or sampling site changes—and different threshold estimates when the analysis method changes.

The practical goal is to construct the raw curve carefully, name any threshold explicitly, and interpret it without asking one number to explain the whole rider.

---

## 1. Start with what the blood sample measures

**Blood lactate concentration** is the amount of lactate per unit volume in a particular blood sample, usually reported in millimoles per litre (mmol/L). It is not the total amount of lactate produced by the muscle.

Two rates determine that concentration:

- **Lactate appearance** is lactate produced and released into the blood by tissues.
- **Lactate disappearance** is lactate taken up and removed from the blood by tissues throughout the body. Oxidation in muscle and heart is important; the liver and kidneys can also use lactate to make glucose.

A useful teaching balance is:

```text
change in blood lactate  ≈  lactate appearance  −  lactate disappearance
```

The concentration can therefore be stable while lactate flux is high. A rising concentration can mean more appearance, less disappearance, or appearance rising faster than disappearance. It is not a direct assay of glycolytic rate, and it does not by itself demonstrate oxygen lack.

Lactate is continuously produced even under fully aerobic conditions. It is a carbohydrate-derived fuel and a signaling molecule, not simply a waste product or a switch that turns on when oxygen runs out. This is also why the curve must be read together with power, oxygen uptake when available, heart rate, perceived exertion, and the test conditions.

---

## 2. Choose the question before choosing the test

Different questions need different measurements. An incremental lactate test is useful, but it does not answer every question.

| Question | Appropriate measurement | What not to infer |
| --- | --- | --- |
| How does blood lactate respond as power rises? | An incremental, stepwise test with repeated blood samples | That the resulting threshold is independent of the protocol |
| What is the upper sustainable lactate boundary? | Repeated constant-load bouts for **maximal lactate steady state (MLSS)**, with critical power as a complementary measurement | That MLSS can be read directly from one incremental curve |
| What is maximal aerobic capacity? | An appropriate graded exercise test, with verification when needed | That the highest value in any test is automatically a true VO2max |
| How large is glycolytic power? | A separate, standardized sprint and lactate-accumulation protocol for **VLamax** | That VLamax can be read from the incremental lactate curve alone |

**MLSS** is the highest constant workload at which blood lactate remains within a prespecified stability criterion over a defined period. The exact time window and allowed rise vary between protocols. **Critical power (CP)** is the asymptote of the power–duration relationship, estimated from several exhaustive efforts; it is related to the heavy–severe boundary but is not interchangeable with MLSS in watts.

**VO2max** is maximal oxygen uptake. **VO2peak** is the highest oxygen uptake measured in a particular test and can underestimate the true maximum. **VLamax** is an estimate of the maximal rate of lactate accumulation, used as a surrogate for maximal glycolytic power. It is not a direct measurement of every form of anaerobic capacity.

---

## 3. Construct the curve before interpreting it

### 3.1 Standardize the rider and the protocol

A curve is inseparable from the way it was produced. Record and reproduce these factors:

| Factor | What to control or report |
| --- | --- |
| Rider state | Recent hard exercise, illness, sleep, fatigue, and time of day |
| Feeding and hydration | Last meal, carbohydrate availability, fluids, caffeine, and alcohol |
| Equipment | Calibrated ergometer or power meter, bike position, cadence, and cooling |
| Exercise protocol | Warm-up, starting power, stage duration, increments, termination rule, and number of stages |
| Blood sampling | Site, arterialized capillary versus venous blood, whole blood versus plasma, analyzer, and sampling time within each stage |
| Analysis | Raw points, exclusions, fitted model, threshold definition, and interpolation method |

There is no universal stage duration that makes every lactate curve comparable. In a study of 17 trained male cyclists, Jamnick and colleagues compared 1-, 3-, 4-, 7-, and 10-minute stages and 14 threshold calculations. Protocol design and data analysis changed both lactate-threshold and VO2peak estimates. A later review likewise prefers stepwise protocols over continuous ramps when the goal is to characterize the lactate–work-rate relationship, while emphasizing that sufficient stage duration and consistent methods matter.

A practical test can use several-minute stages, but that is a choice to justify and repeat—not a universal constant to import from another laboratory.

### 3.2 An illustrative cycling dataset

Imagine seven 4-minute stages with 25 W increments and a blood sample in the last 30 seconds of each stage. The following values are **invented for teaching arithmetic**, not a recommended protocol or reference range.

| Stage | Power (W) | Lactate (mmol/L) |
| --- | ---: | ---: |
| 1 | 150 | 1.1 |
| 2 | 175 | 1.3 |
| 3 | 200 | 1.7 |
| 4 | 225 | 2.4 |
| 5 | 250 | 3.6 |
| 6 | 275 | 5.2 |
| 7 | 300 | 7.8 |

Also record cadence, heart rate, perceived exertion, and any protocol deviation. Those measurements help explain the curve; they do not replace the lactate samples.

![A protocol workflow and an illustrative cycling lactate curve with raw points and V4 interpolation](figures/lactate-cycling-construction.svg)

<p class="figure-caption">The left side is the construction checklist. The right side keeps the measured stages visible and interpolates V4 between two stages. The numbers are teaching data, not reference values.</p>

### 3.3 Plot the measurements before fitting anything

Put power on the horizontal axis and lactate concentration on the vertical axis. Keep every measured point visible. A line between points can guide the eye, but it does not create new measurements.

If a polynomial, exponential, log-log, **Dmax** (maximum distance), or modified-Dmax model is used, report:

- the exact model and endpoint rules;
- the raw points and any excluded points;
- the fitted curve and its residuals or goodness of fit;
- the threshold definition before looking at the preferred answer.

A smooth fitted curve can hide the uncertainty in a sparsely sampled rise. It must not turn a visual guess into a false precision.

### 3.4 Calculate V4 transparently

**V4** is the power or speed corresponding to a blood lactate concentration of 4 mmol/L. It is a fixed-concentration marker, not a universal metabolic breakpoint.

If 4 mmol/L lies between two adjacent measured stages, linear interpolation gives:

```text
P4 = P1 + (4 − L1) × (P2 − P1) / (L2 − L1)
```

Here, `P1` and `L1` are the lower-power stage and its lactate value; `P2` and `L2` are the next stage and its value. For the illustrative stages at 250 W and 275 W:

```text
P4 = 250 + (4 − 3.6) × (275 − 250) / (5.2 − 3.6)
   = 256.25 W
```

Report **V4 ≈ 256 W**, and state that it was interpolated between stages. Linear interpolation assumes a straight segment between those two measurements; it does not prove that the true physiological curve is linear there.

---

## 4. Name the points before interpreting them

Threshold labels are not standardized across the literature. In these notes, **LT1** means a lower, first-rise anchor and **LT2** means an upper lactate-based anchor only when the exact method is stated. Other papers assign those labels differently. A **proxy** is an estimate used in place of a harder direct measurement.

| Marker | Operational meaning | Main caution |
| --- | --- | --- |
| First sustained rise, often called LT1 | The first systematic rise above the rider’s baseline | Visual and log-log methods can select different points; it is not a universal fixed increment |
| V4 or **OBLA** (onset of blood lactate accumulation) at 4 mmol/L | The workload at a fixed lactate concentration | Simple to compare, but not a universal physiological threshold |
| Dmax or modified Dmax | A point derived from a fitted curve and a defined chord | Depends on the fit, endpoints, stage protocol, and implementation |
| LT2 or an MLSS proxy | An upper lactate-based boundary estimated from an incremental test | The label and method vary; it is not automatically MLSS |
| MLSS | The highest constant workload meeting a defined lactate-stability criterion | Requires repeated constant-load bouts, not just an incremental curve |
| CP | The asymptote of the power–duration relationship | Related to the upper sustainable boundary, but not identical to MLSS in watts |

The first rise, V4, Dmax, MLSS, and CP are therefore **related measurements, not synonyms**. A report that says only “the threshold was 260 W” is incomplete unless it says which threshold and which protocol produced that number.

---

## 5. Read the shape, then test the explanation

A typical incremental curve has a relatively flat baseline, a first sustained rise, and a steeper section. The steepness is a net appearance–disappearance phenomenon shaped by the protocol. It is not a direct dial for anaerobic capacity.

### A right shift

At the same workload, a curve farther right can be consistent with better oxidative clearance or a lower relative glycolytic contribution. It can also result from a different stage protocol, blood handling, feeding state, fatigue, or sampling site. It does **not** prove that VO2max increased.

### A left shift

A curve farther left can be consistent with a higher glycolytic contribution or VLamax, reduced lactate clearance, fatigue, glycogen depletion, or a changed protocol. It does **not** prove that the rider became less fit.

### Percentages of VO2max

The percentage of VO2max at onset or V4 requires simultaneous oxygen-uptake measurements and a valid maximal reference. It is not the same as percentage of **PMA** (maximal aerobic power, usually estimated from a best mean power over about 5 minutes), percentage of **FTP** (functional threshold power, a field estimate of sustainable power), or a percentage read from the power axis. The swimming example in which one athlete reaches onset near 60% VO2max and another near 70% is an illustration of individuality, not a cycling reference range.

---

## 6. Use the pulley model as a heuristic, not a law

Olbrecht’s pulley analogy asks two useful questions: how strong is the aerobic pull to the right, and how strong is the anaerobic pull to the left? The sprinter example adds a third: two riders with nearly identical VO2max can still have different curve positions when their VLamax differs.

![A pulley metaphor for aerobic and anaerobic contributions to lactate-curve position](figures/lactate-pulley-balance.svg)

<p class="figure-caption">The pulley model is a heuristic for discussing opposing contributions. It is not a validated quantitative equation for predicting a rider’s curve.</p>

![A sprinter and a distance swimmer with similar VO2max but different VLamax and curve positions](figures/lactate-sprinter-distance.svg)

<p class="figure-caption">This swimming example shows why similar VO2max does not guarantee the same curve position. It is not a cycling measurement.</p>

These figures were developed from the swimming examples requested earlier. They are included to explain the model, not as evidence that cycling curves obey a quantitative pulley law. Related schematics are [protocol effects](figures/lactate-protocol.svg), [aerobic-capacity shifts](figures/lactate-vo2max-shift.svg), and [VLamax shifts](figures/lactate-vlamax-shift.svg).

---

## 7. What later research strengthens—and what it does not prove

| Later work | What it adds | Limit on the conclusion |
| --- | --- | --- |
| Faude, Kindermann and Meyer, 2009, review | More than 25 lactate-threshold concepts and a long-running validity and terminology debate | Do not treat differently named thresholds as one physiological event |
| Jamnick et al., 2018, 17 trained male cyclists | Stage lengths of 1, 3, 4, 7, and 10 minutes and 14 calculations changed LT and VO2peak estimates; a modified Dmax performed best in that dataset | The winning method is protocol- and sample-specific, not a universal winner |
| Heuberger et al., 2018, 48 well-trained male cyclists | Eight concepts showed good-to-excellent repeatability and performance correlations, but differed in repeatability and predictive value; modified Dmax performed best there and fixed 4 mmol/L was an alternative | Correlation with performance is not agreement between methods |
| Caen et al., 2024, cycling review; Micheli et al., 2025, meta-analysis | CP and MLSS are related but distinct. In the meta-analysis, CP power averaged 12.42 W higher than MLSS, with wide limits of agreement and substantial individual variability | Do not substitute CP for MLSS or predict one from the other at individual level |
| Meixner et al., 2024, 50 cyclists | VLamax reliability depended on the assumed phosphagen time: fixed 3.5 s gave an ICC (intraclass correlation coefficient, a repeatability measure) of 0.91, while other calculations were less reliable | VLamax is an indirect, method-dependent estimate; standardize the sprint, sampling, and calculation |
| Quittmann, 2025 online / 2026 print, invited review | Distinguishes experimental lactate accumulation from theoretical lactate formation and reports that the Mader simulation model lacks independent, transparent quantitative validation | Do not present the pulley or simulation model as experimentally settled |
| Faude et al., 2026, updated review | Lactate is an intermediate and signal; thresholds are method- and context-dependent and can shift with fatigue and prior exercise. Stepwise testing and complementary CP are emphasized | Thresholds are anchors, not fixed training targets; durability protocols and several populations remain under-studied |

The later work therefore strengthens the **measurement discipline**, not a simple right-shift-equals-better story. It supports using aerobic and anaerobic capacities as hypotheses to investigate, while demanding the protocol, raw data, and alternative explanations.

### Evidence limits to keep visible

- Several cyclist studies used small, predominantly male, trained samples and particular ergometers and protocols.
- A high correlation can coexist with a large mean difference or wide individual limits of agreement.
- VLamax remains an indirect estimate whose calculation and sprint assumptions matter.
- The 2026 review highlights limited standardized durability protocols and underrepresentation of female, youth, older, and clinical populations.

---

## 8. From lactate markers to power zones

### 8.1 Two kinds of metrics on a power axis

When riders map their physiology onto a power scale in watts, they often place **LT1**, **LT2**, **VO2max**, and **VLamax** together. Two of them are **power anchors**, and two are **rates** that relate to the power axis differently:

- **LT1** and **LT2** are intensity anchors directly in watts on the incremental curve (in the illustrative dataset above, LT1 sits near 200 W and V4/LT2 near 256 W).
- **VO2max** is an oxygen-uptake rate (mL/min or mL/kg/min), not a wattage. Its counterpart on a power axis is **pVO2max** (power at VO2max): the lowest power output that elicits maximal oxygen uptake during a graded test (~315 W in the illustrative rider). Holding any steady power *above* LT2/CP long enough to reach exhaustion also drives oxygen uptake up to VO2max through a slow upward drift in oxygen demand, so VO2max is not tied to a single wattage—pVO2max is specifically the graded-test anchor for the top of the aerobic range.
- **VLamax** is a maximal rate of blood lactate accumulation (mmol/L/s), **not** a power point on the incremental curve. It is estimated from a separate, supramaximal ~15-second all-out sprint well above pVO2max. Under the pulley heuristic in Section 6, its role on the submaximal power axis is indirect: a higher VLamax raises glycolytic flux and pulls LT1 and LT2 to the left relative to pVO2max, while a lower VLamax lets them sit closer to pVO2max.

### 8.2 PMA, pVO2max, and why ramp-test peak power shifts

In French cycling physiology—including Frédéric Grappe’s framework introduced in [How a cyclist makes energy](01-energy-systems.md)—**PMA** (*puissance maximale aérobie*, English **MAP**, maximal aerobic power) is defined as **pVO2max**, the power corresponding to VO2max. In laboratories it is classically measured with an incremental step or ramp test, while in the field a best mean power over about 5 minutes (4–6 minutes) is used as a practical proxy without a breathing mask.

Neither measurement gives a single protocol-free number:

- **Ramp slope changes peak power without changing VO2max.** **Peak power output (PPO or Wpeak)** is the highest power reached at exhaustion in an incremental test. In a study of 21 adults (Azevedo et al., 2023), three cycling ramp slopes (15, 30, and 45 W/min) produced virtually identical VO2max (`3.30`, `3.29`, and `3.26 L/min`) yet pushed PPO from `272 W` to `304 W` to `337 W`—a 65 W swing for the same aerobic ceiling. Oxygen uptake lags behind fast power increases (**mean response time**, the delay of roughly 30–60 seconds between a power rise and the matching oxygen-uptake rise at the mouth), and steeper ramps leave more anaerobic reserve to sprint past true pVO2max at the finish.
- **Only specific step combinations approximate true pVO2max.** Modeling 36 incremental cycling protocols (Luttikholt and Jones, 2022) showed that changing stage duration by 1 minute or increments by 5 W significantly alters Wpeak; slower step combinations (`15 W / 2 min`, `25 W / 3 min`, or `40 W / 4 min`) approximated pVO2max, whereas faster ramps overshot it.
- **The 5-minute field proxy is also individual.** In 28 competitive cyclists tracked with power meters (Pinot and Grappe, 2014), the duration for which a rider could sustain their Record Power Profile MAP averaged `4.13 ± 0.7 min` (shorter in professionals at `3.86 min` than in elite amateurs at `4.46 min`, coefficient of variation 17%). A 5-minute all-out effort includes roughly 10–15% anaerobic energy, yet still sits *below* a steep lab ramp PPO for many riders.

The practical consequence is direct: **if you scale training zones as a percentage of PMA/PPO, changing the ramp protocol shifts every zone.** Applying Grappe’s I4 band (`75–85% PMA`) to Azevedo et al.’s three ramp tests moves "threshold" from `204–231 W` (`15 W/min`) to `253–286 W` (`45 W/min`) with zero change in the cyclist. A steep ramp test can therefore prescribe "threshold" rides above a rider’s real LT2 or CP.

### 8.3 Comparing 3-zone, 5-zone, and 7-zone scales

**Exercise intensity domains** are physiological regimes separated by LT1 and LT2: **moderate** (below LT1, blood lactate stays near baseline), **heavy** (between LT1 and LT2, lactate rises above baseline but can stabilize up to MLSS), **severe** (above LT2, lactate and oxygen uptake climb continuously until exhaustion), and **extreme** (supramaximal efforts ending before VO2max is reached).

Training-zone tables slice those same domains differently. In particular, **"Zone 4" does not mean the same thing across 5-zone and 7-zone scales**, because different conventions place **LT2** at the start of Z4, inside Z4, or at the top of Z4:

| Scale | Anchor | Below LT1 (Moderate) | Between LT1 and LT2 (Heavy) | Above LT2 to pVO2max / PMA (Severe) | Supramaximal (`> pVO2max` / PMA) | Where LT2 sits |
| --- | --- | --- | --- | --- | --- | --- |
| **3-zone physiological** (Skinner & McLellan; Seiler) | LT1 & LT2 | **Z1** (low) | **Z2** (middle) | **Z3** (high) | **Z3** (extreme) | **Z2 → Z3 boundary** |
| **5-zone · Seiler (2010)** | Nested in 3 zones | **Z1 + Z2** | **Z3** | **Z4 + Z5** | Above 5-zone scale | **Start of Z4** (`Z3 → Z4`) |
| **5-zone · Norwegian** (Olympiatoppen) | Lactate / HR anchors | **Z1 + Z2** | **Z3 + Z4** | **Z5** | Above 5-zone scale | **Top of Z4** (`Z4 → Z5`) |
| **7-zone · Coggan** (Z1–Z5 often used as cycling 5-zone) | `% FTP` (~LT2) | **Z1** (`<55%`), **Z2** (`56–75%`) | **Z3** (`76–90%`), lower **Z4** | Upper **Z4**, **Z5** (`106–120%`) | **Z6** anaerobic, **Z7** sprint | **Inside Z4** (`91–105%`, straddles LT2) |
| **7-zone · Grappe ESIE** | `% PMA` (~pVO2max) | **I1** (`40–50%`), **I2** (`50–60%`) | **I3** (`60–75%`), lower **I4** | Upper **I4**, **I5** (`85–100%`) | **I6** (`~110–180%`, 30–60 s), **I7** (1–10 s) | **Inside I4** (`75–85%`, straddles LT2) |

![Illustrative cycling lactate curve aligned above five training-zone scales on the same power axis](figures/lactate-power-zones.svg)

<p class="figure-caption">The same illustrative rider (LT1 ≈ 200 W, V4/LT2 ≈ 256 W, pVO2max ≈ 315 W, 5-min PMA ≈ 325 W) mapped onto five common zone conventions. VLamax is measured in a separate ~15 s supramaximal sprint (bridging I7 into I6), not on the incremental curve.</p>

Three practical rules follow from this comparison:

1. **Name the scale whenever you cite a zone.** "Zone 4" means *above* LT2 in Seiler’s 5-zone model, *straddling* LT2 in Coggan Z4 and Grappe I4, and *up to* LT2 in Norwegian 5-zone tables.
2. **Remember what `% PMA` hides.** Because Grappe’s ESIE anchors every band to PMA, two riders with the same PMA can still have different LT1 and LT2 percentages when their VLamax differs. Fixed `% FTP` bands (Coggan) similarly assume every rider’s LT1 sits near 75% of FTP, which varies individually.
3. **Anchor lower zones to thresholds when you have them.** Using measured LT1 and LT2 (or CP) to set moderate and heavy boundaries avoids compounding ramp-slope error with individual VLamax differences.

---

## 9. A practical cycling report

Use a report like this before interpreting any change:

```text
Rider and date:
Recent exercise, feeding, hydration, illness, and fatigue:
Ergometer or power meter, bike position, and cadence:
Warm-up, starting power, stage duration, increments, and termination:
Blood site, blood type, analyzer, and sampling time:
Raw power-lactate points and exclusions:
Threshold method and fitting model:
V4 measurement or interpolation method:
VO2peak or VO2max method, if measured:
CP or MLSS method, if measured:
What changed since the previous comparable test:
```

Then interpret in this order:

1. **Compare like with like.** Use the same rider state, protocol, blood handling, and analysis method.
2. **Show the raw curve.** Do not hide the measurements behind a fitted line.
3. **Report absolute values.** Give power at each named marker and lactate at several common powers, not only a percentage.
4. **Triangulate.** Compare with CP, MLSS, field performance, oxygen uptake, heart rate, and perceived exertion when available.
5. **Use anchors, not rigid prescriptions.** Thresholds help define intensity domains; training adaptation also depends on how training is distributed and on recovery.
6. **Confirm surprising shifts.** Repeat the test or check for protocol, fatigue, feeding, and sampling explanations before declaring adaptation.

### Common errors

| Error | Why it misleads | Better practice |
| --- | --- | --- |
| Comparing curves from different stage durations | The protocol itself moves the estimated threshold | Repeat the same protocol or report the difference explicitly |
| Calling 4 mmol/L a universal threshold | Fixed concentrations vary between riders and tests | Call it V4 and state the method |
| Reading MLSS from one incremental test | MLSS is a constant-load stability concept | Use repeated constant-load bouts or call the result an MLSS proxy |
| Inferring VO2max from V4 alone | V4 also reflects glycolytic contribution, clearance, and protocol | Measure oxygen uptake and use complementary markers |
| Treating VLamax as a direct anaerobic-capacity assay | Sprint and calculation assumptions affect the estimate | Standardize and report the VLamax method |
| Ignoring blood type and sampling site | Whole blood, plasma, and sampling sites are not interchangeable | Keep sampling and analysis consistent |
| Ignoring fatigue and prior exercise | Thresholds can move with physiological state | Record state and repeat under comparable conditions |

---

## 10. Summary

- A lactate curve is a **protocol-specific net balance** of lactate appearance and disappearance.
- Construct it with standardized stages, consistent blood sampling, visible raw points, and a named analysis method.
- V4 is a useful fixed-concentration marker, but it is not a universal threshold or a VO2max measurement.
- LT1, LT2, Dmax, MLSS, and CP are related but non-interchangeable constructs.
- On a power axis, LT1, LT2, and pVO2max are power anchors, whereas VO2max and VLamax are rates; VLamax is tested in a separate supramaximal sprint and acts indirectly on submaximal threshold position.
- PMA is defined as pVO2max, but lab ramp peak power shifts sharply with ramp slope and differs from a 5-minute field proxy—changing every `% PMA` zone with the protocol.
- Training-zone labels (especially "Zone 4") are convention-dependent: LT2 sits at `Z2 → Z3` in the 3-zone physiological model, at the start of Z4 in Seiler’s 5-zone scale, at the top of Z4 in the Norwegian 5-zone scale, and inside Z4/I4 in Coggan and Grappe ESIE.
- Aerobic and anaerobic capacities can explain curve shifts as hypotheses, but later research does not validate a simple pulley equation or a one-cause interpretation.
- Use the curve as an **anchor for further measurement and discussion**, not as a stand-alone training prescription.

### Questions for later notes

- How much do lactate thresholds move during prolonged riding, and can that movement measure durability in a standardized way?
- Which VLamax calculation is both reliable and physiologically specific enough for cycling practice?
- How should lactate anchors be combined with CP, power-duration modeling, and real-world performance without treating them as interchangeable?

---

## Sources

The swimming passages supplied for these notes are from Olbrecht J, *The Science of Winning: Planning, Periodizing and Optimizing Swim Training*, pp. 153–159. They are used as a framework for the protocol, pulley, and sprinter examples, not as independent validation in cyclists.

- Faude O, Kindermann W, Meyer T. Lactate threshold concepts: how valid are they? *Sports Medicine*. 2009;39:469–490. [doi:10.2165/00007256-200939060-00003](https://doi.org/10.2165/00007256-200939060-00003). The number and validity of threshold concepts.
- Goodwin ML, Harris JE, Hernández A, Gladden LB. Blood lactate measurements and analysis during exercise: a guide for clinicians. *Journal of Diabetes Science and Technology*. 2007;1:558–569. [PMC2769631](https://pmc.ncbi.nlm.nih.gov/articles/PMC2769631/). Appearance versus disappearance, sampling, whole blood versus plasma, fixed thresholds, Dmax, and MLSS.
- Jamnick NA, Botella J, Pyne DB, Bishop DJ. Manipulating graded exercise test variables affects the validity of the lactate threshold and VO2peak. *PLoS ONE*. 2018;13:e0199794. [PMC6066218](https://pmc.ncbi.nlm.nih.gov/articles/PMC6066218/). Seventeen trained male cyclists, stage-duration and analysis effects, and the limits of a single-test interpretation.
- Heuberger JAAC, Gal P, Stuurman FE, de Muinck Keizer WAS, Mejia Miranda Y, Cohen AF. Repeatability and predictive value of lactate threshold concepts in endurance sports. *PLoS ONE*. 2018;13:e0206846. [PMC6235347](https://pmc.ncbi.nlm.nih.gov/articles/PMC6235347/). Forty-eight well-trained male cyclists, repeatability, performance prediction, and differences between concepts.
- Caen K, Poole DC, Vanhatalo A, Jones AM. Critical power and maximal lactate steady state in cycling: “Watts” the difference? *Sports Medicine*. 2024;54:2497–2513. [doi:10.1007/s40279-024-02075-4](https://doi.org/10.1007/s40279-024-02075-4). The cycling-specific CP–MLSS comparison.
- Micheli L, Lucertini F, Grossi T, Pogliaghi S, Keir DA, Ferri Marini C. Analysis of the factors influencing the proximity and agreement between critical power and maximal lactate steady state: a systematic review and meta-analyses. *PeerJ*. 2025;13:e19060. [PMC11927562](https://pmc.ncbi.nlm.nih.gov/articles/PMC11927562/). Mean difference, limits of agreement, and individual variability.
- Meixner B, Nusser V, Koehler K, Sablain M, Boone J, Sperlich B. Reliability of power output, maximal rate of capillary blood lactate accumulation, and phosphagen contribution time following 15-s sprint cycling in amateur cyclists. *Physiological Reports*. 2024;12:e16086. [PMC11116165](https://pmc.ncbi.nlm.nih.gov/articles/PMC11116165/). Fifty cyclists and the effect of the phosphagen-time assumption on VLamax reliability.
- Quittmann OJ. Maximal lactate accumulation rate (ċLamax): current evidence and future directions for exercise testing and training. *European Journal of Applied Physiology*. Published online 31 October 2025; 2026;126:1–36. [doi:10.1007/s00421-025-06022-7](https://doi.org/10.1007/s00421-025-06022-7). Experimental versus theoretical rates, model validation, and standardization.
- Faude O, Ledergerber R, Meyer T, Roecker K, Königstein K. Lactate thresholds in sports medicine—an updated physiological perspective on endurance exercise. *German Journal of Sports Medicine*. Published online 25 November 2026;77:11–16. [doi:10.5960/dzsm.2026.683](https://www.germanjournalsportsmedicine.com/current-issue/online-publications/lactate-thresholds-in-sports-medicine-an-updated-physiological-perspective-on-endurance-exercise). Contemporary interpretation, methodological caution, dynamic thresholds, and training anchors.
- Bentley DJ, Newell J, Bishop D. Incremental exercise test design and analysis: implications for performance diagnostics in endurance athletes. *Sports Medicine*. 2007;37:575–586. [doi:10.2165/00007256-200737070-00002](https://doi.org/10.2165/00007256-200737070-00002). Effect of stage duration and incremental test design on peak power output and training prescription.
- Seiler S. What is best practice for training intensity and duration distribution in endurance athletes? *International Journal of Sports Physiology and Performance*. 2010;5:276–291. [doi:10.1123/ijspp.5.3.276](https://doi.org/10.1123/ijspp.5.3.276). The 3-zone physiological framework and nested 5-zone intensity scale.
- Pinot J, Grappe F. Determination of Maximal Aerobic Power from the Record Power Profile to improve cycling training. *Journal of Science and Cycling*. 2014;3(1):26–32. [JSC article](https://jsc-journal.com/index.php/JSC/article/view/59). Field MAP and sustainable duration (`TMAP`) across 28 competitive cyclists.
- Luttikholt H, Jones AM. Effect of protocol on peak power output in continuous incremental cycle exercise tests. *European Journal of Applied Physiology*. 2022;122:757–768. [doi:10.1007/s00421-021-04880-5](https://doi.org/10.1007/s00421-021-04880-5). Protocol sensitivity of `Wpeak` across 36 incremental designs and which step combinations approximate `pVO2max`.
- Azevedo RA, Fleitas-Paniagua PR, Trpcic M, Iannetta D, Millet GY, Murias JM. Different ramp-incremental slopes elicit similar V̇O2max and fatigability profiles in females and males despite differences in peak power output. *Journal of Applied Physiology*. 2023;135:109–120. [doi:10.1152/japplphysiol.00090.2023](https://doi.org/10.1152/japplphysiol.00090.2023). Same VO2max across 15, 30, and 45 W/min ramps despite a 65 W shift in peak power output.
