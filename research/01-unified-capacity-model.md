# A Progressively Calibrated Unified Model of Cycling Capacity, Metabolic Thresholds, and Durability

**Research Note 01** · *Sport Science Notes* · Companion technical note to `trainhard.analytics`

---

## Abstract

Cycling performance spans four orders of magnitude in duration—from a 1-second maximal sprint to a 4-hour endurance ride—and shifts substantially as work accumulates within a ride. Standard coaching software typically estimates athlete thresholds through disconnected heuristics (`20-min × 0.95`, 2-parameter Critical Power, or log-linear Maximal Aerobic Power regressions) that neither agree across durations nor account for fatigue, metabolic substrate balance, or parameter uncertainty.

This note presents a **unified, progressively calibrated bioenergetic capacity model** combining:

1. an **omni-domain power–duration envelope** (Puchowicz et al., 2020) decomposed into **alactic (phosphocreatine)**, **lactic (glycolytic)**, and **aerobic (oxidative)** power contributions;
2. a **cellular metabolic solver** (Mader, 2003) linking maximal oxygen uptake ($\dot{V}\text{O}_{2\max}$), maximal glycolytic lactate production rate ($\text{VLamax}$), and gross cycling efficiency ($\text{GE}$) to lactate thresholds (`LT1`, `LT2`/`MLSS`), peak fat oxidation (`FatMax`), and carbohydrate oxidation;
3. a **durability surface** $P(t, E)$ capturing how Critical Power and severe-domain work capacity ($W'$) decay with cumulative work $E$ (expressed in $\text{kJ}\cdot\text{kg}^{-1}$, weighted by physiological domain when `LT1` is known); and
4. a **dynamic $W'$ balance simulator** coupling linear supra-threshold expenditure with exponential sub-threshold recovery (Skiba et al., 2012) under a fatigue-drifting aerobic ceiling $\text{CP}(E)$.

The model degrades gracefully across **three calibration levels**—*Level 1 (Power-only)*, *Level 2 (Threshold-anchored)*, and *Level 3 (Lab-calibrated)*—reporting explicit parameter uncertainties ($\pm 1\text{ SD}$) from the solver Jacobian. Four reproducible simulation studies quantify parameter sensitivity, compare rider archetypes, demonstrate identifiability gains from Level 1 to Level 3 on incomplete noisy field data, and illustrate fatigue-aware $W'$ balance over a simulated 2.5-hour road race.

---

## 1. Introduction and Motivation

Every pedal stroke draws on three energy-resynthesis pathways that operate **concurrently from the first second** rather than switching on sequentially (Gastin, 2001):

- **Alactic (phosphagen) supply:** rapid adenosine triphosphate (ATP) regeneration from intramuscular phosphocreatine ($\text{PCr}$) via creatine kinase ($\text{PCr} + \text{ADP} + \text{H}^+ \to \text{ATP} + \text{creatine}$). It delivers peak mechanical power over 1–15 s but has a small local capacity.
- **Lactic (glycolytic) supply:** breakdown of muscle glycogen or blood glucose into pyruvate and lactate ($\text{pyruvate} + \text{NADH} + \text{H}^+ \to \text{lactate}^- + \text{NAD}^+$). Lactate acts as both a redox valve that keeps glycolysis running and a transportable aerobic fuel—not the cause of muscular acidosis.
- **Aerobic (oxidative) supply:** complete oxidation of carbohydrate-derived pyruvate and fatty acids inside the mitochondrion, using oxygen as the final electron acceptor. It sustains virtually all energy demand beyond a few minutes, bounded by maximal oxygen uptake ($\dot{V}\text{O}_{2\max}$) and gross cycling efficiency ($\text{GE}$, the ratio of mechanical work at the pedals to total chemical energy expended, typically 20–25%).

### Why disconnected estimators fail

In practice, endurance profiling faces two persistent problems:

1. **Fragmented local models:** A 2-parameter Critical Power fit ($P(t) = \text{CP} + W'/t$) diverges to infinity as $t \to 0$ and predicts no fatigue beyond ~30 min. A `20-min × 0.95` field proxy assumes every athlete has the same anaerobic share at 20 min, systematically overestimating threshold in sprinters with large $W'$ and underestimating it in endurance specialists. A log-linear Maximal Aerobic Power regression (Pinot & Grappe, 2014) models the aerobic slope but cannot separate neuromuscular peak power from severe-domain anaerobic capacity.
2. **Parameter identifiability under sparse field data:** Real training logs rarely contain all-out maximal efforts across every duration (5 s, 1 min, 3 min, 12 min, 60 min) within the same 90-day window. Fitting a high-parameter physiological model to power data alone allows the optimizer to trade off $\text{CP}$ against $W'$, or $\dot{V}\text{O}_{2\max}$ against $\text{GE}$ and $\text{VLamax}$.

A pragmatic coaching model must therefore **work immediately with power-meter data alone**, **expose its own uncertainty** when efforts are sparse, and **tighten automatically** whenever field thresholds (`LT1`/`LT2` or `VT1`/`VT2`) or laboratory measurements (lactate step tests, cardiopulmonary exercise testing [CPET]) are supplied.

---

## 2. Mathematical Formulation

### 2.1 Omni-Domain Power–Duration Core and Three-System Decomposition

Following Puchowicz, Baker, and Clarke (2020), the fresh maximal mean power envelope $P_{\text{total}}(t)$ (in watts, W) at duration $t > 0$ (in seconds, s) is parameterized by four primary quantities $\theta = (\text{CP}, W', P_{\max}, A)$:

$$P_{\text{total}}(t) = \max\!\left(0,\; \text{CP} + \frac{W'_{\text{eff}}(t)}{t} - A \cdot \max\!\left(0,\; \ln\!\left(\frac{t}{T_{\text{CP}\max}}\right)\right)\right)$$

where the effective severe-domain work capacity $W'_{\text{eff}}(t)$ (in joules, J) smoothly caps instantaneous power at $P_{\max}$:

$$W'_{\text{eff}}(t) = W' \left(1 - \exp\!\left(-\frac{t\,(P_{\max} - \text{CP})}{W'}\right)\right)$$

and $T_{\text{CP}\max} = 1800\text{ s}$ (30 min) marks the onset of prolonged aerobic fade.

Each parameter carries a direct physiological meaning:

- **$\text{CP}$ (Critical Power, W):** the upper boundary of the *heavy* intensity domain—the highest power at which oxygen uptake ($\dot{V}\text{O}_2$), muscle $\text{PCr}$, and blood lactate can still stabilize (Poole et al., 2016). Note that $\text{CP}$ is physiologically distinct from and typically slightly above maximal lactate steady state ($\text{MLSS}$ / `LT2`, modeled here with $\text{MLSS} \approx 0.96\,\text{CP}$).
- **$W'$ ("W-prime", J or kJ):** the finite mechanical work sustainable above $\text{CP}$ before exhaustion (typically 10–30 kJ, or 150–400 J·kg⁻¹). Rather than a purely anaerobic ATP tank, $W'$ reflects coupled depletion of intramuscular $\text{PCr}$, anaerobic glycolysis, stored $\text{O}_2$, and accumulation of fatigue-inducing metabolites ($\text{P}_i$, $\text{H}^+$, extracellular $\text{K}^+$) up to a critical limit (Vanhatalo et al., 2010; Poole et al., 2016).
- **$P_{\max}$ (Peak neuromuscular power, W):** the limiting sprint ceiling as $t \to 0^+$ ($\lim_{t \to 0^+} P_{\text{total}}(t) = P_{\max}$).
- **$A$ (Endurance fade slope, W per natural-log unit of duration):** quantifies how rapidly sustainable power declines beyond 30 min due to glycogen depletion, neuromuscular fatigue, and thermoregulatory drift.

Because $W'_{\text{eff}}(t)/t$ is strictly decreasing in $t$ and $\ln(t / T_{\text{CP}\max})$ is strictly increasing beyond $T_{\text{CP}\max}$, $P_{\text{total}}(t)$ is **strictly monotonically non-increasing** for all $t > 0$.

#### Decomposing $P_{\text{total}}(t)$ into Alactic, Lactic, and Aerobic Shares

To visualize and profile energy-system contributions without breaking monotonicity or inflating $P_{\max}$, $P_{\text{total}}(t)$ is partitioned into three non-negative components satisfying $P_{\text{aero}}(t) + P_{\text{lac}}(t) + P_{\text{alac}}(t) \equiv P_{\text{total}}(t)$:

1. **Aerobic contribution ($P_{\text{aero}}$):** ramps with fitness-scaled primary $\dot{V}\text{O}_2$ kinetics ($\tau_{\text{aero}} = 25.0\,(4.2 / \text{CP}_{\text{rel}})^{0.6}\text{ s}$, grounded in Meyer's 1988 RC-circuit model of mitochondrial respiration, with optional direct CPET step-transition override) toward the faded aerobic ceiling:
   $$P_{\text{aero}}(t) = \min\!\left(P_{\text{total}}(t),\; \max\!\left(0,\; \text{CP} - A \max\!\left(0, \ln\!\frac{t}{T_{\text{CP}\max}}\right)\right)\!\left(1 - e^{-t/\tau_{\text{aero}}}\right)\right)$$
   This replaces a single universal `25 s` constant—differentiating a 3.6 W/kg sprinter ($\tau_{\text{aero}} \approx 27.2\text{ s}$) from a 4.7 W/kg climber ($\tau_{\text{aero}} \approx 23.3\text{ s}$).
2. **Total anaerobic remainder ($P_{\text{an}}$):** $P_{\text{an}}(t) = \max\!\left(0,\; P_{\text{total}}(t) - P_{\text{aero}}(t)\right)$, approaching $P_{\max}$ as $t \to 0^+$ and $W'/t$ in the severe domain ($2\text{–}20\text{ min}$).
3. **Alactic vs. Lactic split:** phosphagen dominance decays rapidly with $\tau_{\text{alac}} = 10\text{ s}$:
   $$P_{\text{alac}}(t) = P_{\text{an}}(t)\,e^{-t/\tau_{\text{alac}}}, \qquad P_{\text{lac}}(t) = P_{\text{an}}(t) - P_{\text{alac}}(t)$$

Effective alactic energy $E_{\text{alac}}$ (in kJ) is summarized as the alactic work delivered over a maximal 10-second sprint, bounded strictly below $W'$ ($0 < E_{\text{alac}} \le W'$). Maximal Aerobic Power ($\text{MAP}$, W) is evaluated along the unified curve at $T_{\text{MAP}}$ (the shortest duration in $[240, 420]\text{ s}$ where the aerobic share reaches at least 85%, typically ~5–6 min).

---

### 2.2 Cellular Metabolic Calibration (Mader, 2003)

When laboratory measurements are provided (Level 3), the model couples mechanical power to cellular ATP resynthesis using Mader's (2003) steady-state kinetics of oxidative phosphorylation and glycolysis.

#### Oxygen Cost and Gross Efficiency

Given body mass $m$ (kg) and steady-state mechanical power $P$ (W), oxygen uptake $\dot{V}\text{O}_2(P)$ (mL·min⁻¹) follows a linear cost relation:

$$\dot{V}\text{O}_2(P) = \dot{V}\text{O}_{2,\text{base}} + k_{\text{O}_2}\,P$$

When CPET stages are available ($\ge 2$ submaximal stages), $(\dot{V}\text{O}_{2,\text{base}}, k_{\text{O}_2})$ are fitted directly via bounded least squares, yielding measured gross efficiency at submaximal power $P$:

$$\text{GE} = \frac{60\,P}{e_{\text{O}_2}\,\dot{V}\text{O}_2(P)}, \qquad e_{\text{O}_2} = 20.9\text{ J}\cdot\text{mL}^{-1}\text{ O}_2$$

Without CPET, population priors ($\dot{V}\text{O}_{2,\text{base}} = 350\text{ mL}\cdot\text{min}^{-1}$, $k_{\text{O}_2} = 10.8\text{ mL}\cdot\text{min}^{-1}\cdot\text{W}^{-1}$, $\text{GE} \approx 21.5\%$) are used and flagged as derived estimates with wider uncertainty.

#### Cytosolic ADP, Lactate Formation, and Oxidative Combustion

Expressing oxygen uptake relative to body mass as $\dot{V}\text{O}_{2,\text{rel}} = \dot{V}\text{O}_2(P)/m$ ($\text{mL}\cdot\text{min}^{-1}\cdot\text{kg}^{-1}$) with aerobic ceiling $\dot{V}\text{O}_{2\max}$:

1. **Free cytosolic $[\text{ADP}]$** (mmol·L⁻¹) from second-order Hill kinetics of mitochondrial oxidative phosphorylation ($K_{s1} = 0.0635\text{ mmol}^2\cdot\text{L}^{-2}$):
   $$[\text{ADP}] = \sqrt{\frac{K_{s1}\,\dot{V}\text{O}_{2,\text{rel}}}{\dot{V}\text{O}_{2\max} - \dot{V}\text{O}_{2,\text{rel}}}}$$
2. **Glycolytic lactate formation rate** ($v_{\text{La,ss}}$, $\text{mmol}\cdot\text{L}^{-1}\cdot\text{s}^{-1}$) from third-order Hill activation of phosphofructokinase ($K_{s2} = 1.331\text{ mmol}^3\cdot\text{L}^{-3}$):
   $$v_{\text{La,ss}}(P) = \frac{\text{VLamax}}{1 + K_{s2} / [\text{ADP}]^3}$$
   where **$\text{VLamax}$** ($\text{mmol}\cdot\text{L}^{-1}\cdot\text{s}^{-1}$) is the athlete's maximal glycolytic flux rate.
3. **Maximal oxidative pyruvate/lactate combustion capacity** ($v_{\text{La,ox}}$, $\text{mmol}\cdot\text{L}^{-1}\cdot\text{s}^{-1}$):
   $$v_{\text{La,ox}}(P) = c_{\text{ox}}\,\dot{V}\text{O}_{2,\text{rel}}, \qquad c_{\text{ox}} = \frac{0.02049}{V_{\text{La}}\cdot 60} \approx 7.589 \times 10^{-4}\text{ mmol}\cdot\text{L}^{-1}\cdot\text{s}^{-1}\text{ per }(\text{mL}\cdot\text{min}^{-1}\cdot\text{kg}^{-1})$$
   using lactate distribution space $V_{\text{La}} = 0.45\text{ L}\cdot\text{kg}^{-1}$.

#### Derived Coaching Thresholds and Substrate Oxidation

From $v_{\text{La,ss}}(P)$ and $v_{\text{La,ox}}(P)$, four coaching parameters follow analytically without arbitrary heuristics:

- **Maximal Lactate Steady State ($\text{MLSS}$ / `LT2`):** the exact root where glycolytic lactate production equals oxidative combustion:
  $$v_{\text{La,ss}}(P_{\text{MLSS}}) = v_{\text{La,ox}}(P_{\text{MLSS}})$$
- **First Lactate Threshold (`LT1`):** the onset of substantial glycolytic contribution above resting baseline, solved where $v_{\text{La,ss}}(P) / v_{\text{La,ox}}(P) = 0.25$ (strictly below $\text{MLSS}$).
- **Peak Fat Oxidation (`FatMax`):** oxidative capacity not consumed by glycolytic pyruvate is available for fatty-acid $\beta$-oxidation. `FatMax` is the exact maximum of $v_{\text{fat}}(P) = \max\!\left(0,\; v_{\text{La,ox}}(P) - v_{\text{La,ss}}(P)\right)$ over the sub-MLSS domain.
- **Carbohydrate oxidation at `MLSS` ($\text{CHO}$, $\text{g}\cdot\text{h}^{-1}$):** derived from total metabolic power $P_{\text{MLSS}} / \text{GE}$ and carbohydrate energy density ($17.0\text{ kJ}\cdot\text{g}^{-1}$).

#### Fitting $\text{VLamax}$ from Lab Tests

When a 15–20 s maximal sprint with post-sprint blood lactate rise $\Delta\text{La}$ ($\text{mmol}\cdot\text{L}^{-1}$) is available, $\text{VLamax}$ is estimated directly after subtracting the alactic delay ($t_{\text{alac}} = 3.5\text{ s}$):

$$\text{VLamax}_{\text{sprint}} = \frac{\Delta\text{La}}{t_{\text{sprint}} - t_{\text{alac}}}$$

When a graded lactate step test with stages $(P_i, \text{La}_i, d_i)$ is available, blood lactate across stages is modeled with a capped sub-MLSS steady-state rise plus cumulative supra-MLSS excess accumulation:

$$\widehat{\text{La}}_i = \text{La}_{\text{base}} + \beta_{\text{sub}}\min\!\left(1, \frac{v_{\text{La,ss}}(P_i)}{v_{\text{La,ox}}(P_i)}\right)^2 + \gamma_{\text{dist}}\sum_{j \le i} \max\!\left(0,\; v_{\text{La,ss}}(P_j) - v_{\text{La,ox}}(P_j)\right) d_j$$

and fitted via bounded nonlinear least squares over $(\text{VLamax}, \text{La}_{\text{base}}, \beta_{\text{sub}}, \gamma_{\text{dist}})$ with non-negative bounds and optional z-scaled sprint prior.

---

### 2.3 Progressive Calibration Levels, Multi-Test Integration, and Uncertainty Quantification

The solver minimizes relative curve residuals $r_i(\theta) = (P_{\text{total}}(t_i; \theta) - P_{\text{obs},i}) / P_{\text{obs},i}$ using trust-region reflective least squares (`scipy.optimize.least_squares(..., method="trf")`), augmented by **five targeted test-integration upgrades** so field thresholds, wearable ventilation (`VT1`/`VT2`), lactate step/sprint tests, and CPET each constrain the specific parameters they physically identify:

1. **CPET `pVO2max` prior on `MAP`:** When CPET submaximal stages and $\dot{V}\text{O}_{2\max}$ are provided, linear stage regression yields lab $p\dot{V}\text{O}_{2\max} = (\dot{V}\text{O}_{2\max} - \dot{V}\text{O}_{2,\text{base}}) / k_{\text{O}_2}$ and appends a Gaussian residual on $P_{\text{total}}(300\text{ s}) \approx p\dot{V}\text{O}_{2\max}$ ($\sigma_{\text{rel}} = 3.5\%$). Because $p\dot{V}\text{O}_{2\max} - \text{CP} \approx W'/300\text{ s}$, this directly constrains **$W'$** even when 3–15 min field efforts are missing.
2. **Sprint-power injection from the lactate sprint test:** When a 15–20 s `VLamax` sprint reports mechanical `sprint_power_watts`, `(sprint_duration_s, sprint_power_watts)` is injected into the MMP observations (when no higher field record exists at that duration), anchoring **$P_{\max}$ and short-duration $W'$**.
3. **Inverse-variance fusion of `LT1`/`LT2` and `VT1`/`VT2`:** Rather than dropping ventilatory thresholds whenever blood lactate thresholds exist, all available $T_1$ and $T_2$ observations are fused by inverse-variance weighting using modality-specific uncertainties (blood lactate `±3.0%`, lab CPET ventilatory `±3.5%`, wearable ventilation strap such as Tymewear `±5.0%`). At Level 3 without a lactate step test (CPET-only), measured `LT1`/`VT1` anchors are preserved rather than overwritten by default Mader estimates.
4. **Fitness-scaled $\tau_{\text{aero}}$:** Scales oxidative turn-on with $\text{CP}/\text{kg}$ via Meyer (1988) instead of fixing `25 s` for all riders.
5. **Relaxed `CP ↔ MLSS` coupling:** When strong severe-domain field efforts (`≥ 2` points in `3–15 min`) are present, the $\text{CP} \leftrightarrow \text{MLSS}/0.96$ prior widens to $\sigma_{\text{rel}} = 4.0\%$ (vs. $2.5\text{–}3.0\%$ under sparse curves), allowing measured $\text{CP}$ and $\text{MLSS}$ to separate naturally by ~10–15 W (Micheli et al., 2025).

| Calibration Level | Inputs Used | How Priors Enter the Objective | Parameter Uncertainty ($\pm 1\text{ SD}$) |
| --- | --- | --- | --- |
| **Level 1 · Power-only** | Mean maximal power curve + after-work curves + body mass | Curve residuals only; population $\text{GE} = 21.5\%$ | Gauss–Newton covariance $s^2 (J_{\text{curve}}^\top J_{\text{curve}})^+$; wide $\pm\text{SD}$ on $\text{CP}$, $W'$, $\text{VLamax}$, and $\dot{V}\text{O}_{2\max}$ |
| **Level 2 · Threshold-anchored** | Level 1 + fused `LT1`/`LT2` (`±3%`) and/or `VT1`/`VT2` (`±3.5–5%`) anchors | Inverse-variance fused $T_1, T_2$; z-scaled Gaussian prior on $\text{CP}$ around $\hat{T}_2 / 0.96$ ($\sigma_{\text{rel}} = 3\text{–}4\%$) | Posterior covariance $(J^\top J)^+$ over z-scaled curve + threshold residuals |
| **Level 3 · Lab-calibrated** | Level 1/2 + Lactate step/sprint and/or CPET | Calibrates Mader $(\dot{V}\text{O}_{2\max}, \text{VLamax}, \text{GE})$, injects 15 s sprint power, anchors $\text{CP}$ to $\text{MLSS}/0.96$ ($\sigma_{\text{rel}} = 2.5\text{–}4\%$), and anchors $P_{\text{total}}(300\text{ s})$ to CPET $p\dot{V}\text{O}_{2\max}$ ($\sigma_{\text{rel}} = 3.5\%$) | Tightest propagated uncertainty across **both** $\text{CP}$ and $W'$, preserving measured `LT1`/`VT1` when CPET is run without blood lactate |

---

### 2.4 Durability Surface $P(t, E)$ and Dynamic Ride $W'$ Balance

Prolonged work degrades both $\text{CP}$ and $W'$, with $W'$ typically declining faster than $\text{CP}$ in tandem with muscle glycogen depletion (Clark et al., 2019; Maunder et al., 2021; Spragg et al., 2023). Across after-work effort levels $E$ ($\text{kJ}\cdot\text{kg}^{-1}$), the model fits delayed exponential decay after an onset threshold $E_0 \ge 0$:

$$\text{CP}(E) = \text{CP}_0 \exp\!\left(-\lambda_{\text{CP}} \max(0, E - E_0)\right), \qquad W'(E) = W'_0 \exp\!\left(-\lambda_{W'} \max(0, E - E_0)\right)$$

Because work accumulated above the moderate-to-heavy boundary (`LT1`/`VT1`) consumes glycogen far more rapidly than easy endurance work below `LT1` (Hamilton et al., 2024; Hunter et al., 2025), the durability axis supports both total work (`total_kj_kg`) and domain-weighted work above `LT1` (`above_t1_kj_kg`).

On any 1 Hz ride power trace $P(s)$ (with non-finite/negative samples clamped to 0 W and stops/pauses zero-filled rather than interpolated), remaining severe-domain balance $W'_{\text{bal}}(s)$ updates each second with linear depletion above $\text{CP}(E_s)$ and Skiba's (2012) exponential reconstitution below $\text{CP}(E_s)$:

- **Depletion ($P(s) > \text{CP}(E_s)$):** $W'_{\text{used}}(s) = \min\!\left(W'(E_s),\; W'_{\text{used}}(s-1) + \left(P(s) - \text{CP}(E_s)\right)\right)$
- **Recovery ($P(s) \le \text{CP}(E_s)$):**
  $$\tau(s) = 546\,\exp\!\left(-0.01\left(\text{CP}(E_s) - P(s)\right)\right) + 316, \qquad W'_{\text{used}}(s) = W'_{\text{used}}(s-1)\,\exp\!\left(-\frac{1}{\tau(s)}\right)$$
- **Remaining balance:** $W'_{\text{bal}}(s) = \max\!\left(0,\; W'(E_s) - W'_{\text{used}}(s)\right)$.

---

## 3. Parameter Sensitivity Analysis

Figure 1 isolates the effect of each parameter around a 70 kg reference athlete ($\text{CP} = 290\text{ W}$, $W' = 18\text{ kJ}$, $P_{\max} = 1150\text{ W}$, $A = 14\text{ W}$, $\dot{V}\text{O}_{2\max} = 65\text{ mL}\cdot\text{min}^{-1}\cdot\text{kg}^{-1}$, $\text{VLamax} = 0.55\text{ mmol}\cdot\text{L}^{-1}\cdot\text{s}^{-1}$).

![One-at-a-time parameter sensitivity across the unified model](figures/fig01-parameter-sensitivity.svg)

### Key structural takeaways

1. **Clean duration separation on the power–duration curve (panels a–d):**
   - **$P_{\max}$** governs only the 1–30 s sprint zone; varying $P_{\max}$ from 800 to 1500 W leaves efforts $\ge 2\text{ min}$ unchanged.
   - **$W'$** lifts the 30 s – 15 min severe-domain shoulder without shifting steady-state endurance power.
   - **$\text{CP}$** translates the entire 3 min – 4 h curve vertically.
   - **$A$** acts exclusively beyond $T_{\text{CP}\max} = 30\text{ min}$, separating athletes who hold threshold power for hours from those who fade rapidly.
2. **The $\text{VLamax}$ trade-off at fixed $\dot{V}\text{O}_{2\max}$ (panel e):** Holding $\dot{V}\text{O}_{2\max} = 65\text{ mL}\cdot\text{min}^{-1}\cdot\text{kg}^{-1}$ and $\text{GE} = 21.5\%$ constant ($P_{\dot{V}\text{O}_{2\max}} = 314.5\text{ W}$), raising $\text{VLamax}$ shifts glycolytic lactate production upward against an unchanged oxidative combustion line—pushing `MLSS`, `LT1`, and `FatMax` **downward**:

| $\text{VLamax}$ ($\text{mmol}\cdot\text{L}^{-1}\cdot\text{s}^{-1}$) | `LT1` (W / % $\dot{V}\text{O}_{2\max}$) | `FatMax` (W / % $\dot{V}\text{O}_{2\max}$) | `MLSS` (W / % $\dot{V}\text{O}_{2\max}$) |
| --- | --- | --- | --- |
| `0.30` (endurance / diesel) | 188.0 W (62.9%) | 188.9 W (63.1%) | 263.5 W (85.0%) |
| `0.55` (all-rounder) | 139.2 W (48.6%) | 158.0 W (54.1%) | 236.4 W (77.1%) |
| `0.85` (sprinter / puncheur) | 99.6 W (36.9%) | 132.6 W (46.6%) | 211.4 W (69.7%) |

3. **Gross Efficiency acts as a pure multiplier on mechanical power (panel f):** At $\dot{V}\text{O}_{2\max} = 65$ and $\text{VLamax} = 0.55$, moving $\text{GE}$ from **20% → 22% → 24%** lifts `MLSS` from **220.0 W → 241.9 W → 264.2 W** (+20.1% mechanical wattage) at the exact same relative aerobic fraction (`77.1%` of $\dot{V}\text{O}_{2\max}$). This explains why power-only models cannot uniquely separate $\dot{V}\text{O}_{2\max}$ from $\text{GE}$ without CPET gas exchange.

---

## 4. Simulation Studies

All results below were generated directly by `trainhard.analytics` using `research/scripts/generate_unified_capacity_figures.py`.

### 4.1 Study 1 — Rider Archetype Energy-System Decomposition

Three synthetic 70 kg riders—a **Sprinter**, an **All-rounder**, and a **Climber / Diesel**—were sampled across 17 standard durations (`1 s – 4 h`) and fitted with `fit_capacity_model()`.

![Energy-system decomposition across three 70 kg rider archetypes](figures/fig02-rider-archetypes.svg)

| Parameter | Sprinter | All-rounder | Climber / Diesel |
| --- | --- | --- | --- |
| Peak power $P_{\max}$ (W) | **1520.0** | 1150.0 | 820.0 |
| Alactic work $E_{\text{alac}}$ (kJ) | **3.72** | 2.52 | 1.47 |
| Severe capacity $W'$ (kJ) | **27.0** | 18.5 | 11.5 |
| $\text{VLamax}$ proxy ($\text{mmol}\cdot\text{L}^{-1}\cdot\text{s}^{-1}$) | **0.73** | 0.40 | 0.27 |
| Critical Power $\text{CP}$ (W) | 255.0 | 295.0 | **330.0** |
| Aerobic turn-on $\tau_{\text{aero}}$ (Meyer RC, s) | 27.2 | 24.9 | **23.3** |
| $\text{MAP}$ (W) | 330.0 | 347.0 | **377.9** |
| Estimated $\dot{V}\text{O}_{2\max}$ ($\text{mL}\cdot\text{min}^{-1}\cdot\text{kg}^{-1}$) | 62.9 | 66.2 | **72.1** |
| Derived `LT1` / `LT2` (W) | 189.3 / 244.8 | 227.1 / 283.2 | **257.7 / 316.8** |
| Prolonged fade $A$ (W) | 20.0 | 13.0 | **7.0** |

The decomposition makes the coaching distinction immediately visible: the Sprinter's curve is dominated by alactic (crimson) and lactic (plum) power through 2 minutes, whereas the Climber's curve transitions rapidly to a tall, flat aerobic plateau (teal) with less than half the severe-domain battery ($11.5$ vs. $27.0\text{ kJ}$).

---

### 4.2 Study 2 — Progressive Calibration (`Level 1 → Level 2 → Level 3`) with Multi-Test Integration

To test real-world robustness under sparse winter/base-training data, we generated a **noisy, incomplete** field power curve for a 70 kg athlete ($\pm 3.2\%$ random noise, **missing all maximal 3–30 min efforts and the 15 s sprint**, plus slightly submaximal 1–2 h rides) with known ground truth ($\dot{V}\text{O}_{2\max} = 65.0$, $\text{VLamax} = 0.500$, $\text{GE} = 22\%$, $p\dot{V}\text{O}_{2\max} = 321.9\text{ W}$, $\text{MLSS} = 247.1\text{ W}$, $\text{LT1} = 151.0\text{ W}$, $\text{CP} = 257.4\text{ W}$, $W' = 18.50\text{ kJ}$, $P_{15\text{s}} = 897.5\text{ W}$), then fitted the exact same field observations across all calibration tiers using the upgraded Model 1 solver (`fit_enhanced_model_v1`).

![Progressive calibration from Level 1 to Level 3 with test-integration upgrades](figures/fig03-progressive-calibration.svg)

| Parameter | Ground Truth | Level 1 (Power-only) | Level 2 (Fused `LT` ±3% + Wearable `VT` ±5%) | Level 3a (CPET + Wearable `VT`, no blood lactate) | Level 3b (Full Lab: CPET $p\dot{V}\text{O}_{2\max}$ + 15 s Sprint + Lactate Step) |
| --- | :---: | :---: | :---: | :---: | :---: |
| $\text{CP}$ (W) | `257.4` | `226.6 ± 12.1` | `243.0 ± 6.4` | `247.3 ± 6.0` | **`249.3 ± 5.3`** |
| $W'$ (kJ) | `18.50` | `20.87 ± 1.35` | `19.41 ± 0.92` | `19.17 ± 0.92` | **`19.00 ± 0.86`** |
| `LT2` / `MLSS` (W) | `247.1` | `217.6 ± 11.6` | `244.3 ± 6.3` | `247.1 ± 12.4` *(preserved)* | **`246.9 ± 2.7`** |
| `LT1` (W) | `151.0` | `170.9 ± 12.9` | `149.7 ± 3.9` | `151.0 ± 7.6` *(preserved)* | **`150.8 ± 1.6`** |
| $\dot{V}\text{O}_{2\max}$ ($\text{mL}\cdot\text{min}^{-1}\cdot\text{kg}^{-1}$) | `65.0` | `54.3 ± 4.1` | `57.2 ± 4.3` | **`65.0 ± 0.5`** | **`65.0 ± 0.5`** |
| $\text{VLamax}$ ($\text{mmol}\cdot\text{L}^{-1}\cdot\text{s}^{-1}$) | `0.500` | `0.589 ± 0.180` | `0.547 ± 0.080` | `0.536 ± 0.070` | **`0.500 ± 0.010`** |
| `CHO @ MLSS` ($\text{g}\cdot\text{h}^{-1}$) | — | `171.4` | `192.5` | `220.5` | **`223.7`** |

Four operational lessons emerge:

1. **Level 1 exposes the sparse-data trap honestly:** missing 3–30 min efforts and slightly submaximal 1–2 h rides pull power-only $\text{CP}$ down by `−30.8 W` (`226.6 ± 12.1 W`) and inflate $W'$ (`20.87 ± 1.35 kJ`), while flagging wide uncertainty across every parameter.
2. **Level 2 (inverse-variance `LT + VT` fusion)** halves $\text{CP}$ uncertainty (`±12.1 → ±6.4 W`), brings `LT1` (`149.7 ± 3.9 W`) and `LT2` (`244.3 ± 6.3 W`) onto truth even when a wearable strap slightly underestimates thresholds (Gouw et al., 2022), and cuts $W'$ error by more than half (`20.87 → 19.41 kJ`).
3. **Level 3a (CPET + Wearable `VT`, no blood lactate)** recovers exact $\dot{V}\text{O}_{2\max}$ (`65.0 ± 0.5`), leverages CPET $p\dot{V}\text{O}_{2\max}$ (`321.9 W`) to tighten $\text{CP}$ and $W'$, and **preserves measured `LT1` (`151.0 W`) and `LT2` (`247.1 W`)** rather than overwriting them with uncalibrated Mader defaults.
4. **Level 3b (Full Lab: CPET $p\dot{V}\text{O}_{2\max}$ + 15 s sprint injection + Lactate step)** resolves every remaining identifiability ambiguity—recovering $W'$ within `0.50 kJ` (`19.00 ± 0.86 kJ`, 36% narrower SD) despite zero 3–30 min field data, alongside exact $\dot{V}\text{O}_{2\max}$ (`65.0 ± 0.5`), $\text{VLamax}$ (`0.500 ± 0.010`), `LT1` (`150.8 ± 1.6 W`), and `MLSS` (`246.9 ± 2.7 W`).

---

### 4.3 Study 3 — Durability Decay and Dynamic Race $W'$ Balance

A 70 kg athlete ($\text{CP}_0 = 300\text{ W}$, $W'_0 = 19.0\text{ kJ}$, `LT1` = `225 W`, `LT2` = `288 W`) with after-work curves across `0–30 kJ/kg` (fatigue onset $E_0 = 5.0\text{ kJ}\cdot\text{kg}^{-1}$) was evaluated on a simulated 2.5-hour road race (`9,000 s`) featuring a tempo mid-race block, a 5-minute descent at 0 W, and four severe-domain climbs/attacks (`345–380 W`).

![Durability surface P(t, E) and simulated 2.5 h race W prime balance](figures/fig04-durability-and-wprime.svg)

- **Fitted durability decay:** exact recovery of $E_0 = 5.0\text{ kJ}\cdot\text{kg}^{-1}$, $\lambda_{\text{CP}} = 0.0042$, and $\lambda_{W'} = 0.0150$. After `15 kJ/kg` of work above `LT1`, $\text{CP}$ declines by **4.1%** while $W'$ declines by **13.9%**—driving 5-minute maximal power down from **363.3 W** (fresh) → **342.2 W** (`15 kJ/kg`) → **313.6 W** (`30 kJ/kg`).
- **Simulated 2.5 h race telemetry:**
  - **Total work:** `2,071.1 kJ` (`1,008.0 kJ` Moderate `< LT1` [48.7%], `758.9 kJ` Heavy `LT1–LT2` [36.6%], `304.2 kJ` Severe `> LT2` [14.7%]; `1,063.1 kJ` above `LT1` = `51.3%`).
  - **Fatigue-drifting ceiling:** $\text{CP}(E)$ declined smoothly from **300.0 W** at the start to **287.4 W** by the finish.
  - **Severe-domain reserve:** $W'_{\text{bal}}$ depleted linearly during each attack, reconstituted smoothly during the 5-minute zero-watt descent, and hit a race-low of **1.25 kJ (6.6% remaining)** on the final climb—an effort that would appear comfortably submaximal under a static, non-fatiguing CP model.

---

## 5. Practical Calibration and Training-Plan Guide (Model 1)

### 5.1 What Data to Collect at Each Calibration Level

| Level | Required Measurements & Standardized Protocol | Parameters Calibrated | Guardrails |
| --- | --- | --- | --- |
| **Level 1 · Power-only** | Morning weight (kg); **2 fresh `10–15 s` sprints** (**8–10 min easy active spin** between 15 s reps, or 5–8 min for 5–10 s peak sprints); **fresh `3–5 min` maximal effort**; **fresh `12–20 min` maximal steady effort** (separate day); normal `2–4 h` ride (with optional late-ride 5-min max effort after `15–30 kJ/kg`). | $\text{CP}$, $W'$, $P_{\max}$, prolonged fade $A$, Meyer $\tau_{\text{aero}}$, and single-axis durability $P(t, E)$. | Do not estimate threshold from `20-min × 0.95` alone; watch solver `warnings` when 3–20 min maximal points are missing (`LT1` and $\dot{V}\text{O}_{2\max}$ stay wide). |
| **Level 2 · Threshold-anchored** | Level 1 **plus** field/lab blood lactate `LT1`/`LT2` (`±3%`) from a standardized 3–4 min step test and/or indoor ventilatory `VT1`/`VT2` (`±3.5–5%`, e.g., CPET or Tymewear ramp). | Inverse-variance fused `LT1` & `LT2`, tighter $\text{CP}$ and $W'$, `above_t1_kj_kg` durability cutoff, and `FatMax` anchor. | Keep stage length and posture constant; tag wearable $\dot{V}_E$ tests at `±5%` SD (Gouw et al., 2022). |
| **Level 3 · Lab-calibrated** | Level 1/2 **plus** submaximal-to-maximal **CPET** (for $\dot{V}\text{O}_{2\max}$, `GE`, and $p\dot{V}\text{O}_{2\max}$ prior on `MAP`) and/or **3–4 min lactate step test + 1 fresh 15 s sprint** ($\Delta\text{La}$ with $t_{\text{alac}} = 3.5\text{ s}$ and `sprint_power_watts`; wait **≥ 20–30 min easy spin** and confirm `< 1.5 mmol/L` before any second `VLamax` attempt). | Exact $\dot{V}\text{O}_{2\max}$, `GE`, `VLamax`, Mader `LT1`/`MLSS`/`FatMax`, `CHO @ MLSS`, plus tightened $W'$ and $P_{\max}$ even on sparse field curves. | Do not treat steep ramp `PPO` as unbiased $p\dot{V}\text{O}_{2\max}$; when CPET is run without blood lactate, preserve measured `LT1`/`VT1`. |

**1-week fresh baseline test block (Level 1):** Day 1: warm-up → `2 × 15 s` sprints (**8–10 min easy active spin** between reps to clear lactate/$\text{H}^+$ and refill PCr) → 15 min easy → `3–4 min` maximal; Day 2: rest/easy; Day 3: `15–20 min` evenly paced maximal; Weekend: `2.5–3.5 h` steady endurance ride. Re-test every **6–8 weeks** using the exact same protocol; reserve Level 3 lab visits for **1–2×/year**.

### 5.2 Diagnosing Limiters from the Model 1 Profile

| Profile Signal | Likely Physiological Limiter | Primary Training Lever |
| --- | --- | --- |
| Low `CP` and low `MAP` / $\dot{V}\text{O}_{2\max}$ | **Aerobic ceiling** (central $\text{O}_2$ delivery + mitochondrial volume) | Progressive `< LT1` volume + **Severe (`> CP`) VO2max intervals** |
| High $\dot{V}\text{O}_{2\max}$, low `LT2 / MAP` (`< 78%`), high `VLamax` (`> 0.65`) | **Fractional utilization / Sprinter profile** (glycolysis pulls thresholds left) | High `< LT1` endurance volume + **Heavy (`LT1–LT2`) tempo/sub-threshold**; avoid excess glycolytic sprints during aerobic builds |
| High `LT2 / MAP` (`> 85%`), low `VLamax` (`< 0.35`), low $W'$ (`< 12 kJ`) | **Diesel / Ceiling-capped profile** | Raise **$\dot{V}\text{O}_{2\max}$ ceiling first** (`> CP` intervals) + targeted short sprints if racing requires surges |
| Steep fade $A$ or rapid `CP`/`W′` drop at `15 kJ/kg > LT1` | **Endurance durability limiter** | Build long `< LT1` rides + add **fatigued threshold blocks** after 2 h (`~15–20 kJ/kg`), fueling `60–90 g/h` carbs |

### 5.3 Building and Steering a Training Plan

1. **Anchor zones to the 3 physiological domains:** Moderate (`< LT1`, low autonomic cost), Heavy (`LT1–LT2`, moderate cost), and Severe (`> LT2` / `> CP`, high cost). Translate to 5-zone (Seiler/Norwegian) or 7-zone (Coggan/ESIE) only after naming the scale.
2. **Choose weekly distribution:** Use **Polarized** (~80% Moderate / ~0–5% Heavy / ~15–20% Severe by sessions) in base/VO2max blocks or for Diesel riders; use **Pyramidal** (~75–80% Moderate / ~15% Heavy / ~5–10% Severe) during event-specific road/TT builds. Cap hard quality sessions at **2–3 days/week**.
3. **Match workouts to limiters:**
   - *Aerobic base & `LT1`:* `1.5–4.5 h` strictly `< LT1` (conversational, low `HR:Power` drift).
   - *`LT2 / MLSS`:* `3 × 15–20 min` at `90–98% LT2` or `4–6 × 8–10 min` just below `LT2` (2 min rest).
   - *$\dot{V}\text{O}_{2\max}$ (`MAP`):* `4–6 × 4–5 min` at `105–112% CP` (4 min easy) or `3 × (13 × 30 s @ 120% CP / 15 s easy)`.
   - *Neuromuscular $P_{\max}$:* `6–8 × 8–12 s` all-out sprints with ≥ 5 min full recovery.
   - *Durability:* `2–2.5 h` `< LT1`, then `2–3 × 10–15 min` at `90–98% LT2` while practicing race fueling.
4. **Macrocycle & recovery rhythm:** Follow a **12-week 3:1 cycle** (Weeks 1–4 Base + Week 4 recovery `−35–45%` volume; Weeks 5–8 Limiter Build + Week 8 recovery & re-test; Weeks 9–11 Race Specificity; Week 12 Taper cutting volume `40–50%` while keeping 2 brief openers). Replace a planned hard session with easy `< LT1` riding whenever `HR:Power` decoupling, high RPE at easy power, or two missed interval targets signal accumulated fatigue.

---

## 6. Methodological Assumptions, Limits, and Open Questions

1. **Maximal-effort assumption in field curves:** Mean maximal power curves measure *observed* power, not *maximal* physiological capacity. When a training window lacks maximal efforts across key durations (such as synthetic steady rides or base-training months), $W'$ shrinks toward zero and `warnings` must be heeded rather than over-interpreting the fit.
2. **Steady-state Mader approximation vs. full ODE kinetics:** The Level 3 solver uses Mader's steady-state algebraic balance for `MLSS`, `LT1`, and `FatMax` plus cumulative supra-MLSS integration for step tests. Full transient differential-equation simulation (with compartment lactate transport and pH inhibition of PFK) is more detailed but requires stage-by-stage recovery lactate and hematocrit/distribution-volume assumptions that are rarely measured outside research labs.
3. **Mono-exponential vs. bi-exponential $W'$ recovery:** Skiba's empirical recovery time constant $\tau(D_{\text{CP}}) = 546 e^{-0.01 D_{\text{CP}}} + 316$ is single-exponential and population-averaged. Recent studies show that $W'$ reconstitution exhibits a fast $\text{PCr}$ phase (~20–30 s) followed by a slower metabolic phase and slows across repeated exhaustive bouts (Chorley et al., 2020, 2022).
4. **Gross efficiency and fueling drift:** Gross efficiency itself can drift downward by 1–2 percentage points during prolonged exercise, and exogenous carbohydrate intake (`60–120 g/h`) directly attenuates durability decay (Clark et al., 2019b)—variables not yet captured by power-meter files alone.
5. **Environmental and neuromuscular confounders:** Heat stress, altitude, cadence, and standing vs. seated sprinting alter power output independently of cellular metabolic capacity.

---

## 7. Reproducibility and References

### Reproducing the figures and tables

All four SVG figures and every reported numerical value in Sections 3 and 4 are generated deterministically from the `trainhard.analytics` solver:

```bash
pixi run python /Users/glemaitre/Documents/teaching/sport-science/research/scripts/generate_unified_capacity_figures.py
```

### References

- Chorley, A., Bott, R. P., Marwood, S., & Lamb, K. L. (2020). Physiological and anthropometric determinants of critical power, $W'$ and the reconstitution of $W'$ in trained and untrained male cyclists. *European Journal of Applied Physiology*, 120(11), 2349–2359.
- Chorley, A., Marwood, S., & Lamb, K. L. (2022). Bi-exponential modelling of $W'$ reconstitution kinetics in trained cyclists. *European Journal of Applied Physiology*, 122, 677–689.
- Clark, I. E., Vanhatalo, A., Thompson, C., Wylie, L. J., Bailey, S. J., Kirby, B. S., Wilkins, B. W., & Jones, A. M. (2019a). Changes in the power-duration relationship following prolonged exercise: estimation using conventional and all-out protocols and relationship with muscle glycogen. *American Journal of Physiology-Regulatory, Integrative and Comparative Physiology*, 317(1), R59–R67. `doi:10.1152/ajpregu.00031.2019`
- Clark, I. E., Vanhatalo, A., Thompson, C., Joseph, C., Black, M. I., Blackwell, J. R., Wylie, L. J., Tan, R., Bailey, S. J., Wilkins, B. W., Kirby, B. S., & Jones, A. M. (2019b). Dynamics of the power-duration relationship during prolonged endurance exercise and influence of carbohydrate ingestion. *Journal of Applied Physiology*, 127(3), 726–736. `doi:10.1152/japplphysiol.00207.2019`
- Gastin, P. B. (2001). Energy system interaction and relative contribution during maximal exercise. *Sports Medicine*, 31(10), 725–741.
- Gouw, A. H., Van Guilder, G. P., Cullen, G. G., & Dalleck, L. C. (2022). Is the Tyme Wear smart shirt reliable and valid at detecting personalized ventilatory thresholds in recreationally active individuals? *International Journal of Environmental Research and Public Health*, 19(3), 1147. `doi:10.3390/ijerph19031147`
- Hamilton, K., Kilding, A. E., Plews, D. J., Mildenhall, M. J., Waldron, M., Charoensap, T., Cox, T. H., Brick, M. J., Leigh, W. B., & Maunder, E. (2024). Durability of the moderate-to-heavy-intensity transition is related to the effects of prolonged exercise on severe-intensity performance. *European Journal of Applied Physiology*, 124(8), 2427–2438. `doi:10.1007/s00421-024-05459-6`
- Hunter, B., Maunder, E., Jones, A. M., Gallo, G., & Muniz-Pumares, D. (2025). Durability as an index of endurance exercise performance: Methodological considerations. *Experimental Physiology*, 110(11), 1612–1624. `doi:10.1113/EP092120`
- Mader, A. (2003). Glycolysis and oxidative phosphorylation as a function of cytosolic phosphorylation state and power output of the muscle cell. *European Journal of Applied Physiology*, 88(4–5), 317–338. `doi:10.1007/s00421-002-0676-3`
- Maunder, E., Seiler, S., Mildenhall, M. J., Kilding, A. E., & Plews, D. J. (2021). The importance of 'durability' in the physiological profiling of endurance athletes. *Sports Medicine*, 51(8), 1619–1628. `doi:10.1007/s40279-021-01459-0`
- Meyer, R. A. (1988). A linear model of muscle respiration explains monoexponential phosphocreatine changes. *American Journal of Physiology-Cell Physiology*, 254(4), C548–C553. `doi:10.1152/ajpcell.1988.254.4.C548`
- Micheli, L., Lucertini, F., Grossi, T., Pogliaghi, S., Keir, D. A., & Ferri Marini, C. (2025). Analysis of the factors influencing the proximity and agreement between critical power and maximal lactate steady state: a systematic review and meta-analyses. *PeerJ*, 13, e19060.
- Monod, H., & Scherrer, J. (1965). The work capacity of a synergic muscular group. *Ergonomics*, 8(3), 329–338.
- Morton, R. H. (1996). A 3-parameter critical power model. *Ergonomics*, 39(4), 611–619.
- Pinot, J., & Grappe, F. (2014). Determination of maximal aerobic power from the record power profile to improve cycling training. *Journal of Science and Cycling*, 3(1), 26–32.
- Poole, D. C., Burnley, M., Vanhatalo, A., Rossiter, H. B., & Jones, A. M. (2016). Critical power: An important fatigue threshold in exercise physiology. *Medicine & Science in Sports & Exercise*, 48(11), 2320–2334.
- Puchowicz, M. J., Baker, J., & Clarke, D. C. (2020). Development and field validation of an omni-domain power-duration model. *Journal of Sports Sciences*, 38(7), 801–813. `doi:10.1080/02640414.2020.1735609`
- Skiba, P. F., Chidnok, W., Vanhatalo, A., & Jones, A. M. (2012). Modeling the expenditure and reconstitution of work capacity above critical power. *Medicine & Science in Sports & Exercise*, 44(8), 1526–1532.
- Spragg, J., Leo, P., & Swart, J. (2023). The relationship between physiological characteristics and durability in male professional cyclists. *Medicine & Science in Sports & Exercise*, 55(1), 133–140. `doi:10.1249/MSS.0000000000003024`
- Vanhatalo, A., Fulford, J., DiMenna, F. J., & Jones, A. M. (2010). Influence of hyperoxia on muscle metabolic responses and the power–duration relationship during severe-intensity exercise in humans: a $^{31}\text{P}$ magnetic resonance spectroscopy study. *Experimental Physiology*, 95(4), 528–540.
