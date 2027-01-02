# A Two-Compartment, Observable-Physiology Model of Cycling Capacity, Fuel-Aware Durability, and Dynamic Intensity Domains

**Research Note 02** · *Sport Science Notes* · Next-generation theoretical architecture for `trainhard.analytics`

---

## Abstract

Research Note 01 introduced a progressively calibrated capacity model uniting an omni-domain power–duration curve, Mader's steady-state cellular solver, a single-axis durability surface $P(t, E)$, and fatigue-aware Skiba $W'$ balance. While that architecture is substantially more physiological than classic single-threshold coaching models (Coggan FTP, fixed `% FTP` bands, and scalar TSS), four theoretical compromises remain:

1. **Disconnected anaerobic timescales:** a fixed $\tau_{\text{alac}} = 10\text{ s}$ is used only for static curve plotting, while ride $W'_{\text{bal}}$ relies on Skiba's single-exponential empirical regression ($\tau = 546\,e^{-0.01 D_{\text{CP}}} + 316$), which under-predicts short sprint recovery, ignores depletion-depth shape, and omits aerobic-fitness scaling and repeated-bout slowing.
2. **Single-axis durability:** decaying $\text{CP}(E)$ and $W'(E)$ along one cumulative `kJ/kg` axis merges two distinct mechanisms—muscle glycogen depletion (which responds to carbohydrate intake on the bike) and high-intensity neuromuscular fatigue above Critical Power.
3. **Unvalidated intracellular constants:** inferring `LT1`, `LT2`, and `FatMax` through Mader's fixed cellular parameters ($K_{s1}, K_{s2}, V_{\text{La}}$) introduces hidden assumptions that lack independent quantitative validation in cyclists (Quittmann, 2026).
4. **Static external-power domains:** classifying rides solely against fresh wattage thresholds misses downward threshold drift under heat, fatigue, and glycogen depletion—and collapsing moderate, heavy, and severe work into one scalar TSS hides the physiological stimulus.

This note formulates a **four-layer observable-physiology model** that closes all four gaps while remaining fully identifiable from cycling field and lab data: (1) a **two-compartment $W'$ reserve** ($W'_{\text{fast}} + W'_{\text{slow}}$) grounded in Meyer's (1988) RC-circuit theory of oxidative phosphorylation; (2) **dual-mechanism durability** separating endogenous glycogen balance from severe/heavy neuromuscular work; (3) **hierarchical Bayesian calibration over directly observable physiological anchors** (`LT1`/`VT1`, `LT2`/`VT2`/`MLSS`, `CP`, `pVO2max`) with explicit protocol uncertainty; and (4) **continuous internal-response tracking ($\dot{V}_E$, HR)** feeding **3-domain training load**, closed directly back onto the **Mean Maximal Power (MMP)** curve (`1 s – 4 h`). Eight reproducible studies (five v2-specific analyses plus three direct replications of Research Note 01's parameter sensitivity, rider archetypes, and 2.5-hour road race) quantify each upgrade against both classic Coggan heuristics and Research Note 01.

---

## 1. Motivation: The Identifiability–Realism Frontier

Endurance performance models occupy a narrow ridge between two failure modes:

- **Overly empirical coaching heuristics** (e.g., `20-min × 0.95` FTP, fixed `% FTP` or `% PMA` zone tables, and scalar TSS) require minimal input data but conflate distinct energy systems, shift substantially with test protocol (Azevedo et al., 2023; Luttikholt & Jones, 2022), and ignore within-ride fatigue and internal strain.
- **Overly granular cellular simulators** (coupled multi-compartment enzyme, pH, ion-transport, and capillary oxygen-diffusion ODEs) mirror textbook biochemistry on paper but contain dozens of parameters that cannot be uniquely identified from power meters, wearables, or standard laboratory tests.

A coaching and analytics architecture should sit directly on the **observable-physiology frontier**: every state variable must correspond either to a **directly measurable quantity** (power, heart rate, minute ventilation $\dot{V}_E$, carbohydrate intake, blood lactate, gas exchange) or to an **actionable training lever** (sprint vs. climb recovery, fueling rate, neuromuscular durability, dynamic domain distribution).

| Modeling Layer | Classic Coggan | Research Note 01 (v1) | Proposed Model (v2) |
| --- | --- | --- | --- |
| **Anaerobic reserve ($W'$)** | None (or opaque `FRC` in WKO) | Single Skiba tank (`546/316`) + separate $\tau_{\text{alac}} = 10\text{ s}$ | **2-compartment $W'$** ($W'_{\text{fast}}$ PCr + $W'_{\text{slow}}$ metabolic, fitness-scaled & bout-sensitive) |
| **Metabolic anchors** | Fixed `% FTP` ratios | Mader cellular solver (fixed $K_{s1}, K_{s2}, V_{\text{La}}$) | **Hierarchical Bayesian observable anchors** (`LT1/VT1`, `LT2/VT2`, `CP`, `pVO2max`) with protocol tags |
| **Durability** | None | Single exponential in `kJ/kg` | **Glycogen balance** (CHO burn − fueling) + **heavy/severe neuromuscular work ($E_{\text{hi}}$)** |
| **Within-ride intensity** | Static power zones | Static power domain work | **Live $\dot{V}_E$/HR vs. expected $\dot{V}_{E,0}(P)$** → real-time dynamic 3-domain tracking |
| **Training load** | Scalar `TSS` / `CTL` | Power-only domain work | **3-domain load channels** (Moderate / Heavy / Severe) anchored to dynamic physiological domains |

---

## 2. Mathematical Formulation

### 2.1 Layer 1 — Two-Compartment Anaerobic Reserve ($W'_{\text{fast}} + W'_{\text{slow}}$)

In skeletal muscle, oxidative phosphorylation turns on and phosphocreatine ($\text{PCr}$) buffers ATP hydrolysis with first-order RC-circuit kinetics ($\tau = R\cdot C$, where $C$ reflects total creatine capacitance and $1/R$ mitochondrial respiratory conductance; Meyer, 1988; confirmed simultaneously in human quadriceps by $^{31}\text{P}$-MRS and pulmonary $\dot{V}\text{O}_2$, Rossiter et al., 1999). Meanwhile, severe-domain work above Critical Power also accumulates slower-clearing metabolic disturbances ($\text{H}^+$, $\text{P}_i$, extracellular $\text{K}^+$) whose reconstitution scales with aerobic fitness (Lievens et al., 2024) and slows across repeated exhaustive bouts (Bourgois et al., 2023).

We therefore replace the single Skiba tank and the disconnected $\tau_{\text{alac}} = 10\text{ s}$ parameter with **two coupled severe-domain compartments** summing to total capacity $W'(s) = W'_{\text{fast}}(s) + W'_{\text{slow}}(s)$:

- **$W'_{\text{fast}}$ (Phosphagen / PCr + stored $\text{O}_2$, ~20–30% of $W'$, e.g. 4.5 kJ):** preferentially supplies peak bursts above $\text{CP}$ and reconstitutes on the Meyer RC-circuit timescale.
- **$W'_{\text{slow}}$ (Glycolytic / metabolite-tolerance reserve, ~70–80% of $W'$, e.g. 14.5 kJ):** carries sustained severe-domain work (1–15 min) and reconstitutes on a slower, fitness-dependent timescale.

#### Fitness-Scaled Minimum Time Constants

For an athlete with relative critical power $\text{CP}_{\text{rel}} = \text{CP}_0 / m$ ($\text{W}\cdot\text{kg}^{-1}$), the fastest physiological reconstitution time constants (when coasting at $P = 0$) scale inversely with aerobic fitness around a trained reference of $4.2\text{ W}\cdot\text{kg}^{-1}$:

$$\tau_{\text{fast,min}} = 25.0 \left(\frac{4.2}{\text{CP}_{\text{rel}}}\right)^{0.6}\text{ s}, \qquad \tau_{\text{slow,min}} = 260.0 \left(\frac{4.2}{\text{CP}_{\text{rel}}}\right)^{0.8}\text{ s}$$

#### 1 Hz Depletion and Reconstitution Dynamics

At each second $s$ with dynamic critical power $\text{CP}(s)$ and remaining compartment balances $R_{\text{fast}} = W'_{\text{fast}}(s) - U_{\text{fast}}$ and $R_{\text{slow}} = W'_{\text{slow}}(s) - U_{\text{slow}}$:

1. **Supra-CP depletion ($P(s) > \text{CP}(s)$):** excess power $\Delta P = P(s) - \text{CP}(s)$ draws preferentially from the fast phosphagen pool according to its weighted share ($\kappa = 0.35$), smoothly shifting load to $W'_{\text{slow}}$ as $W'_{\text{fast}}$ empties:
   $$f_{\text{fast}} = \frac{R_{\text{fast}}}{R_{\text{fast}} + \kappa\,R_{\text{slow}}}, \qquad \Delta U_{\text{fast}} = \min(R_{\text{fast}},\, f_{\text{fast}}\,\Delta P), \qquad \Delta U_{\text{slow}} = \min(R_{\text{slow}},\, \Delta P - \Delta U_{\text{fast}})$$
2. **Sub-CP reconstitution ($P(s) \le \text{CP}(s)$):** spare aerobic headroom $h(s) = (\text{CP}(s) - P(s)) / \text{CP}(s) \in [0, 1]$ drives recovery with a small near-CP perfusion floor ($\epsilon = 0.08$). Cumulative supra-CP depletion cycles $B_{\text{rep}}(s) = \frac{1}{W'_0}\sum_{u \le s}\max(0, P(u) - \text{CP}(u))$ progressively slow the metabolic phase ($\alpha_{\text{rep}} = 0.15$):
   $$\phi(s) = \frac{h(s) + \epsilon}{1 + \epsilon}, \qquad \tau_{\text{fast}}(s) = \frac{\tau_{\text{fast,min}}}{\phi(s)}, \qquad \tau_{\text{slow}}(s) = \frac{\tau_{\text{slow,min}}\,(1 + \alpha_{\text{rep}}\,B_{\text{rep}}(s))}{\phi(s)}$$
   $$U_{\text{fast}}(s) = U_{\text{fast}}(s-1)\,\exp\!\left(-\frac{1}{\tau_{\text{fast}}(s)}\right), \qquad U_{\text{slow}}(s) = U_{\text{slow}}(s-1)\,\exp\!\left(-\frac{1}{\tau_{\text{slow}}(s)}\right)$$

Notably, this single mechanism automatically reconciles the apparent discrepancy in Lievens et al. (2024) vs. Chorley et al. (2022): **light partial depletion (~25%)** draws heavily from $W'_{\text{fast}}$ and recovers rapidly with a nearly mono-exponential profile, whereas **deep depletion (75–100%)** drains both pools and exhibits a pronounced **bi-exponential** fast-then-slow recovery.

---

### 2.2 Layer 2 — Dual-Mechanism Durability (Glycogen Balance vs. Neuromuscular Fatigue)

Late-ride decay of $\text{CP}$ and $W'$ reflects at least two physiologically distinct mechanisms that respond to different interventions: (1) **muscle glycogen depletion**, which exogenous carbohydrate ingestion (`60–110 g/h`) strongly mitigates (Clark et al., 2019a, 2019b), and (2) **cumulative high-intensity neuromuscular work** above the moderate-to-heavy and heavy-to-severe boundaries (`kJ/kg > CP`, Leo et al., 2024), which degrades contractile function even in well-fueled riders.

We track both state variables explicitly at 1 Hz:

1. **Active muscle glycogen balance $G(s)$ (g):** initialized at $G_0 \approx 450\text{ g}$ in fed cyclists, depleted by domain-structured carbohydrate oxidation $\dot{C}_{\text{ox}}(P, \text{LT1}, \text{LT2}, \text{GE})$ and offset by exogenous carbohydrate intake $\dot{C}_{\text{exo}}$ (capped at gut absorption $\le 110\text{ g}\cdot\text{h}^{-1}$, with ~85% oxidation efficiency):
   $$G(s) = \max\!\left(0,\; G(s-1) + \frac{0.85\,\dot{C}_{\text{exo}} - \dot{C}_{\text{ox}}(P(s))}{3600}\right)$$
   where carbohydrate energy fraction rises smoothly from ~20% at light spinning to 55% at `LT1`, 95% at `LT2`, and 100% in the severe domain (gross efficiency $\text{GE} = 22\%$, carbohydrate energy density $17.0\text{ kJ}\cdot\text{g}^{-1}$).
2. **Weighted high-intensity neuromuscular work $E_{\text{hi}}(s)$ ($\text{kJ}\cdot\text{kg}^{-1}$):** accumulates `1.0×` work in the heavy domain (`LT1 < P ≤ CP`) and `2.5×` work in the severe domain (`P > CP`), while moderate-domain riding below `LT1` adds zero neuromuscular penalty.

Dynamic thresholds and severe-domain capacity update multiplicatively (with an optional thermal factor $\theta_{\text{heat}}(s)$ for hot environments, matching Bourgois et al., 2023's ~6.5% CP reduction in acute heat):

$$\text{CP}(s) = \text{CP}_0\,\exp\!\left(-k_{\text{nm,CP}}\,E_{\text{hi}}(s)\right)\!\left(1 - d_{\text{gly,CP}}\,\max\!\left(0,\frac{G_{\text{crit}} - G(s)}{G_{\text{crit}}}\right)^2\right)\theta_{\text{heat}}(s)$$

$$W'(s) = W'_0\,\exp\!\left(-k_{\text{nm,}W'}\,E_{\text{hi}}(s)\right)\!\left(1 - d_{\text{gly,}W'}\,\max\!\left(0,\frac{G_{\text{crit}} - G(s)}{G_{\text{crit}}}\right)^2\right)\theta_{\text{heat},W'}(s)$$

with critical glycogen onset $G_{\text{crit}} = 180\text{ g}$, neuromuscular rates $(k_{\text{nm,CP}}, k_{\text{nm,}W'}) = (0.0022, 0.0080)\text{ per kJ}\cdot\text{kg}^{-1}$, and glycogen collapse amplitudes $(d_{\text{gly,CP}}, d_{\text{gly,}W'}) = (0.22, 0.48)$.

---

### 2.3 Layer 3 — Hierarchical Bayesian Observable-Anchor Calibration

Rather than propagating power through Mader's unvalidated intracellular constants (Quittmann, 2026), we define the athlete's latent observable threshold vector directly in watts:

$$\psi = \begin{bmatrix} \text{LT1} & \text{LT2} & \text{CP} & \text{pVO}_2\max \end{bmatrix}^\top$$

Structural physiological relationships enter as **soft Gaussian priors** whose standard deviations reflect real between-athlete variability (Micheli et al., 2025 for CP–MLSS; Olbrecht/Lecture 3 for VLamax-driven `LT1/LT2` spread; fractional utilization for `CP/pVO2max`):

$$\text{LT2} - 0.955\,\text{CP} \sim \mathcal{N}(0, 9^2), \qquad \text{LT1} - 0.76\,\text{LT2} \sim \mathcal{N}(0, 18^2), \qquad \text{CP} - 0.83\,\text{pVO}_2\max \sim \mathcal{N}(0, 16^2)$$

Any observed field, wearable, or laboratory measurement $y_k = h_k^\top \psi + \varepsilon_k$ with protocol-specific noise $\sigma_k$ updates the exact Gaussian posterior precision and mean in closed form:

$$\Sigma_{\text{post}} = \left(\Sigma_{\text{prior}}^{-1} + \sum_k \frac{h_k h_k^\top}{\sigma_k^2}\right)^{-1}, \qquad \mu_{\text{post}} = \Sigma_{\text{post}}\left(\Sigma_{\text{prior}}^{-1}\mu_{\text{prior}} + \sum_k \frac{h_k\,y_k}{\sigma_k^2}\right)$$

Three properties follow directly from this formulation:

1. **Honest uncertainty propagation:** power-only CP tightens $\text{CP}$ without pretending to know `LT1` or `pVO2max` precisely.
2. **Wearable ventilation fits naturally at Tier 2:** a standardized Tymewear ramp test provides `VT1` and `VT2` observations with wider measurement SD ($\sigma \approx 7\text{–}9\text{ W}$, reflecting Gouw et al., 2022) that sharply narrow `LT1` and `LT2` uncertainty while leaving `pVO2max` honestly wide (because a chest strap measures $\dot{V}_E$, not $\dot{V}\text{O}_2$).
3. **Explicit protocol protection:** end-of-ramp peak power (`PPO`) from a steep ramp (e.g. `45 W/min`) is *not* treated as unbiased `pVO2max` (Azevedo et al., 2023; Luttikholt & Jones, 2022), preventing systematic upward bias across all training zones.

---

### 2.4 Layer 4 — Continuous Ventilation Surface $\dot{V}_E(P, s)$ and 3-Domain Training Load

Fresh steady-state minute ventilation $\dot{V}_{E,0}(P)$ exhibits two physiological slope increases at `VT1` and `VT2` (hyperpnea from bicarbonate buffering of $\text{H}^+$ above `VT1`, followed by respiratory compensation above `VT2`):

$$\dot{V}_{E,0}(P) = \begin{cases} \dot{V}_{E,\text{rest}} + s_1 P, & P \le \text{VT1} \\ \dot{V}_{E,0}(\text{VT1}) + s_2 (P - \text{VT1}), & \text{VT1} < P \le \text{VT2} \\ \dot{V}_{E,0}(\text{VT2}) + s_3 (P - \text{VT2}), & P > \text{VT2} \end{cases}$$

During prolonged riding, downward drift of dynamic thresholds $\text{LT1}(s)$ and $\text{LT2}(s)$ increases the internal ventilatory demand at constant external wattage—producing measurable **`VE:Power` decoupling** ($\dot{V}_E(s) / \dot{V}_{E,0}(P(s)) - 1$) and enabling **live 3-domain classification** directly from internal physiology (`Moderate` when $\dot{V}_E \le \dot{V}_{E,\text{VT1}}$, `Heavy` when $\dot{V}_{E,\text{VT1}} < \dot{V}_E \le \dot{V}_{E,\text{VT2}}$, `Severe` when $\dot{V}_E > \dot{V}_{E,\text{VT2}}$).

Across rides, replacing scalar Coggan TSS with **3-domain training load** tracks separate moderate ($1.0\times$ min), heavy ($2.5\times$ min), and severe ($6.0\times$ min) channels—distinguishing high-volume aerobic adaptation from threshold and VO2max autonomic strain.

---

### 2.5 Connecting the Model to the Mean Maximal Power (MMP) Curve

To bridge these four physiological layers directly back to a cyclist's **Mean Maximal Power (MMP)** record profile $P_{\text{MMP}}(t)$ across $t \in [1\text{ s}, 4\text{ h}]$, maximal sustainable power is expressed as the sum of the exact same three components—eliminating both the disconnected $\tau_{\text{alac}} = 10\text{ s}$ plotting hack and the arbitrary logarithmic fade slope $-A\ln(t/T)$ from Research Note 01:

$$P_{\text{MMP}}(t) = P_{\text{aero}}(t) + P_{\text{fast}}(t) + P_{\text{slow}}(t)$$

1. **Exact Meyer RC-circuit mean aerobic power ($P_{\text{aero}}$):** Integrating a first-order exponential oxidative turn-on $p_{\text{aero}}(u) = \text{CP}_{\text{eff}}(t)(1 - e^{-u/\tau_{\text{aero}}})$ over $[0, t]$ with $\tau_{\text{aero}} = \tau_{\text{fast,min}}$ yields:
   $$P_{\text{aero}}(t) = \text{CP}_{\text{eff}}(t)\left(1 - \frac{\tau_{\text{aero}}}{t}\left(1 - e^{-t/\tau_{\text{aero}}}\right)\right)$$
   where $\text{CP}_{\text{eff}}(t)$ is the sustainable steady-state ceiling solved directly from Layer 2's glycogen balance and neuromuscular durability at duration $t$ (giving separate **fueled** and **fasted** MMP tails beyond ~1 h).
2. **Fast phosphagen compartment ($P_{\text{fast}}$):** Finite capacity $W'_{\text{fast}}$ capped at peak neuromuscular power $P_{\max,\text{fast}}$:
   $$P_{\text{fast}}(t) = \frac{W'_{\text{fast}}}{t}\left(1 - \exp\!\left(-\frac{t\,P_{\max,\text{fast}}}{W'_{\text{fast}}}\right)\right)$$
   Its natural turnover time $W'_{\text{fast}} / P_{\max,\text{fast}}$ (~4–6 s) governs the sprint peak without needing an arbitrary decay constant.
3. **Slow glycolytic/metabolic compartment ($P_{\text{slow}}$):** Finite capacity $W'_{\text{slow}}$ capped at $P_{\max,\text{slow}}$, with rapid $\text{Ca}^{2+}$-triggered glycogen-phosphorylase activation ($1 - e^{-t/2\text{ s}}$, Parolin et al., 1999):
   $$P_{\text{slow}}(t) = \left(1 - e^{-t/2}\right)\frac{W'_{\text{slow}}}{t}\left(1 - \exp\!\left(-\frac{t\,P_{\max,\text{slow}}}{W'_{\text{slow}}}\right)\right)$$

Because each component dominates a distinct duration band, **the MMP curve directly exposes which parameters can be identified from external power alone—and which remain hidden without internal or intermittent data.**

---

## 3. Simulation Studies and Analysis

All numerical results and SVG figures below are generated deterministically by pure standard-library Python in `research/scripts/generate_observable_physiology_figures.py`.

### 3.1 Study 1 — Two-Compartment $W'$ Dynamics vs. Single-Tank Skiba

A 70 kg reference cyclist ($\text{CP} = 295\text{ W}$, $W'_{\text{fast}} = 4.5\text{ kJ}$, $W'_{\text{slow}} = 14.5\text{ kJ}$, total $W' = 19.0\text{ kJ}$; $\tau_{\text{fast,min}} = 24.9\text{ s}$, $\tau_{\text{slow,min}} = 259.3\text{ s}$) was tested across three protocols alongside high-fitness ($\text{CP} = 340\text{ W}$, $4.86\text{ W}\cdot\text{kg}^{-1}$) and lower-fitness ($\text{CP} = 240\text{ W}$, $3.43\text{ W}\cdot\text{kg}^{-1}$) comparisons.

![Two-compartment W prime dynamics vs single-tank Skiba recovery](figures/fig05-two-compartment-wprime.svg)

| Protocol / Metric | Single-Tank Skiba (v1) | Two-Compartment Model (v2) | Physiological Alignment |
| --- | ---: | ---: | --- |
| Balance after **5 × 10 s sprints (800 W) / 60 s rec** | `0.00 kJ` (predicted exhaustion) | **`4.60 kJ`** (fast PCr refill) | Captures real repeated-sprint bounce-back |
| **60 s recovery** after **25% $W'$ depletion** | `12.6%` | **`37.1%`** (PCr-led) | Reconciles rapid recovery after light excursions (Lievens et al., 2024) |
| **60 s recovery** after **75% $W'$ depletion** | `12.6%` | **`29.2%`** (2-phase; `59.8%` at 5 min) | Reproduces bi-exponential deep-depletion kinetics (Chorley et al., 2022) |
| **4-min recovery** across Bouts 1 → 2 → 3 (High fitness, `4.86 W/kg`) | Constant across bouts | **`10.05 → 9.54 → 9.11 kJ`** | Captures repeated-bout slowing (Bourgois et al., 2023) |
| **4-min recovery** across Bouts 1 → 2 → 3 (Lower fitness, `3.43 W/kg`) | Independent of $\text{CP}/\text{kg}$ | **`8.90 → 8.47 → 8.11 kJ`** | Captures aerobic-fitness scaling ($r \approx 0.7$, Lievens et al., 2024) |

---

### 3.2 Study 2 — Dual-Mechanism Durability: Fueling vs. High-Intensity Work

Three 3.5-hour stages matched to the **exact same total external work (`2,640.6 kJ`, `37.7 kJ/kg`)** were simulated for a 70 kg athlete ($\text{CP}_0 = 300\text{ W}$, $W'_0 = 19.0\text{ kJ}$, fresh 5-min maximal power = **`363.3 W`**):

1. **Steady · 90 g/h carbs:** 202 W baseline (`< LT1 = 220 W`) with three 10-min climbs at 255 W, well fueled.
2. **Attacks · 90 g/h carbs:** identical total kJ and 90 g/h fueling, redistributed into twelve 2-min severe attacks (~390 W) with easy spinning between attacks.
3. **Steady · fasted (0 g/h):** identical power trace to (1), with no exogenous carbohydrate intake.

![Dual-mechanism durability separating glycogen balance from neuromuscular work](figures/fig06-dual-durability-fueling.svg)

| 3.5 h Iso-Work Scenario (`37.7 kJ/kg`) | End Glycogen $G$ (g) | High-Intensity $E_{\text{hi}}$ ($\text{kJ}\cdot\text{kg}^{-1}$) | End $\text{CP}$ (W) | End 5-min Power (W) | Change vs. Fresh (`363.3 W`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Steady · 90 g/h carbs** | `324.2` | `6.6` | `295.7` | **`355.8`** | `-2.1%` |
| **Attacks · 90 g/h carbs** | `296.0` | **`22.4`** | `285.6` | **`338.6`** | `-6.8%` |
| **Steady · fasted (0 g/h)** | **`50.3`** *(< 180 g)* | `9.4` | **`260.3`** | **`304.4`** | **`-16.2%`** |

Under Research Note 01's single-axis `total_kj_kg` durability model, all three rides sit at the exact same `37.7 kJ/kg` coordinate. Separating glycogen balance from severe-domain neuromuscular work diagnoses **why** power fell: eating 90 g/h preserved `+51.4 W` of late-race 5-minute power on the exact same steady course, while 24 minutes of severe-domain attacks still cost `-17.2 W` of neuromuscular durability even with full glycogen stores.

---

### 3.3 Study 3 — Hierarchical Bayesian Calibration and Ramp-Slope Bias

We evaluated a ground-truth athlete (`LT1 = 200 W`, `LT2 / MLSS = 256 W`, `CP = 268 W`, `pVO2max = 315 W`) across four observation regimes, including the real-world mistake of treating peak power from a steep `45 W/min` ramp (`PPO = 352 W`, +11.7% overshoot consistent with Azevedo et al., 2023) as an unbiased `pVO2max` anchor.

![Hierarchical Bayesian observable-anchor calibration and ramp-slope bias](figures/fig07-bayesian-observable-calibration.svg)

| Calibration Regime | `LT1` (Truth `200 W`) | `LT2 / MLSS` (Truth `256 W`) | `CP` (Truth `268 W`) | `pVO2max` (Truth `315 W`) |
| --- | :---: | :---: | :---: | :---: |
| **Naive `45 W/min` ramp only** (`PPO = 352 W`) | `211.7 ± 22.7` | **`278.6 ± 18.2`** *(+22.6 W)* | **`291.7 ± 16.6`** *(+23.7 W)* | **`352.0 ± 6.0`** *(+37.0 W)* |
| **Tier 1 · Power-only** (`CP = 266 ± 8 W`) | `193.1 ± 20.1` | `254.0 ± 11.8` | `266.0 ± 8.0` | `320.5 ± 21.5` |
| **Tier 2 · + Wearable $\dot{V}_E$** (`VT1/VT2`) | **`195.3 ± 6.6`** | **`251.4 ± 6.9`** | `264.8 ± 6.8` | `319.1 ± 20.9` *(honestly wide)* |
| **Tier 3 · + Lab Lactate & CPET** | **`200.7 ± 3.9`** | **`255.0 ± 3.7`** | **`266.0 ± 5.9`** | **`316.3 ± 4.9`** |

Two operational results stand out:

1. **Steep-ramp contamination:** scaling zones downward from an uncorrected `45 W/min` ramp `PPO` inflates `LT2` by `+22.6 W` and `CP` by `+23.7 W`—pushing prescribed "threshold" work well into the severe domain.
2. **Exact value of continuous wearable $\dot{V}_E$:** adding a standardized Tymewear ramp (`Tier 2`) cuts `LT1` uncertainty by **67%** (`±20.1 → ±6.6 W`) and `LT2` uncertainty by **42%** (`±11.8 → ±6.9 W`), while leaving `pVO2max` uncertainty transparently broad (`±20.9 W`) because a chest strap does not measure $\dot{V}\text{O}_2$.

---

### 3.4 Study 4 — Continuous Ventilation Domain Drift and 3-Domain Load vs. Coggan TSS

First, we simulated a 3.5-hour steady endurance ride held at **210 W** (below fresh `LT1 = 220 W`) in warm conditions (`6.5%` thermal drift, Bourgois et al., 2023) with light fueling (`20 g/h`). Second, we constructed three standard cycling sessions tuned to **identical Coggan TSS (~114–115 TSS at FTP = 286 W)** and compared their 3-domain physiological load profiles.

![Continuous ventilation domain drift and 3-domain load vs Coggan TSS](figures/fig08-dynamic-ve-domains-and-load.svg)

#### Hidden domain drift during "Zone 2 power" riding
- **Static power classification:** **`0.0 min` Heavy** (210 W remains below fresh `LT1 = 220 W` for all 210 minutes).
- **Live $\dot{V}_E$ classification:** ventilation starts at `62.3 L/min` (below `VT1 = 64.6 L/min`), crosses `VT1` at **`83.9 min`**, and climbs to `77.6 L/min` by the finish (**`+24.5%` `VE:Power` decoupling**)—exposing **`126.1 min` (> 2 hours) of hidden Heavy-domain strain**.

#### Iso-TSS workout comparison (`FTP = 286 W`)

| Workout | Coggan TSS | Moderate (`1×`) | Heavy (`2.5×`) | Severe (`6×`) | 3-Domain Total Load | Primary Physiological Stimulus |
| --- | ---: | :---: | :---: | :---: | ---: | --- |
| **Long Easy Base (2.3 h)** | `114.7` | `138 min` (`138 u`) | `0 min` (`0 u`) | `0 min` (`0 u`) | `138 u` | Mitochondrial volume, capillarization, low autonomic cost |
| **Heavy Tempo Block (1.63 h)** | `113.5` | `30 min` (`30 u`) | `68 min` (`170 u`) | `0 min` (`0 u`) | `200 u` | Lactate clearance / fractional utilization, high glycogen cost |
| **6×5 min VO2max (1.4 h)** | `114.6` | `55 min` (`55 u`) | `0 min` (`0 u`) | `30 min` (`180 u`) | `235 u` | Maximal oxygen uptake & severe-domain $W'$, high recovery demand |

Coggan's scalar TSS treats all three rides as interchangeable (`~114.5 TSS`). Separating them into three domain channels preserves both **what adapts** and **how much recovery is required**.

---

### 3.5 Study 5 — Connecting Back to the MMP Curve and Component Observability

Evaluating $P_{\text{MMP}}(t)$ across `1 s – 4 h` for the 70 kg reference athlete ($\text{CP}_0 = 300\text{ W}$, $W'_{\text{fast}} = 4.5\text{ kJ}$, $W'_{\text{slow}} = 14.5\text{ kJ}$, $P_{\max,\text{fast}} = 1020\text{ W}$, $P_{\max,\text{slow}} = 350\text{ W}$, $\tau_{\text{aero}} = 24.7\text{ s}$) under both race fueling (`90 g/h`) and fasted (`0 g/h`) conditions produces a physiologically realistic power–duration profile whose pathway shares closely reproduce Gastin (2001)—crossing **50% aerobic / 50% anaerobic at `81.1 s`**.

![Mean Maximal Power decomposition and component observability from 1 second to 4 hours](figures/fig09-mmp-component-observability.svg)

| Duration | Fueled MMP (`90 g/h`) | Fasted MMP (`0 g/h`) | $W'_{\text{fast}}$ (PCr) | $W'_{\text{slow}}$ (Glycolytic) | Aerobic (Meyer RC) | Primary Parameter Observed |
| --- | ---: | ---: | :---: | :---: | :---: | --- |
| **1 s** | `1054.7 W` | `1054.7 W` | `912.7 W` (`86.5%`) | `136.1 W` (`12.9%`) | `6.0 W` (`0.6%`) | Peak neuromuscular $P_{\max,\text{fast}}$ |
| **5 s** | `941.3 W` | `941.3 W` | `610.2 W` (`64.8%`) | `302.6 W` (`32.2%`) | `28.4 W` (`3.0%`) | $P_{\max,\text{fast}}$ & $W'_{\text{fast}}$ turnover |
| **15 s** | `658.6 W` | `658.6 W` | `290.0 W` (`44.0%`) | `293.5 W` (`44.6%`) | `75.1 W` (`11.4%`) | $W'_{\text{fast}}$ / $W'_{\text{slow}}$ handoff |
| **30 s** | `525.2 W` | `525.2 W` | `149.8 W` (`28.5%`) | `249.0 W` (`47.4%`) | `126.3 W` (`24.1%`) | Peak glycolytic shoulder ($W'_{\text{slow}}$) |
| **1 min** | `447.3 W` | `447.3 W` | `75.0 W` (`16.8%`) | `184.9 W` (`41.3%`) | `187.4 W` (`41.9%`) | Aerobic–anaerobic transition (`50/50` @ `81 s`) |
| **3 min** | `363.4 W` | `363.4 W` | `25.0 W` (`6.9%`) | `79.5 W` (`21.9%`) | `258.9 W` (`71.2%`) | Total $W'$ + $\text{CP}$ curvature |
| **5 min** | `338.6 W` | `338.6 W` | `15.0 W` (`4.4%`) | `48.3 W` (`14.3%`) | `275.3 W` (`81.3%`) | Field MAP / ~`pVO2max` neighborhood |
| **20 min** | `309.7 W` | `309.7 W` | `3.8 W` (`1.2%`) | `12.1 W` (`3.9%`) | `293.8 W` (`94.9%`) | Critical Power ($\text{CP}$) asymptote |
| **1 h** | `293.6 W` | `293.6 W` | `1.2 W` (`0.4%`) | `4.0 W` (`1.4%`) | `288.3 W` (`98.2%`) | Heavy/severe endurance ceiling (~`LT2`/`MLSS`) |
| **2 h** | **`278.3 W`** | `259.2 W` | `0.6 W` (`0.2%`) | `2.0 W` (`0.7%`) | `275.6 W` (`99.1%`) | Glycogen durability onset (`+19.1 W` fueled) |
| **4 h** | **`239.6 W`** | `218.7 W` | `0.3 W` (`0.1%`) | `1.0 W` (`0.4%`) | `238.2 W` (`99.4%`) | Prolonged dual durability (`+20.9 W` fueled) |

#### What the fresh MMP curve observes vs. what stays hidden

- **Directly observable from MMP alone:** `1–15 s` identifies $P_{\max}$ and $W'_{\text{fast}}$; `20 s–3 min` identifies the glycolytic $W'_{\text{slow}}$ shoulder; `3–30 min` separates $\text{CP}$ from total $W'$; and `1–4 h` (especially comparing fueled vs. under-fueled long efforts or after-work curves) reveals prolonged durability.
- **Unobservable from a fresh MMP curve alone (why Layers 3 & 4 are mandatory):**
  1. **`LT1` (`220 W`):** sits *below* the entire `1 s – 2 h` maximal curve—requiring blood lactate, wearable $\dot{V}_E$ (`VT1`), or submaximal HR/gas exchange to locate accurately.
  2. **$\dot{V}\text{O}_{2\max}$ vs. Gross Efficiency ($\text{GE}$):** MMP only sees their mechanical product in watts; CPET gas exchange is required to separate them.
  3. **Reconstitution rates ($\tau_{\text{fast}}, \tau_{\text{slow}}$) and in-ride drift:** fresh MMP measures single-bout exhaustion, not recovery between repeated surges or real-time thermal/glycogen drift during submaximal riding.

---

## 4. Direct Benchmark Replication of Research Note 01

To compare v2 apples-to-apples against Research Note 01, we replicated all three flagship experiments from the first paper—parameter sensitivity (`Fig. 1`), three 70 kg rider archetypes (`Fig. 2`), and the exact 2.5-hour simulated road race (`Fig. 4`)—alongside the progressive calibration comparison already presented in Study 3.3 (`Fig. 3`).

### 4.1 One-at-a-Time Parameter Sensitivity on the v2 MMP Curve

Repeating Research Note 01's sensitivity sweep across the six core v2 MMP parameters confirms clean duration separation without needing an arbitrary logarithmic fade constant $A$:

![One-at-a-time parameter sensitivity of the v2 MMP model](figures/fig10-v2-parameter-sensitivity.svg)

- **$P_{\max,\text{fast}}$ (`700 → 1400 W`)** shifts only the `1–15 s` neuromuscular peak.
- **$W'_{\text{fast}}$ (`2.5 → 7.5 kJ`)** controls the `5–30 s` sprint carry, while **$W'_{\text{slow}}$ (`9.0 → 22.0 kJ`)** governs the `30 s – 10 min` severe-domain shoulder—cleanly splitting what Paper 1 collapsed into a single $W'$ tank.
- **$\text{CP}_0$ (`250 → 350 W`)** lifts the entire `3 min – 4 h` endurance curve *and* accelerates Meyer's oxidative turn-on $\tau_{\text{aero}}$.
- **On-bike carbohydrate fueling (`0 → 45 → 90 g/h`)** acts selectively beyond ~90 min (glycogen durability), while **neuromuscular decay $k_{\text{nm}}$ (`0.0010 → 0.0045`)** bends the `45 min – 4 h` ceiling independently of fuel stores.

---

### 4.2 Three 70 kg Rider Archetypes Under the v2 Model

Replicating Research Note 01's **Sprinter**, **All-rounder**, and **Climber / Diesel** (`70 kg`, matching Paper 1's $\text{CP} = 255 / 295 / 330\text{ W}$ and total $W' = 27.0 / 18.5 / 11.5\text{ kJ}$) highlights three emergent physiological differences that Paper 1's static model could not express:

![Three 70 kg rider archetypes under the v2 model](figures/fig11-v2-rider-archetypes.svg)

| Metric | Sprinter | All-rounder | Climber / Diesel |
| --- | ---: | ---: | ---: |
| Critical Power $\text{CP}_0$ (W) | `255` | `295` | **`330`** |
| Two-compartment reserve $W'_{\text{fast}} + W'_{\text{slow}}$ (kJ) | **`7.0 + 20.0`** (`27.0`) | `4.5 + 14.0` (`18.5`) | `2.8 + 8.7` (`11.5`) |
| 1 s / 5 min MMP (W) | **`1436`** / `322` | `1078` / `332` | `747` / **`343`** |
| **50/50 aerobic–anaerobic crossover** (s) | **`135.4 s`** | `83.5 s` | **`51.6 s`** |
| Fitness-scaled recovery $\tau_{\text{fast}}$ / $\tau_{\text{slow}}$ (s) | `27.2` / `291.4` | `24.9` / `259.3` | **`23.3`** / **`237.1`** |
| 4 h MMP: **Fueled (`90 g/h`) vs. Fasted (`0 g/h`)** (W) | `218.4` vs. `188.3` (`−30.1 W`) | `239.8` vs. `223.2` (`−16.6 W`) | **`260.6` vs. `255.0`** (`−5.6 W`) |

1. **Aerobic crossover shifts by > 2.5× across archetypes:** the Climber hits 50% aerobic supply at **`51.6 s`**, whereas the Sprinter stays predominantly anaerobic past two minutes (**`135.4 s`**).
2. **Recovery kinetics differentiate riders automatically:** the Climber's higher $\text{CP}/\text{kg}$ accelerates slow metabolic reconstitution (`237.1 s` vs. `291.4 s` for the Sprinter).
3. **Emergent fueling sensitivity:** because the Climber's high `LT1` (`258 W`) keeps 4-hour riding heavily fat-oxidative, riding fasted costs only **`−5.6 W`** at 4 h—whereas the Sprinter's lower `LT1` (`185 W`) forces heavier carbohydrate combustion and a **`−30.1 W`** fasted collapse.

---

### 4.3 Exact Replication of Research Note 01's 2.5-Hour Road Race (`v1` vs. `v2`)

Running the **exact same 9,000-second road race** from Research Note 01 (`2,071.1 kJ`, 210 W base, 248 W mid-race tempo, 5-min 0 W descent, and four severe climbs of 345–380 W) compares Paper 1's single-axis/Skiba model directly against v2 under race fueling (`90 g/h`) and under-fueling (`15 g/h`):

![Direct replication of Paper 1's 2.5 h road race comparing v1 and v2](figures/fig12-v1-vs-v2-road-race.svg)

| Model / Scenario (`2,071.1 kJ` race) | End $\text{CP}$ (W) | End Glycogen $G$ (g) | Climb 4 Entry $W'$ (kJ) | Min $W'_{\text{bal}}$ (kJ) | Seconds Depleted on Climb 4 (`W' = 0`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Paper 1 (v1 · Skiba + single-axis `E > LT1`)** | `287.4` | *(not modeled)* | `15.19` | `1.26` | `0 s` *(fuel-blind)* |
| **Paper 2 (v2 · Race-fueled `90 g/h`)** | **`286.0`** | **`267.6`** *(> 180 g)* | `13.01` | `0.00` | `22 s` *(right at top)* |
| **Paper 2 (v2 · Under-fueled `15 g/h`)** | **`273.9`** *(−12.1 W)* | **`106.8`** *(< 180 g)* | `12.86` | `0.00` | **`37 s`** *(early crack)* |

Two structural improvements over Paper 1 are immediately visible in Figure 8:

1. **Sharper post-climb bounce-back on Climbs 1–3:** immediately after each attack ends, v2's $W'_{\text{fast}}$ (PCr) compartment jumps upward rapidly during the first 60–90 s before transitioning into the slower metabolic recovery slope—whereas Paper 1's Skiba single-tank curve climbs slowly and uniformly.
2. **Fueling changes the final-hour outcome on the exact same watts:** Paper 1 produces one identical curve regardless of whether the cyclist ate anything during the race. Under v2, riding at `90 g/h` keeps glycogen safely above $G_{\text{crit}}$ (`267.6 g`) and preserves late-race $\text{CP}$ (`286.0 W`), whereas eating only `15 g/h` drains glycogen to `106.8 g`, drops $\text{CP}$ by an extra `−12.1 W` (`273.9 W`), and causes the rider to crack significantly earlier on the decisive final climb (`37 s` vs. `22 s` depleted).

---

## 5. Practical Calibration and Training-Plan Guide (Model 2)

### 5.1 What Data to Collect Across Tiers (What Model 2 Adds Beyond Model 1)

Model 2 uses the same baseline power tests as Model 1, plus three lightweight field inputs (**repeated sprints**, **coarse ride carb tags**, and **continuous wearable $\dot{V}_E$**) that directly observe the compartments, fueling durability, and live domain drift hidden from a static power curve.

| Tier | Standardized Data & Protocol | Model 2 Parameters Identified | Guardrails & Limits |
| --- | --- | --- | --- |
| **Tier 1 · Power + Fueling Tags** | Morning weight; **`2 × 15 s` fresh sprints** (**8–10 min easy active spin** between reps); on a **separate day**, **`4–5 × 10 s` repeated sprints with 60 s easy rest**; fresh `3–5 min` and `12–20 min` maximal efforts (separate days); normal `2.5–4 h` rides tagged with **approximate carb intake** (`~0` water-only, `~35` light, or `~90 g/h` race-fueled). | $\text{CP}$, $P_{\max,\text{fast}}$, **$W'_{\text{fast}}$ vs. $W'_{\text{slow}}$** & recovery verification ($\tau_{\text{fast}}, \tau_{\text{slow}}$), plus **dual durability** separating glycogen collapse ($G < G_{\text{crit}}$) from severe neuromuscular decay ($E_{\text{hi}}$). | Fresh MMP alone still leaves `LT1` (`±20 W`) and `pVO2max` (`±22 W`) honestly wide; never infer `LT1` from power alone. |
| **Tier 2 · Continuous Wearable $\dot{V}_E$ + HR** *(e.g. Tymewear)* | **Standardized indoor $\dot{V}_E$ ramp** (same trainer, same posture on hoods, `+15–20 W` every 2–3 min) **plus** wearing the strap on every ride. | Bayesian posterior update cutting `LT1` SD by **~67%** and `LT2` SD by **~42%**; sets live $\dot{V}_{E,\text{VT1}}$ & $\dot{V}_{E,\text{VT2}}$ ceilings for **dynamic 3-domain tracking**, **`VE:Power` decoupling**, and **3-domain load**. | Never auto-update `VT1/VT2` from standing/bumpy outdoor segments; remember a chest strap does **not** directly measure $\dot{V}\text{O}_{2\max}$ or RER (`pVO2max` stays wide). |
| **Tier 3 · Lab Lactate / CPET** *(1–2× / year, optional)* | **3–4 min blood lactate step test** + optional **single fresh 15 s sprint** ($\Delta\text{La}$ with fixed $t_{\text{alac}} = 3.5\text{ s}$; wait **≥ 20–30 min easy spin** and confirm `< 1.5 mmol/L` before any second attempt) and/or **slow-step / verified CPET** (`25 W/3 min` or `40 W/4 min`). | Tightens all four Bayesian anchors (`LT1, LT2, CP, pVO2max` to `±4–6 W`), separates $\dot{V}\text{O}_{2\max}$ from `GE`, and calibrates wearable $\dot{V}_E$ bias (Gouw et al., 2022). | Never feed steep ramp `PPO` (`30–45 W/min`) as unbiased `pVO2max` (Azevedo et al., 2023); keep protocol tags explicit. |

**Protocol notes on fueling tags and sprint rest:**
- *Why log different carb intakes (`0 / 35 / 90 g/h`):* You do **not** need artificial fasted durability tests—simply tag the normal rides the athlete already performs. Race-fueled rides (`80–90 g/h`, keeping $G > G_{\text{crit}}$) isolate **neuromuscular durability ($k_{\text{nm}}$)** without fueling noise, while lightly fueled rides (`0–35 g/h`) reveal **glycogen durability** and how many late-race watts race fueling buys for that individual. Run any deliberate late-ride durability test race-fueled (`80–90 g/h`).
- *Why the two sprint protocols use opposite rest lengths:* Fresh `15 s` sprints push blood lactate to ~6–10 mmol/L (peaking 3–7 min *after* the sprint) and residual $\text{H}^+$ inhibits glycogen phosphorylase (Parolin et al., 1999)—so allow **8–10 min easy active spinning** (~30–40% CP) for power-only `15 s` repeats (**≥ 20–30 min** until `< 1.5 mmol/L` if measuring `VLamax`). By contrast, the separate-day `4–5 × 10 s (60 s rest)` check uses **deliberately incomplete rest** so PCr ($W'_{\text{fast}}$, $\tau_{\text{fast}} \approx 25\text{ s}$) rebounds ~75–85% while slow glycolytic fatigue ($W'_{\text{slow}}$, $\tau_{\text{slow}} \approx 260\text{ s}$) barely clears (~15–20%).

**Re-testing cadence:** Passively monitor MMP, `VE:Power` decoupling, and 3-domain load on **every ride**; repeat one standardized indoor $\dot{V}_E$ or field CP check every **6–8 weeks**; reserve lab CPET/lactate for **1–2×/year**.

### 5.2 Diagnosing Limiters in Model 2

| Model 2 Signal | Mechanistic Diagnosis | Targeted Intervention |
| --- | --- | --- |
| Late-ride `CP`/`W′` collapse with **$G < 180\text{ g}$** (`< 40 g/h` eaten) | **Fueling / Glycogen limiter** (not necessarily poor fitness) | Train gut intake to **`60–90 g/h`** on long rides + expand `< VT1` volume to raise `LT1` and spare glycogen |
| Late-ride collapse *despite* **$G > 250\text{ g}$** (`80–90 g/h`) & high **$E_{\text{hi}}$** | **Neuromuscular / high-intensity durability limiter** | Add **fatigued threshold/severe sessions** after `2–2.5 h` (`> 20 kJ/kg`) practicing race fueling |
| Live $\dot{V}_E$ crosses $\dot{V}_{E,\text{VT1}}$ mid-ride during "Zone 2 power" (`VE:Power` drift `> +10%`) | **Hidden Heavy-domain drift** (heat, fatigue, or weak aerobic durability) | Pace Domain 1 strictly by **live $\dot{V}_E \le \dot{V}_{E,\text{VT1}}$ ceiling** instead of fixed watts; improve cooling & base volume |
| Fast collapse on repeated climbs/surges despite strong 5-min MMP | **Slow $W'_{\text{slow}}$ reconstitution ($\tau_{\text{slow}}$)** or small **$W'_{\text{fast}}$** | **Over-unders** (`2 m @ 105% CP / 2 m @ 88% LT2`), `30/30s`–`40/20s` repeats, and raising `CP/kg` (which speeds both $\tau_{\text{fast}}$ & $\tau_{\text{slow}}$) |
| High `pVO2max` with low `LT2 / pVO2max` vs. high `LT2 / pVO2max` (`> 85%`) | **Utilization limiter** (Sprinter) vs. **Ceiling limiter** (Diesel) | Sprinter: high `< VT1` volume + Heavy `LT1–LT2` blocks; Diesel: Severe `> CP` VO2max intervals + short `W′_fast` sprints |

### 5.3 Building and Steering a Training Plan with Dynamic Domains & 3-Domain Load

1. **Pace easy days internally, hard days externally:**
   - **Domain 1 (Moderate, `< VT1`):** Cap live breathing at **$\dot{V}_E \le \dot{V}_{E,\text{VT1}}$** (and HR `< VT1`), automatically reducing watts on hot, depleted, or fatigued days so base rides stay genuinely moderate.
   - **Domains 2 & 3 (Heavy `LT1–LT2` & Severe `> CP`):** Pace intervals by **power** anchored to Bayesian `(LT1, LT2, CP)`, then verify post-ride that Domain 3 intervals actually drove $\dot{V}_E > \dot{V}_{E,\text{VT2}}$.
2. **Budget weekly load across 3 separate channels instead of scalar TSS:**
   - Track weekly **`Moderate (1×)`**, **`Heavy (2.5×)`**, and **`Severe (6×)`** load units independently (remember Study 3.4: three `~115 TSS` workouts yield `138 u` Moderate vs. `200 u` Heavy vs. `235 u` Severe!).
   - Keep **Polarized** (high Moderate, near-zero Heavy, 2 Severe days/wk) for Base/VO2max blocks and Diesel profiles; shift to **Pyramidal** (high Moderate, 1–2 Heavy/durability blocks, 1 Severe/race-specific day) in the final 4–6 weeks before road races, gran fondos, or TTs.
3. **Weekly microcycle & 12-week 3:1 rhythm (8–12 h/week example):**
   - **Mon:** Off / `45 min` recovery (`< VT1`). **Tue:** Quality #1 — Severe VO2max (`4–6 × 4–5 min` @ `105–112% CP` or `30/15s`). **Wed:** `1.5–2 h` strictly `< VT1` $\dot{V}_E$ ceiling. **Thu:** Quality #2 — Heavy sub-threshold (`3 × 15–20 min` @ `90–98% LT2`) or over-unders (`W′` recovery). **Fri:** Off / easy spin. **Sat:** `2.5–4 h` Long Durability Ride (`< VT1`, optionally finishing with `2 × 12 min` Heavy/Severe after 2 h at `80–90 g/h` carbs). **Sun:** `1.5–2.5 h` strictly `< VT1` (or rest if readiness flags fire).
   - Run **3 progressive load weeks + 1 recovery week** (`−35–45%` volume) across Base (W1–4) → Limiter Build (W5–8 + re-test) → Event Specificity (W9–11) → Taper (W12, `−40–50%` volume with 2 short openers).
4. **Proactive daily steering:** Swap any scheduled Domain 2/3 session for an easy `< VT1` spin or rest day whenever **two or more** flags appear simultaneously: baseline **`VE:Power` or `HR:Power` elevated `+5–10%`** above its 30-day average at standard Domain 1 power, easy wattage feeling like Heavy breathing (high RPE), or two consecutive missed quality targets / poor sleep.

---

## 6. Methodological Limits and Practical Adoption Path

1. **Identifiability of the $W'_{\text{fast}} / W'_{\text{slow}}$ split:** Power–duration curves alone constrain total $W' = W'_{\text{fast}} + W'_{\text{slow}}$ tightly, while separating the fast share requires either sprint-interval telemetry (short sprints separated by 45–90 s rest) or a physiological prior tied to $P_{\max}$ and lean muscle mass (~20–30% of $W'$).
2. **Fueling and glycogen initialization:** Tracking $G(s)$ accurately requires knowing (or estimating) pre-ride glycogen status ($G_0$) and approximate on-bike carbohydrate intake ($\dot{C}_{\text{exo}}$). Even a coarse rider log (`fasted / light / race-fueled: 0 / 40 / 90 g/h`) yields a large gain over ignoring fueling altogether.
3. **Chest-wall ventilation artifacts outdoors:** Wearable $\dot{V}_E$ straps shift with riding posture (hoods vs. aero drops vs. standing), talking, drinking, and road chatter. Standardized indoor threshold tests and posture/steady-state filtering remain essential before trusting outdoor `VE:Power` trends.
4. **Progressive implementation in `trainhard`:** All four upgrades remain backwards-compatible with the 3-level progressive philosophy of Research Note 01—power-only users immediately benefit from the 2-compartment $W'$ solver and 3-domain load; fueling tags unlock dual durability; and wearable $\dot{V}_E$ or lab tests tighten the Bayesian anchor posterior without requiring invasive measurements.

---

## 7. Reproducibility and References

### Reproducing all figures and numerical tables

```bash
pixi run python research/scripts/generate_observable_physiology_figures.py
```

### References

- Azevedo, R. A., Fleitas-Paniagua, P. R., Trpcic, M., Iannetta, D., Millet, G. Y., & Murias, J. M. (2023). Different ramp-incremental slopes elicit similar $\dot{V}\text{O}_{2\max}$ and fatigability profiles in females and males despite differences in peak power output. *Journal of Applied Physiology*, 135(1), 109–120. `doi:10.1152/japplphysiol.00090.2023`
- Black, M. I., Skiba, P. F., Wylie, L. J., Lewis, J., Jones, A. M., & Vanhatalo, A. (2023). Accounting for dynamic changes in the power-duration relationship improves the accuracy of $W'$ balance modeling. *Medicine & Science in Sports & Exercise*, 55(2), 235–244. `doi:10.1249/MSS.0000000000003039`
- Bourgois, G., Mucci, P., Boone, J., Colosio, A. L., Bourgois, J. G., Pogliaghi, S., & Caen, K. (2023a). Critical power, $W'$ and $W'$ reconstitution in women and men. *European Journal of Applied Physiology*, 123(12), 2791–2801. `doi:10.1007/s00421-023-05268-3`
- Bourgois, G., Mucci, P., Caen, K., Colosio, A. L., Kerckhove, M., Bourgois, J. G., Pogliaghi, S., & Boone, J. (2023b). Effect of acute heat exposure on the determination of critical power and $W'$ in women and men. *European Journal of Sport Science*, 23(12), 2425–2434. `doi:10.1080/17461391.2023.2240748`
- Chorley, A., Bott, R. P., Marwood, S., & Lamb, K. L. (2020). Physiological and anthropometric determinants of critical power, $W'$ and the reconstitution of $W'$ in trained and untrained male cyclists. *European Journal of Applied Physiology*, 120(11), 2349–2359.
- Chorley, A., Marwood, S., & Lamb, K. L. (2022). Bi-exponential modelling of $W'$ reconstitution kinetics in trained cyclists. *European Journal of Applied Physiology*, 122, 677–689.
- Clark, I. E., Vanhatalo, A., Thompson, C., Wylie, L. J., Bailey, S. J., Kirby, B. S., Wilkins, B. W., & Jones, A. M. (2019a). Changes in the power-duration relationship following prolonged exercise: estimation using conventional and all-out protocols and relationship with muscle glycogen. *American Journal of Physiology-Regulatory, Integrative and Comparative Physiology*, 317(1), R59–R67. `doi:10.1152/ajpregu.00031.2019`
- Clark, I. E., Vanhatalo, A., Thompson, C., Joseph, C., Black, M. I., Blackwell, J. R., Wylie, L. J., Tan, R., Bailey, S. J., Wilkins, B. W., Kirby, B. S., & Jones, A. M. (2019b). Dynamics of the power-duration relationship during prolonged endurance exercise and influence of carbohydrate ingestion. *Journal of Applied Physiology*, 127(3), 726–736. `doi:10.1152/japplphysiol.00207.2019`
- Faude, O., Ledergerber, R., Meyer, T., Roecker, K., & Königstein, K. (2026). Lactate thresholds in sports medicine—an updated physiological perspective on endurance exercise. *German Journal of Sports Medicine*, 77, 11–16. `doi:10.5960/dzsm.2026.683`
- Gouw, A. H., Van Guilder, G. P., Cullen, G. G., & Dalleck, L. C. (2022). Is the Tyme Wear smart shirt reliable and valid at detecting personalized ventilatory thresholds in recreationally active individuals? *International Journal of Environmental Research and Public Health*, 19(3), 1147. `doi:10.3390/ijerph19031147`
- Leo, P., Mateo-March, M., Giorgi, A., Muriel, X., Javaloyes, A., Barranco-Gil, D., Pallarés, J. G., Lucia, A., Mujika, I., & Valenzuela, P. L. (2024). The influence of high-intensity work on the record power profile of Under-23, Pro Team, and World Tour cyclists. *International Journal of Sports Physiology and Performance*, 19(6), 545–549. `doi:10.1123/ijspp.2023-0451`
- Lievens, M., Ghijs, M., Bourgois, J. G., Vermeire, K. M., Bourgois, G., Colosio, A. L., Boone, J., & Caen, K. (2024). Characterizing the exponential profile of $W'$ recovery following partial depletion. *Medicine & Science in Sports & Exercise*, 56(9), 1770–1781. `doi:10.1249/MSS.0000000000003468`
- Luttikholt, H., & Jones, A. M. (2022). Effect of protocol on peak power output in continuous incremental cycle exercise tests. *European Journal of Applied Physiology*, 122(3), 757–768. `doi:10.1007/s00421-021-04880-5`
- Meyer, R. A. (1988). A linear model of muscle respiration explains monoexponential phosphocreatine changes. *American Journal of Physiology-Cell Physiology*, 254(4), C548–C553. `doi:10.1152/ajpcell.1988.254.4.C548`
- Micheli, L., Lucertini, F., Grossi, T., Pogliaghi, S., Keir, D. A., & Ferri Marini, C. (2025). Analysis of the factors influencing the proximity and agreement between critical power and maximal lactate steady state: a systematic review and meta-analyses. *PeerJ*, 13, e19060.
- Parolin, M. L., Chesley, A., Matsos, M. P., Spriet, L. L., Jones, N. L., & Heigenhauser, G. J. (1999). Regulation of skeletal muscle glycogen phosphorylase and PDH during maximal intermittent exercise. *American Journal of Physiology-Endocrinology and Metabolism*, 277(5), E890–E900. `doi:10.1152/ajpendo.1999.277.5.E890`
- Quittmann, O. J. (2026). Maximal lactate accumulation rate ($\dot{c}\text{La}_{\max}$): current evidence and future directions for exercise testing and training. *European Journal of Applied Physiology*, 126, 1–36. `doi:10.1007/s00421-025-06022-7`
- Rossiter, H. B., Ward, S. A., Doyle, V. L., Howe, F. A., Griffiths, J. R., & Whipp, B. J. (1999). Inferences from pulmonary $\text{O}_2$ uptake with respect to intramuscular [phosphocreatine] kinetics during moderate exercise in humans. *The Journal of Physiology*, 518(3), 921–932. `doi:10.1111/j.1469-7793.1999.0921p.x`
- Seiler, S. (2010). What is best practice for training intensity and duration distribution in endurance athletes? *International Journal of Sports Physiology and Performance*, 5(3), 276–291. `doi:10.1123/ijspp.5.3.276`
- Skiba, P. F., & Clarke, D. C. (2021). The $W'$ balance model: mathematical and methodological considerations. *International Journal of Sports Physiology and Performance*, 16(11), 1561–1572. `doi:10.1123/ijspp.2021-0205`
