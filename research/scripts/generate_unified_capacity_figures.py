"""Generate reproducible simulation results and original SVG figures for the
Unified Physiological Capacity Model research note.

Run from the ``trainhard`` workspace environment (where ``trainhard`` is installed):

    pixi run python /Users/glemaitre/Documents/teaching/sport-science/research/scripts/generate_unified_capacity_figures.py
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from scipy.optimize import least_squares
from trainhard.analytics import (
    CpetStage,
    CpetTest,
    LactateStage,
    LactateStepTest,
    ParameterEstimate,
    ThresholdPriors,
    calibrate_metabolic_model,
    compute_domain_work,
    compute_w_prime_balance,
    decompose_power_curve,
    fit_capacity_model,
    mader_lactate_rates,
    predict_capacity_power,
)

RESEARCH_DIR = Path(__file__).resolve().parent.parent
FIGURES_DIR = RESEARCH_DIR / "figures"

# Sport-science house palette (matches lectures/AGENTS.md)
PAPER = "#f7f4ee"
CARD = "#fffdf8"
SAND = "#efe6d6"
BORDER = "#e4ddd0"
GRID = "#e8e2d6"
INK = "#1e2930"
MUTED = "#5c6b73"
TEAL = "#1f6f6a"
TEAL_DARK = "#0f766e"
ATP = "#c2410c"
AMBER = "#b45309"
PLUM = "#6d28d9"
CRIMSON = "#b91c1c"
SLATE = "#475569"

SERIF = "Palatino, Georgia, serif"
SANS = "ui-sans-serif, system-ui, -apple-system, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, monospace"


def _ompd_curve(
    durations_s: np.ndarray,
    *,
    cp: float,
    w_prime_j: float,
    p_max: float,
    endurance_decay_w: float,
    t_cp_max_s: float = 1800.0,
) -> np.ndarray:
    """Exact Puchowicz et al. (2020) Omni-Domain power-duration curve."""
    t = np.asarray(durations_s, dtype=np.float64)
    w_eff = w_prime_j * (1.0 - np.exp(-t * max(1e-6, p_max - cp) / max(1e-6, w_prime_j)))
    fade = endurance_decay_w * np.maximum(0.0, np.log(t / t_cp_max_s))
    return np.maximum(0.0, cp + w_eff / t - fade)


def _esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _svg_header(width: int, height: int, title: str, subtitle: str, desc: str) -> list[str]:
    return [
        "<?xml version='1.0' encoding='utf-8'?>",
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f"  <title id=\"title\">{_esc(title)}</title>",
        f"  <desc id=\"desc\">{_esc(desc)}</desc>",
        f'  <rect width="{width}" height="{height}" rx="18" fill="{PAPER}" />',
        f'  <text x="36" y="42" fill="{INK}" font-family="{SERIF}" font-size="24">{_esc(title)}</text>',
        f'  <text x="36" y="66" fill="{MUTED}" font-family="{SANS}" font-size="13.5">{_esc(subtitle)}</text>',
    ]


def _polyline(xs: list[float], ys: list[float]) -> str:
    return " ".join(
        f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(zip(xs, ys))
    )


def _band_path(xs: list[float], y_top: list[float], y_bot: list[float]) -> str:
    top = _polyline(xs, y_top)
    bot = " ".join(f"L{x:.1f},{y:.1f}" for x, y in reversed(list(zip(xs, y_bot))))
    return f"{top} {bot} Z"


def _write_svg(path: Path, lines: list[str]) -> None:
    content = "\n".join(lines) + "\n"
    # Validate strict XML well-formedness before saving.
    ET.fromstring(content.encode("utf-8"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _tau_aero_meyer(cp_w: float, weight_kg: float | None, tau_override_s: float | None = None) -> float:
    """Upgrade 4: Fitness-scaled Meyer (1988) RC-circuit aerobic time constant."""
    if tau_override_s is not None and tau_override_s > 0:
        return float(tau_override_s)
    if weight_kg is None or weight_kg <= 0 or cp_w <= 0:
        return 25.0
    cp_rel = cp_w / weight_kg
    return float(25.0 * ((4.2 / max(1.5, cp_rel)) ** 0.6))


def _fuse_threshold_observations(
    obs: list[tuple[float, float]],
) -> tuple[float | None, float | None]:
    """Upgrade 3: Inverse-variance fusion of modality-tagged threshold observations (value, rel_sd)."""
    valid = [(val, val * rel_sd) for val, rel_sd in obs if val is not None and val > 0 and rel_sd > 0]
    if not valid:
        return None, None
    prec = sum(1.0 / (sd * sd) for _, sd in valid)
    mean = sum(val / (sd * sd) for val, sd in valid) / prec
    return float(mean), float(math.sqrt(1.0 / prec))


@dataclass(frozen=True)
class EnhancedFitResult:
    """Model 1 + 5 targeted test-integration upgrades (Research Note 01 v1.1)."""

    calibration_level: int
    cp: ParameterEstimate
    w_prime_kj: ParameterEstimate
    p_max: ParameterEstimate
    endurance_decay_w: float
    tau_aero_s: float
    lt1: ParameterEstimate
    lt2: ParameterEstimate
    vo2_max_ml_min_kg: ParameterEstimate
    vlamax_mmol_l_s: ParameterEstimate
    fatmax: ParameterEstimate
    cho_g_per_h_at_lt2: float
    map_watts: float
    p_vo2max_cpet_w: float | None


def fit_enhanced_model_v1(
    obs_t: np.ndarray,
    obs_p: np.ndarray,
    *,
    weight_kg: float = 70.0,
    t1_obs: list[tuple[float, float]] | None = None,
    t2_obs: list[tuple[float, float]] | None = None,
    lactate_test: LactateStepTest | None = None,
    cpet_test: CpetTest | None = None,
    tau_aero_override_s: float | None = None,
) -> EnhancedFitResult:
    """Fit Model 1 enhanced with all five test-integration upgrades.

    1. CPET-derived pVO2max Gaussian prior on P_total(t_map) (constrains W' when 3-15 m data are sparse).
    2. Lactate 15 s sprint power injected into the MMP curve fit (constrains P_max & short W').
    3. Inverse-variance fusion of LT1/LT2 + VT1/VT2 with modality-specific SDs, preserving measured T1
       when only CPET (no lactate step test) is supplied.
    4. Fitness-scaled Meyer (1988) tau_aero (with optional direct CPET step-transition override).
    5. Relaxed CP <-> MLSS/LT2 coupling (+-4% when severe-domain field efforts exist; Micheli et al. 2025).
    """
    durations = np.asarray(obs_t, dtype=np.float64).copy()
    powers = np.asarray(obs_p, dtype=np.float64).copy()

    # Upgrade 2: Inject standardized sprint power from LactateStepTest into MMP observations
    if (
        lactate_test is not None
        and lactate_test.sprint_power_watts is not None
        and lactate_test.sprint_power_watts > 0
    ):
        t_spr = float(lactate_test.sprint_duration_s or 15.0)
        p_spr = float(lactate_test.sprint_power_watts)
        # Keep the sprint if no equal-duration field observation beats it
        match = np.where(np.abs(durations - t_spr) < 0.5)[0]
        if match.size == 0:
            durations = np.append(durations, t_spr)
            powers = np.append(powers, p_spr)
            order = np.argsort(durations)
            durations, powers = durations[order], powers[order]
        elif p_spr > powers[match[0]]:
            powers[match[0]] = p_spr

    # Upgrade 3: Inverse-variance fusion of LT1/VT1 and LT2/VT2 anchors
    t1_fused, t1_sd = _fuse_threshold_observations(t1_obs or [])
    t2_fused, t2_sd = _fuse_threshold_observations(t2_obs or [])

    # Initial power-only baseline via trainhard
    base_priors = (
        ThresholdPriors(lt1_watts=t1_fused, lt2_watts=t2_fused)
        if (t1_fused is not None or t2_fused is not None)
        else None
    )
    base_prof = fit_capacity_model(durations, powers, weight_kg=weight_kg, thresholds=base_priors)

    # Upgrade 5: Check whether strong severe-domain field points (3-15 min) exist
    has_severe_field = bool(np.sum((durations >= 180.0) & (durations <= 900.0)) >= 2)
    cp_prior_rel_sd = 0.040 if has_severe_field else 0.030

    cp_target: float | None = t2_fused / 0.96 if t2_fused is not None else None
    map_target: float | None = None
    map_prior_rel_sd = 0.035
    p_vo2max_cpet: float | None = None

    metabolic = None
    level = 2 if (t1_fused is not None or t2_fused is not None) else 1
    if lactate_test is not None or cpet_test is not None:
        metabolic = calibrate_metabolic_model(
            weight_kg=weight_kg,
            map_watts=base_prof.map_watts.value,
            cp_watts=base_prof.cp.value,
            vlamax_prior=base_prof.vlamax_mmol_l_s.value,
            lactate_test=lactate_test,
            cpet_test=cpet_test,
        )
        # Upgrade 1: Extract protocol-clean lab pVO2max from CPET stages + VO2max
        if cpet_test is not None and cpet_test.vo2_max_ml_min is not None and len(cpet_test.stages) >= 2:
            sp = np.array([s.power_watts for s in cpet_test.stages], dtype=float)
            sv = np.array([s.vo2_ml_min for s in cpet_test.stages], dtype=float)
            slope, intercept = np.polyfit(sp, sv, 1)
            if slope > 1.0:
                p_vo2max_cpet = float((cpet_test.vo2_max_ml_min - intercept) / slope)
                map_target = p_vo2max_cpet
        # Combine lab MLSS with any fused T2 anchor
        if lactate_test is not None:
            cp_target = metabolic.mlss_watts.value / 0.96
            cp_prior_rel_sd = 0.040 if has_severe_field else 0.025
        elif cp_target is None:
            cp_target = metabolic.mlss_watts.value / 0.96
            cp_prior_rel_sd = 0.040
        level = 3

    # Nonlinear TRF fit incorporating CP prior (Upgrade 5) + CPET pVO2max prior (Upgrade 1)
    lower = np.array([60.0, 2000.0, 300.0, 0.0], dtype=float)
    upper = np.array([600.0, 60000.0, 2500.0, 60.0], dtype=float)
    x0 = np.array(
        [
            base_prof.cp.value,
            base_prof.w_prime_kj.value * 1000.0,
            base_prof.p_max.value,
            base_prof.endurance_decay_w,
        ],
        dtype=float,
    )
    x0 = np.clip(x0, lower + 1e-6, upper - 1e-6)
    t_map_anchor = 300.0

    # Estimate curve relative noise scale from unpenalized fit first
    def _curve_res(x: np.ndarray) -> np.ndarray:
        pred = _ompd_curve(durations, cp=x[0], w_prime_j=x[1], p_max=x[2], endurance_decay_w=x[3])
        return (pred - powers) / powers

    r0 = least_squares(_curve_res, x0, bounds=(lower, upper), method="trf")
    sigma_curve = max(0.025, float(np.sqrt(np.mean(r0.fun**2))))

    def _full_res(x: np.ndarray) -> np.ndarray:
        parts = [_curve_res(x) / sigma_curve]
        if cp_target is not None:
            parts.append(np.array([(x[0] - cp_target) / cp_target / cp_prior_rel_sd]))
        if map_target is not None:
            p_map_pred = float(
                _ompd_curve(
                    np.array([t_map_anchor]), cp=x[0], w_prime_j=x[1], p_max=x[2], endurance_decay_w=x[3]
                )[0]
            )
            parts.append(np.array([(p_map_pred - map_target) / map_target / map_prior_rel_sd]))
        return np.concatenate(parts)

    res = least_squares(_full_res, x0, bounds=(lower, upper), method="trf", x_scale="jac")
    cp_val, wp_j, pmax_val, decay_val = map(float, res.x)

    # Exact Gauss-Newton posterior covariance: (J^T J)^+ since residuals are already z-scaled by sigma
    jtj = res.jac.T @ res.jac
    cov = np.linalg.pinv(jtj)
    sds = np.sqrt(np.maximum(0.0, np.diag(cov)))
    cp_sd, wp_sd_j, pmax_sd = float(sds[0]), float(sds[1]), float(sds[2])

    tau_aero = _tau_aero_meyer(cp_val, weight_kg, tau_override_s=tau_aero_override_s)
    map_val = float(
        _ompd_curve(np.array([t_map_anchor]), cp=cp_val, w_prime_j=wp_j, p_max=pmax_val, endurance_decay_w=decay_val)[0]
    )

    # Assemble thresholds & metabolic readouts cleanly (Upgrade 3: preserve measured T1 if no lactate test)
    if metabolic is not None:
        vo2_est = metabolic.vo2_max_ml_min_kg
        vla_est = metabolic.vlamax_mmol_l_s
        if lactate_test is not None:
            lt1_est = metabolic.lt1_watts
            lt2_est = metabolic.mlss_watts
        else:
            lt1_est = (
                ParameterEstimate(t1_fused, t1_sd, "measured")
                if t1_fused is not None
                else metabolic.lt1_watts
            )
            lt2_est = (
                ParameterEstimate(t2_fused, t2_sd, "measured")
                if t2_fused is not None
                else metabolic.mlss_watts
            )
        fatmax_est = metabolic.fatmax_watts
        cho_val = float(metabolic.cho_g_per_h_at_mlss)
    else:
        lt2_est = (
            ParameterEstimate(t2_fused, t2_sd, "measured")
            if t2_fused is not None
            else ParameterEstimate(0.96 * cp_val, 0.96 * cp_sd, "derived")
        )
        lt1_est = (
            ParameterEstimate(t1_fused, t1_sd, "measured")
            if t1_fused is not None
            else base_prof.lt1
        )
        vo2_est = base_prof.vo2_max_ml_min_kg
        vla_est = base_prof.vlamax_mmol_l_s
        fatmax_est = ParameterEstimate(0.85 * lt1_est.value, None, "derived")
        cho_val = float(base_prof.cho_g_per_h_at_lt2 or 0.0)

    return EnhancedFitResult(
        calibration_level=level,
        cp=ParameterEstimate(cp_val, cp_sd, "prior_guided" if cp_target else "power_fit"),
        w_prime_kj=ParameterEstimate(wp_j / 1000.0, wp_sd_j / 1000.0, "prior_guided" if map_target else "power_fit"),
        p_max=ParameterEstimate(pmax_val, pmax_sd, "power_fit"),
        endurance_decay_w=decay_val,
        tau_aero_s=tau_aero,
        lt1=lt1_est,
        lt2=lt2_est,
        vo2_max_ml_min_kg=vo2_est,
        vlamax_mmol_l_s=vla_est,
        fatmax=fatmax_est,
        cho_g_per_h_at_lt2=cho_val,
        map_watts=map_val,
        p_vo2max_cpet_w=p_vo2max_cpet,
    )


def _mader_thresholds(
    vo2_max: float, vlamax: float, weight_kg: float = 70.0, ge: float = 0.215
) -> dict[str, float]:
    """Compute MLSS, LT1, and FatMax directly from Mader steady-state kinetics."""
    # VO2(P) = 350 + P * 60 / (20.9 * GE)
    vo2_base = 350.0
    slope = 60.0 / (20.9 * ge)
    p_vo2max = (vo2_max * weight_kg - vo2_base) / slope
    powers = np.linspace(60.0, p_vo2max * 0.985, 600)
    vo2_rel = (vo2_base + slope * powers) / weight_kg
    v_form, v_ox = mader_lactate_rates(vo2_rel, vo2_max, vlamax)

    diff = v_form - v_ox
    mlss_idx = int(np.argmin(np.abs(diff)))
    mlss_w = float(powers[mlss_idx])

    ratio = v_form / np.maximum(v_ox, 1e-9)
    lt1_idx = int(np.argmin(np.abs(ratio - 0.25)))
    lt1_w = float(powers[lt1_idx])

    fat_flux = np.maximum(0.0, v_ox - v_form)
    fat_idx = int(np.argmax(fat_flux))
    fatmax_w = float(powers[fat_idx])
    return {
        "p_vo2max_w": round(p_vo2max, 1),
        "mlss_w": round(mlss_w, 1),
        "lt1_w": round(lt1_w, 1),
        "fatmax_w": round(fatmax_w, 1),
        "mlss_pct_vo2max": round(float(vo2_rel[mlss_idx] / vo2_max * 100.0), 1),
        "lt1_pct_vo2max": round(float(vo2_rel[lt1_idx] / vo2_max * 100.0), 1),
        "fatmax_pct_vo2max": round(float(vo2_rel[fat_idx] / vo2_max * 100.0), 1),
    }


def build_fig01_sensitivity() -> dict[str, object]:
    """Figure 1: 2x3 one-at-a-time parameter sensitivity sweeps."""
    W, H = 980, 680
    lines = _svg_header(
        W,
        H,
        "Parameter sensitivity across the unified model",
        "One-at-a-time sweeps around a 70 kg reference rider (CP = 290 W, W′ = 18 kJ, Pmax = 1150 W, A = 14 W, VO₂max = 65, VLamax = 0.55).",
        "Six-panel chart showing how Pmax, W prime, CP, endurance decay A, VLamax, and VO2max with gross efficiency shape the power-duration curve and metabolic thresholds.",
    )

    ts = np.geomspace(1.0, 14400.0, 120)
    base = {"cp": 290.0, "w_prime_j": 18000.0, "p_max": 1150.0, "endurance_decay_w": 14.0}
    panel_w, panel_h = 296, 266
    xs0 = [28, 342, 656]
    ys0 = [90, 384]

    def draw_pd_panel(
        px: int,
        py: int,
        title: str,
        note: str,
        series: list[tuple[str, str, np.ndarray, str]],
        y_min: float,
        y_max: float,
        y_ticks: list[int],
        t_min: float = 1.0,
        t_max: float = 14400.0,
        x_ticks: list[tuple[float, str]] | None = None,
    ) -> None:
        lines.append(
            f'  <rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" rx="12" fill="{CARD}" stroke="{BORDER}" />'
        )
        lines.append(
            f'  <text x="{px + 14}" y="{py + 24}" fill="{INK}" font-family="{SANS}" font-size="13" font-weight="700">{_esc(title)}</text>'
        )
        lines.append(
            f'  <text x="{px + 14}" y="{py + 40}" fill="{MUTED}" font-family="{SANS}" font-size="11">{_esc(note)}</text>'
        )
        pl, pr, pt, pb = px + 44, px + panel_w - 14, py + 54, py + panel_h - 46
        pw, ph = pr - pl, pb - pt
        x_of = lambda t: pl + (math.log(t) - math.log(t_min)) / (math.log(t_max) - math.log(t_min)) * pw
        y_of = lambda p: pt + (y_max - p) / (y_max - y_min) * ph

        for yt in y_ticks:
            yy = y_of(yt)
            lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" />')
            lines.append(
                f'  <text x="{pl - 6}" y="{yy + 3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{yt}</text>'
            )
        ticks = x_ticks or [(1, "1s"), (10, "10s"), (60, "1m"), (600, "10m"), (3600, "1h"), (14400, "4h")]
        for xt, lbl in ticks:
            xx = x_of(xt)
            lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" />')
            lines.append(
                f'  <text x="{xx:.1f}" y="{pb + 14}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="9.5">{lbl}</text>'
            )

        mask = (ts >= t_min) & (ts <= t_max)
        t_sub = ts[mask]
        for label, color, vals, dash in series:
            v_sub = np.clip(vals[mask], y_min, y_max)
            d_str = _polyline([x_of(float(t)) for t in t_sub], [y_of(float(v)) for v in v_sub])
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            lines.append(
                f'  <path d="{d_str}" fill="none" stroke="{color}" stroke-width="2.1"{dash_attr} />'
            )

        # Compact inline legend at bottom
        lx = px + 14
        ly = py + panel_h - 14
        for label, color, _, dash in series:
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            lines.append(
                f'  <line x1="{lx}" y1="{ly - 4}" x2="{lx + 14}" y2="{ly - 4}" stroke="{color}" stroke-width="2.2"{dash_attr} />'
            )
            lines.append(
                f'  <text x="{lx + 18}" y="{ly}" fill="{INK}" font-family="{SANS}" font-size="10">{_esc(label)}</text>'
            )
            lx += max(72, len(label) * 6 + 24)

    # Panel (a): Pmax
    draw_pd_panel(
        xs0[0], ys0[0],
        "(a) Alactic ceiling Pmax",
        "Shifts 1–30 s sprint power only; > 2 min unchanged",
        [
            ("800 W", SLATE, _ompd_curve(ts, **{**base, "p_max": 800.0}), "4 3"),
            ("1150 W", TEAL, _ompd_curve(ts, **base), ""),
            ("1500 W", CRIMSON, _ompd_curve(ts, **{**base, "p_max": 1500.0}), ""),
        ],
        200, 1550, [300, 600, 900, 1200, 1500], t_min=1.0, t_max=300.0,
        x_ticks=[(1, "1s"), (5, "5s"), (15, "15s"), (60, "1m"), (300, "5m")],
    )

    # Panel (b): W'
    draw_pd_panel(
        xs0[1], ys0[0],
        "(b) Severe work capacity W′",
        "Lifts the 30 s – 15 min shoulder above CP",
        [
            ("10 kJ", SLATE, _ompd_curve(ts, **{**base, "w_prime_j": 10000.0}), "4 3"),
            ("18 kJ", TEAL, _ompd_curve(ts, **base), ""),
            ("28 kJ", PLUM, _ompd_curve(ts, **{**base, "w_prime_j": 28000.0}), ""),
        ],
        250, 900, [300, 450, 600, 750, 900], t_min=15.0, t_max=3600.0,
        x_ticks=[(15, "15s"), (60, "1m"), (180, "3m"), (600, "10m"), (3600, "1h")],
    )

    # Panel (c): CP
    draw_pd_panel(
        xs0[2], ys0[0],
        "(c) Critical Power (CP)",
        "Translates the entire 3 min – 4 h curve vertically",
        [
            ("240 W", SLATE, _ompd_curve(ts, **{**base, "cp": 240.0}), "4 3"),
            ("290 W", TEAL, _ompd_curve(ts, **base), ""),
            ("340 W", ATP, _ompd_curve(ts, **{**base, "cp": 340.0}), ""),
        ],
        180, 500, [200, 275, 350, 425, 500], t_min=120.0, t_max=14400.0,
        x_ticks=[(120, "2m"), (300, "5m"), (1200, "20m"), (3600, "1h"), (14400, "4h")],
    )

    # Panel (d): Endurance decay A
    draw_pd_panel(
        xs0[0], ys0[1],
        "(d) Prolonged fade A (> 30 min)",
        "Controls aerobic drift past T_CPmax = 30 min",
        [
            ("0 W", TEAL, _ompd_curve(ts, **{**base, "endurance_decay_w": 0.0}), "4 3"),
            ("14 W", AMBER, _ompd_curve(ts, **base), ""),
            ("28 W", CRIMSON, _ompd_curve(ts, **{**base, "endurance_decay_w": 28.0}), ""),
        ],
        210, 340, [220, 250, 280, 310, 340], t_min=600.0, t_max=14400.0,
        x_ticks=[(600, "10m"), (1800, "30m"), (3600, "1h"), (7200, "2h"), (14400, "4h")],
    )

    # Panel (e): VLamax effect on Mader lactate balance & thresholds
    px, py = xs0[1], ys0[1]
    lines.append(
        f'  <rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" rx="12" fill="{CARD}" stroke="{BORDER}" />'
    )
    lines.append(
        f'  <text x="{px + 14}" y="{py + 24}" fill="{INK}" font-family="{SANS}" font-size="13" font-weight="700">(e) Glycolytic rate VLamax (Mader)</text>'
    )
    lines.append(
        f'  <text x="{px + 14}" y="{py + 40}" fill="{MUTED}" font-family="{SANS}" font-size="11">Fixed VO₂max = 65: higher VLamax lowers MLSS &amp; FatMax</text>'
    )
    pl, pr, pt, pb = px + 46, px + panel_w - 14, py + 54, py + panel_h - 46
    pw, ph = pr - pl, pb - pt
    p_grid = np.linspace(120.0, 380.0, 120)
    vo2_rel = (350.0 + p_grid * 60.0 / (20.9 * 0.215)) / 70.0
    x_of_p = lambda p: pl + (p - 120.0) / (380.0 - 120.0) * pw
    y_of_r = lambda r: pt + (0.08 - r) / 0.08 * ph
    for yt in [0.0, 0.02, 0.04, 0.06, 0.08]:
        yy = y_of_r(yt)
        lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{pl - 6}" y="{yy + 3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="9">{yt:.2f}</text>'
        )
    for xt in [150, 200, 250, 300, 350]:
        xx = x_of_p(xt)
        lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{xx:.1f}" y="{pb + 14}" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{xt}W</text>'
        )
    _, v_ox = mader_lactate_rates(vo2_rel, 65.0, 0.55)
    lines.append(
        f'  <path d="{_polyline([x_of_p(float(p)) for p in p_grid], [y_of_r(float(min(0.08, v))) for v in v_ox])}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="5 3" />'
    )
    vlamax_summary = {}
    for vl, col, lbl in [(0.30, TEAL, "0.30"), (0.55, AMBER, "0.55"), (0.85, CRIMSON, "0.85")]:
        vf, _ = mader_lactate_rates(vo2_rel, 65.0, vl)
        res = _mader_thresholds(65.0, vl)
        vlamax_summary[str(vl)] = res
        lines.append(
            f'  <path d="{_polyline([x_of_p(float(p)) for p in p_grid], [y_of_r(float(min(0.08, v))) for v in vf])}" fill="none" stroke="{col}" stroke-width="2.1" />'
        )
        # Mark MLSS intersection dot
        v_at_mlss = float(mader_lactate_rates((350.0 + res["mlss_w"] * 60.0 / (20.9 * 0.215)) / 70.0, 65.0, vl)[1])
        lines.append(
            f'  <circle cx="{x_of_p(res["mlss_w"]):.1f}" cy="{y_of_r(v_at_mlss):.1f}" r="4" fill="{col}" stroke="{CARD}" stroke-width="1.5" />'
        )
    lx, ly = px + 14, py + panel_h - 14
    for lbl, col, dash in [("Oxidation", INK, "5 3"), ("0.30", TEAL, ""), ("0.55", AMBER, ""), ("0.85", CRIMSON, "")]:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <line x1="{lx}" y1="{ly - 4}" x2="{lx + 12}" y2="{ly - 4}" stroke="{col}" stroke-width="2.1"{da} />')
        lines.append(f'  <text x="{lx + 16}" y="{ly}" fill="{INK}" font-family="{SANS}" font-size="9.5">{lbl}</text>')
        lx += 70 if lbl == "Oxidation" else 56

    # Panel (f): VO2max & GE sweep on MLSS and FatMax
    px, py = xs0[2], ys0[1]
    lines.append(
        f'  <rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" rx="12" fill="{CARD}" stroke="{BORDER}" />'
    )
    lines.append(
        f'  <text x="{px + 14}" y="{py + 24}" fill="{INK}" font-family="{SANS}" font-size="13" font-weight="700">(f) VO₂max &amp; Gross Efficiency</text>'
    )
    lines.append(
        f'  <text x="{px + 14}" y="{py + 40}" fill="{MUTED}" font-family="{SANS}" font-size="11">MLSS power (W) at VLamax = 0.55 across VO₂max &amp; GE</text>'
    )
    pl, pr, pt, pb = px + 44, px + panel_w - 14, py + 54, py + panel_h - 46
    pw, ph = pr - pl, pb - pt
    vo2_vals = np.linspace(50.0, 80.0, 31)
    x_of_v = lambda v: pl + (v - 50.0) / 30.0 * pw
    y_of_w = lambda w: pt + (440.0 - w) / 260.0 * ph
    for yt in [200, 260, 320, 380, 440]:
        yy = y_of_w(yt)
        lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{pl - 6}" y="{yy + 3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{yt}</text>'
        )
    for xt in [50, 60, 70, 80]:
        xx = x_of_v(xt)
        lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{xx:.1f}" y="{pb + 14}" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{xt}</text>'
        )
    ge_summary = {}
    for ge, col, dash, lbl in [
        (0.20, SLATE, "4 3", "GE 20%"),
        (0.22, TEAL, "", "GE 22%"),
        (0.24, ATP, "", "GE 24%"),
    ]:
        mlss_pts = [_mader_thresholds(float(v), 0.55, ge=ge)["mlss_w"] for v in vo2_vals]
        ge_summary[f"{int(ge * 100)}pct_at_65"] = _mader_thresholds(65.0, 0.55, ge=ge)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(
            f'  <path d="{_polyline([x_of_v(float(v)) for v in vo2_vals], [y_of_w(float(w)) for w in mlss_pts])}" fill="none" stroke="{col}" stroke-width="2.2"{da} />'
        )
    lx, ly = px + 14, py + panel_h - 14
    for lbl, col, dash in [("GE 20%", SLATE, "4 3"), ("GE 22%", TEAL, ""), ("GE 24%", ATP, "")]:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <line x1="{lx}" y1="{ly - 4}" x2="{lx + 14}" y2="{ly - 4}" stroke="{col}" stroke-width="2.2"{da} />')
        lines.append(f'  <text x="{lx + 18}" y="{ly}" fill="{INK}" font-family="{SANS}" font-size="10">{lbl}</text>')
        lx += 86

    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig01-parameter-sensitivity.svg", lines)
    return {"vlamax_sweep": vlamax_summary, "ge_sweep": ge_summary}


def build_fig02_archetypes() -> dict[str, object]:
    """Figure 2: Sprinter vs All-Rounder vs Climber/Diesel stacked decomposition."""
    W, H = 980, 440
    lines = _svg_header(
        W,
        H,
        "Energy-system decomposition across three 70 kg rider archetypes",
        "Stacked Alactic (PCr), Lactic (glycolytic), and Aerobic (oxidative) contributions fitted by fit_capacity_model() from 1 s to 4 h.",
        "Three stacked area plots comparing Sprinter, All-Rounder, and Climber/Diesel power-duration profiles decomposed into alactic, lactic, and aerobic components.",
    )

    sample_t = np.array([1, 5, 10, 15, 30, 60, 120, 180, 300, 480, 600, 900, 1200, 1800, 3600, 7200, 14400], dtype=float)
    archetypes = [
        ("Sprinter", {"cp": 255.0, "w_prime_j": 27000.0, "p_max": 1520.0, "endurance_decay_w": 20.0}),
        ("All-rounder", {"cp": 295.0, "w_prime_j": 18500.0, "p_max": 1150.0, "endurance_decay_w": 13.0}),
        ("Climber / Diesel", {"cp": 330.0, "w_prime_j": 11500.0, "p_max": 820.0, "endurance_decay_w": 7.0}),
    ]
    plot_t = np.geomspace(1.0, 14400.0, 90)
    panel_w, panel_h = 296, 300
    xs0 = [28, 342, 656]
    py = 92
    summary = {}

    for idx, (name, params) in enumerate(archetypes):
        obs_p = _ompd_curve(sample_t, **params)
        profile = fit_capacity_model(sample_t, obs_p, weight_kg=70.0)
        decomp = decompose_power_curve(profile, durations_s=plot_t)
        tau_a = _tau_aero_meyer(profile.cp.value, 70.0)
        # Recompute aerobic/alactic/lactic shares using fitness-scaled Meyer tau_aero (Upgrade 4)
        fade_v = profile.endurance_decay_w * np.maximum(0.0, np.log(plot_t / 1800.0))
        tot_v = np.array([pt_d.total_watts for pt_d in decomp])
        aero_v = np.minimum(tot_v, np.maximum(0.0, profile.cp.value - fade_v) * (1.0 - np.exp(-plot_t / tau_a)))
        an_v = np.maximum(0.0, tot_v - aero_v)
        alac_v = an_v * np.exp(-plot_t / 10.0)
        lac_v = an_v - alac_v

        summary[name] = {
            "p_max_w": round(profile.p_max.value, 1),
            "e_alac_kj": round(profile.e_alac_kj.value, 2),
            "w_prime_kj": round(profile.w_prime_kj.value, 1),
            "vlamax": round(profile.vlamax_mmol_l_s.value, 2),
            "cp_w": round(profile.cp.value, 1),
            "map_w": round(profile.map_watts.value, 1),
            "tau_aero_s": round(tau_a, 1),
            "vo2max": round(profile.vo2_max_ml_min_kg.value, 1) if profile.vo2_max_ml_min_kg else None,
            "lt1_w": round(profile.lt1.value, 1),
            "lt2_w": round(profile.lt2.value, 1),
            "fatmax_w": round(profile.fatmax.value, 1),
            "fade_w": round(profile.endurance_decay_w, 1),
        }

        px = xs0[idx]
        lines.append(
            f'  <rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" rx="12" fill="{CARD}" stroke="{BORDER}" />'
        )
        lines.append(
            f'  <text x="{px + 14}" y="{py + 24}" fill="{INK}" font-family="{SANS}" font-size="14" font-weight="700">{_esc(name)}</text>'
        )
        sub = f"CP {profile.cp.value:.0f} W · W′ {profile.w_prime_kj.value:.1f} kJ · Pmax {profile.p_max.value:.0f} W"
        lines.append(
            f'  <text x="{px + 14}" y="{py + 41}" fill="{MUTED}" font-family="{MONO}" font-size="10">{_esc(sub)}</text>'
        )
        sub2 = f"τ_aero {tau_a:.1f} s · VLamax {profile.vlamax_mmol_l_s.value:.2f} · VO₂max {profile.vo2_max_ml_min_kg.value:.1f}"
        lines.append(
            f'  <text x="{px + 14}" y="{py + 56}" fill="{TEAL}" font-family="{MONO}" font-size="10">{_esc(sub2)}</text>'
        )

        pl, pr, pt, pb = px + 44, px + panel_w - 14, py + 70, py + panel_h - 32
        pw, ph = pr - pl, pb - pt
        y_max = 1600.0
        x_of = lambda t: pl + math.log(t) / math.log(14400.0) * pw
        y_of = lambda p: pt + (y_max - p) / y_max * ph

        for yt in [0, 400, 800, 1200, 1600]:
            yy = y_of(yt)
            lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" />')
            lines.append(
                f'  <text x="{pl - 6}" y="{yy + 3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{yt}</text>'
            )
        for xt, lbl in [(1, "1s"), (10, "10s"), (60, "1m"), (600, "10m"), (3600, "1h"), (14400, "4h")]:
            xx = x_of(xt)
            lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" />')
            lines.append(
                f'  <text x="{xx:.1f}" y="{pb + 14}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="9.5">{lbl}</text>'
            )

        xs = [x_of(float(t_d)) for t_d in plot_t]
        y_zero = [y_of(0.0)] * len(plot_t)
        y_aero = [y_of(float(v)) for v in aero_v]
        y_lac = [y_of(float(a + l)) for a, l in zip(aero_v, lac_v)]
        y_tot = [y_of(float(min(y_max, v))) for v in tot_v]

        lines.append(f'  <path d="{_band_path(xs, y_aero, y_zero)}" fill="{TEAL}" opacity="0.30" />')
        lines.append(f'  <path d="{_band_path(xs, y_lac, y_aero)}" fill="{PLUM}" opacity="0.30" />')
        lines.append(f'  <path d="{_band_path(xs, y_tot, y_lac)}" fill="{CRIMSON}" opacity="0.28" />')
        lines.append(f'  <path d="{_polyline(xs, y_tot)}" fill="none" stroke="{INK}" stroke-width="2" />')

    # Shared legend at bottom
    lx, ly = 210, 420
    for lbl, col, op in [
        ("Alactic (PCr)", CRIMSON, "0.45"),
        ("Lactic (glycolytic)", PLUM, "0.45"),
        ("Aerobic (oxidative)", TEAL, "0.45"),
        ("Total fitted curve", INK, "1"),
    ]:
        if op == "1":
            lines.append(f'  <line x1="{lx}" y1="{ly - 4}" x2="{lx + 16}" y2="{ly - 4}" stroke="{col}" stroke-width="2.2" />')
        else:
            lines.append(f'  <rect x="{lx}" y="{ly - 10}" width="14" height="10" rx="2" fill="{col}" opacity="{op}" />')
        lines.append(f'  <text x="{lx + 20}" y="{ly}" fill="{INK}" font-family="{SANS}" font-size="12">{lbl}</text>')
        lx += 145

    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig02-rider-archetypes.svg", lines)
    return summary


def build_fig03_calibration() -> dict[str, object]:
    """Figure 3: Progressive Level 1 -> Level 2 -> Level 3 calibration with all 5 Model 1 upgrades."""
    W, H = 980, 470
    lines = _svg_header(
        W,
        H,
        "Progressive calibration: Level 1 → Level 2 → Level 3 (with test-integration upgrades)",
        "Sparse noisy field curve (missing 3–30 min efforts & 15 s sprint) anchored by LT/VT fusion, CPET pVO₂max prior, and 15 s sprint.",
        "Two-panel figure comparing fitted curves with uncertainty bands and 6-parameter error bars across Level 1 power-only, Level 2 fused LT/VT priors, and Level 3 enhanced lab calibration.",
    )

    weight_kg = 70.0
    true_vo2max = 65.0
    true_vlamax = 0.50
    true_ge = 0.22
    true_mader = _mader_thresholds(true_vo2max, true_vlamax, weight_kg=weight_kg, ge=true_ge)
    true_mlss = true_mader["mlss_w"]
    true_lt1 = true_mader["lt1_w"]
    # Realistic slight CP-MLSS separation (~10.3 W, Micheli et al. 2025)
    true_cp = true_mlss / 0.96
    true_wp = 18500.0
    true_pmax = 1160.0
    true_fade = 13.0
    true_p_vo2max = true_mader["p_vo2max_w"]

    # Sparse noisy field observations: missing 15 s sprint AND missing 3-30 min maximal efforts!
    rng = np.random.default_rng(42)
    obs_t = np.array([1, 5, 30, 60, 120, 3600, 7200], dtype=float)
    truth_obs = _ompd_curve(
        obs_t, cp=true_cp, w_prime_j=true_wp, p_max=true_pmax, endurance_decay_w=true_fade
    )
    noise = rng.normal(0.0, 0.032, size=obs_t.size)
    obs_p = truth_obs * (1.0 + noise)
    # Slightly submaximal 1-2 h rides common in real training blocks
    obs_p[-2:] *= 0.955

    # Level 1: Power-only (enhanced v1 solver, no priors)
    prof1 = fit_enhanced_model_v1(obs_t, obs_p, weight_kg=weight_kg)

    # Level 2: Inverse-variance fusion of Wearable VT1/VT2 (±5%) + Field/Blood LT1/LT2 (±3%)
    # Simulating realistic slight wearable underestimation (Gouw et al., 2022) fused with blood thresholds
    prof2 = fit_enhanced_model_v1(
        obs_t,
        obs_p,
        weight_kg=weight_kg,
        t1_obs=[(true_lt1, 0.03), (true_lt1 * 0.97, 0.05)],
        t2_obs=[(true_mlss, 0.03), (true_mlss * 0.96, 0.05)],
    )

    # Level 3: Enhanced Lab (+ CPET pVO2max prior on MAP + 15 s sprint injected into MMP + Lactate step)
    vo2_base = 350.0
    slope = 60.0 / (20.9 * true_ge)
    cpet_powers = [150.0, 200.0, 250.0, 300.0, 350.0]
    cpet = CpetTest(
        stages=tuple(
            CpetStage(power_watts=p, vo2_ml_min=vo2_base + slope * p) for p in cpet_powers
        ),
        vo2_max_ml_min=true_vo2max * weight_kg,
    )
    la_powers = [160.0, 200.0, 240.0, 280.0, 315.0, 350.0]
    vo2_la = (vo2_base + slope * np.array(la_powers)) / weight_kg
    vf, vo = mader_lactate_rates(vo2_la, true_vo2max, true_vlamax)
    submax_r = np.minimum(1.0, vf / np.maximum(vo, 1e-9)) ** 2
    cum_ex = np.cumsum(np.maximum(0.0, vf - vo) * 180.0)
    la_vals = 1.0 + 2.2 * submax_r + 0.55 * cum_ex
    true_15s_p = float(_ompd_curve(np.array([15.0]), cp=true_cp, w_prime_j=true_wp, p_max=true_pmax, endurance_decay_w=true_fade)[0])
    lactate = LactateStepTest(
        stages=tuple(
            LactateStage(power_watts=float(p), lactate_mmol_l=float(round(la, 2)), duration_s=180)
            for p, la in zip(la_powers, la_vals)
        ),
        sprint_power_watts=round(true_15s_p, 1),
        sprint_duration_s=15.0,
        sprint_delta_lactate_mmol_l=round(true_vlamax * (15.0 - 3.5), 2),
    )
    prof3 = fit_enhanced_model_v1(
        obs_t,
        obs_p,
        weight_kg=weight_kg,
        t1_obs=[(true_lt1, 0.03), (true_lt1 * 0.97, 0.05)],
        t2_obs=[(true_mlss, 0.03), (true_mlss * 0.96, 0.05)],
        lactate_test=lactate,
        cpet_test=cpet,
    )
    # Also compute CPET-only Level 3 (preserving measured VT1/VT2 without lactate step test)
    prof3_cpet_only = fit_enhanced_model_v1(
        obs_t,
        obs_p,
        weight_kg=weight_kg,
        t1_obs=[(true_lt1, 0.05)],
        t2_obs=[(true_mlss, 0.05)],
        cpet_test=cpet,
    )

    # Left panel: Curve + ±1 SD ribbon (15 s .. 7200 s)
    px, py, pw_box, ph_box = 28, 92, 470, 346
    lines.append(
        f'  <rect x="{px}" y="{py}" width="{pw_box}" height="{ph_box}" rx="12" fill="{CARD}" stroke="{BORDER}" />'
    )
    lines.append(
        f'  <text x="{px + 16}" y="{py + 25}" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">Fitted curve &amp; uncertainty ribbon (15 s – 2 h)</text>'
    )
    pl, pr, pt, pb = px + 48, px + pw_box - 16, py + 44, py + ph_box - 50
    pw, ph = pr - pl, pb - pt
    t_lo, t_hi = 15.0, 7200.0
    y_lo, y_hi = 210.0, 820.0
    x_of = lambda t: pl + (math.log(t) - math.log(t_lo)) / (math.log(t_hi) - math.log(t_lo)) * pw
    y_of = lambda p: pt + (y_hi - p) / (y_hi - y_lo) * ph

    for yt in [250, 400, 550, 700, 800]:
        yy = y_of(yt)
        lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{pl - 6}" y="{yy + 3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{yt}</text>'
        )
    for xt, lbl in [(15, "15s"), (60, "1m"), (300, "5m"), (1800, "30m"), (7200, "2h")]:
        xx = x_of(xt)
        lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{xx:.1f}" y="{pb + 14}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="9.5">{lbl}</text>'
        )

    grid_t = np.geomspace(t_lo, t_hi, 80)
    xs = [x_of(float(t)) for t in grid_t]

    def curve_and_ci(pr_obj: EnhancedFitResult) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        mu = _ompd_curve(
            grid_t,
            cp=pr_obj.cp.value,
            w_prime_j=pr_obj.w_prime_kj.value * 1000.0,
            p_max=pr_obj.p_max.value,
            endurance_decay_w=pr_obj.endurance_decay_w,
        )
        cp_sd = pr_obj.cp.stderr or 0.0
        wp_sd = (pr_obj.w_prime_kj.stderr or 0.0) * 1000.0
        sd = np.sqrt(cp_sd**2 + (wp_sd / np.maximum(grid_t, 15.0)) ** 2)
        return mu, mu - sd, mu + sd

    mu1, lo1, hi1 = curve_and_ci(prof1)
    mu2, _, _ = curve_and_ci(prof2)
    mu3, lo3, hi3 = curve_and_ci(prof3)

    lines.append(
        f'  <path d="{_band_path(xs, [y_of(float(min(y_hi, v))) for v in hi1], [y_of(float(max(y_lo, v))) for v in lo1])}" fill="{AMBER}" opacity="0.18" />'
    )
    lines.append(
        f'  <path d="{_band_path(xs, [y_of(float(min(y_hi, v))) for v in hi3], [y_of(float(max(y_lo, v))) for v in lo3])}" fill="{TEAL}" opacity="0.24" />'
    )
    truth_y = _ompd_curve(grid_t, cp=true_cp, w_prime_j=true_wp, p_max=true_pmax, endurance_decay_w=true_fade)
    lines.append(
        f'  <path d="{_polyline(xs, [y_of(float(min(y_hi, p))) for p in truth_y])}" fill="none" stroke="{INK}" stroke-width="1.8" stroke-dasharray="5 3" />'
    )
    lines.append(
        f'  <path d="{_polyline(xs, [y_of(float(min(y_hi, v))) for v in mu1])}" fill="none" stroke="{AMBER}" stroke-width="1.8" />'
    )
    lines.append(
        f'  <path d="{_polyline(xs, [y_of(float(min(y_hi, v))) for v in mu2])}" fill="none" stroke="{PLUM}" stroke-width="1.8" />'
    )
    lines.append(
        f'  <path d="{_polyline(xs, [y_of(float(min(y_hi, v))) for v in mu3])}" fill="none" stroke="{TEAL}" stroke-width="2.2" />'
    )
    # Field points (orange dots) + Lab 15s sprint & CPET pVO2max anchors (teal diamonds)
    for t_o, p_o in zip(obs_t, obs_p):
        if t_lo <= t_o <= t_hi:
            lines.append(
                f'  <circle cx="{x_of(float(t_o)):.1f}" cy="{y_of(float(min(y_hi, p_o))):.1f}" r="3.6" fill="{ATP}" stroke="{CARD}" stroke-width="1" />'
            )
    for t_lab, p_lab in [(15.0, true_15s_p), (300.0, true_p_vo2max)]:
        cx_l, cy_l = x_of(t_lab), y_of(p_lab)
        lines.append(
            f'  <polygon points="{cx_l:.1f},{cy_l-5:.1f} {cx_l+5:.1f},{cy_l:.1f} {cx_l:.1f},{cy_l+5:.1f} {cx_l-5:.1f},{cy_l:.1f}" fill="{TEAL}" stroke="{CARD}" stroke-width="1.2" />'
        )

    lx, ly = px + 16, py + ph_box - 14
    for lbl, col, dash in [
        ("Truth", INK, "5 3"),
        ("L1 Power", AMBER, ""),
        ("L2 LT+VT", PLUM, ""),
        ("L3 Lab+", TEAL, ""),
    ]:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <line x1="{lx}" y1="{ly - 4}" x2="{lx + 14}" y2="{ly - 4}" stroke="{col}" stroke-width="2.2"{da} />')
        lines.append(f'  <text x="{lx + 18}" y="{ly}" fill="{INK}" font-family="{SANS}" font-size="10.5">{lbl}</text>')
        lx += 108

    # Right panel: 6-parameter recovery with ±1 SD error bars (now includes W'!)
    rx, ry, rw, rh = 514, 92, 438, 346
    lines.append(
        f'  <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="12" fill="{CARD}" stroke="{BORDER}" />'
    )
    lines.append(
        f'  <text x="{rx + 16}" y="{ry + 25}" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">Parameter recovery &amp; ±1 SD uncertainty</text>'
    )
    lines.append(
        f'  <text x="{rx + 16}" y="{ry + 42}" fill="{MUTED}" font-family="{SANS}" font-size="11">Relative error vs. truth · CPET pVO₂max &amp; 15 s sprint tighten W′</text>'
    )

    metrics = [
        ("CP (W)", true_cp, prof1.cp, prof2.cp, prof3.cp),
        ("W′ (kJ)", true_wp / 1000.0, prof1.w_prime_kj, prof2.w_prime_kj, prof3.w_prime_kj),
        ("LT2 / MLSS", true_mlss, prof1.lt2, prof2.lt2, prof3.lt2),
        ("LT1 (W)", true_lt1, prof1.lt1, prof2.lt1, prof3.lt1),
        ("VO₂max", true_vo2max, prof1.vo2_max_ml_min_kg, prof2.vo2_max_ml_min_kg, prof3.vo2_max_ml_min_kg),
        ("VLamax", true_vlamax, prof1.vlamax_mmol_l_s, prof2.vlamax_mmol_l_s, prof3.vlamax_mmol_l_s),
    ]
    bar_l, bar_r = rx + 114, rx + rw - 22
    x_err = lambda pct: bar_l + (max(-35.0, min(35.0, pct)) + 35.0) / 70.0 * (bar_r - bar_l)
    top_y, bot_y = ry + 60, ry + rh - 36
    for tick in [-30, -15, 0, 15, 30]:
        xx = x_err(tick)
        col = INK if tick == 0 else GRID
        da = ' stroke-dasharray="4 3"' if tick == 0 else ""
        lines.append(f'  <line x1="{xx:.1f}" y1="{top_y - 6}" x2="{xx:.1f}" y2="{bot_y}" stroke="{col}"{da} />')
        lines.append(
            f'  <text x="{xx:.1f}" y="{bot_y + 15}" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{tick:+d}%</text>'
        )

    row_step = (bot_y - top_y) / len(metrics)
    for i, (mlabel, truth_v, e1, e2, e3) in enumerate(metrics):
        cy = top_y + (i + 0.5) * row_step
        lines.append(
            f'  <text x="{bar_l - 10}" y="{cy + 4:.1f}" text-anchor="end" fill="{INK}" font-family="{SANS}" font-size="11.2" font-weight="600">{_esc(mlabel)}</text>'
        )
        for j, (est, col) in enumerate([(e1, AMBER), (e2, PLUM), (e3, TEAL)]):
            assert est is not None
            yy = cy + (j - 1) * 9
            pct = (est.value - truth_v) / truth_v * 100.0
            sd_pct = ((est.stderr or 0.0) / truth_v) * 100.0
            x_lo, x_hi = x_err(pct - sd_pct), x_err(pct + sd_pct)
            lines.append(f'  <line x1="{x_lo:.1f}" y1="{yy:.1f}" x2="{x_hi:.1f}" y2="{yy:.1f}" stroke="{col}" stroke-width="2" />')
            lines.append(f'  <circle cx="{x_err(pct):.1f}" cy="{yy:.1f}" r="3.2" fill="{col}" />')

    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig03-progressive-calibration.svg", lines)

    def pack(p: EnhancedFitResult) -> dict[str, object]:
        return {
            "level": p.calibration_level,
            "cp": [round(p.cp.value, 1), round(p.cp.stderr or 0.0, 1)],
            "w_prime_kj": [round(p.w_prime_kj.value, 2), round(p.w_prime_kj.stderr or 0.0, 2)],
            "p_max": [round(p.p_max.value, 1), round(p.p_max.stderr or 0.0, 1)],
            "tau_aero_s": round(p.tau_aero_s, 1),
            "lt1": [round(p.lt1.value, 1), round(p.lt1.stderr or 0.0, 1)],
            "lt2": [round(p.lt2.value, 1), round(p.lt2.stderr or 0.0, 1)],
            "vo2max": [round(p.vo2_max_ml_min_kg.value, 1), round(p.vo2_max_ml_min_kg.stderr or 0.0, 1)],
            "vlamax": [round(p.vlamax_mmol_l_s.value, 3), round(p.vlamax_mmol_l_s.stderr or 0.0, 3)],
            "cho_g_h": round(p.cho_g_per_h_at_lt2, 1),
            "p_vo2max_cpet_w": round(p.p_vo2max_cpet_w, 1) if p.p_vo2max_cpet_w is not None else None,
        }

    return {
        "truth": {
            "cp_w": round(true_cp, 1),
            "mlss_w": round(true_mlss, 1),
            "lt1_w": round(true_lt1, 1),
            "p_vo2max_w": round(true_p_vo2max, 1),
            "vo2max": true_vo2max,
            "vlamax": true_vlamax,
            "ge": true_ge,
            "w_prime_kj": round(true_wp / 1000.0, 1),
            "p_15s_w": round(true_15s_p, 1),
            "fatmax_w": true_mader["fatmax_w"],
        },
        "level1": pack(prof1),
        "level2": pack(prof2),
        "level3": pack(prof3),
        "level3_cpet_only": pack(prof3_cpet_only),
    }


def build_fig04_durability_and_wprime() -> dict[str, object]:
    """Figure 4: 2D durability surface P(t, E) + simulated 2.5 h race W' balance."""
    W, H = 980, 440
    lines = _svg_header(
        W,
        H,
        "Durability surface P(t, E) and fatigue-aware W′ balance",
        "Left: capacity decay across 0, 15, and 30 kJ/kg work. Right: simulated 2.5 h race with four supra-CP attacks and a mid-race coast.",
        "Two-panel figure showing fresh vs fatigued power-duration curves and a 1 Hz simulated road race with drifting CP(E) and remaining W prime balance.",
    )

    sample_t = np.array([1, 5, 15, 30, 60, 180, 300, 600, 1200, 1800, 3600, 7200], dtype=float)
    fresh_p = _ompd_curve(sample_t, cp=300.0, w_prime_j=19000.0, p_max=1150.0, endurance_decay_w=12.0)
    # Build synthetic fatigued after-work curves (onset 5 kJ/kg; CP drops ~5%/15kJ/kg, W' drops ~18%/15kJ/kg)
    after_work = {}
    for lvl in (0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0):
        ex = max(0.0, lvl - 5.0)
        cp_e = 300.0 * math.exp(-0.0042 * ex)
        wp_e = 19000.0 * math.exp(-0.015 * ex)
        after_work[lvl] = (
            sample_t,
            _ompd_curve(sample_t, cp=cp_e, w_prime_j=wp_e, p_max=1150.0, endurance_decay_w=12.0),
        )
    profile = fit_capacity_model(
        sample_t,
        fresh_p,
        weight_kg=70.0,
        after_work_curves=after_work,
        thresholds=ThresholdPriors(lt1_watts=225.0, lt2_watts=288.0),
        work_basis="above_t1_kj_kg",
    )

    # Left panel: Durability curves at 0, 15, 30 kJ/kg
    px, py, pw_box, ph_box = 28, 92, 410, 316
    lines.append(
        f'  <rect x="{px}" y="{py}" width="{pw_box}" height="{ph_box}" rx="12" fill="{CARD}" stroke="{BORDER}" />'
    )
    lines.append(
        f'  <text x="{px + 16}" y="{py + 25}" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">Durability surface P(t, E)</text>'
    )
    assert profile.durability is not None
    dur = profile.durability
    lines.append(
        f'  <text x="{px + 16}" y="{py + 42}" fill="{MUTED}" font-family="{MONO}" font-size="10">At 15 kJ/kg: CP −{dur.cp_drop_15_kj_kg_pct:.1f}% · W′ −{dur.w_prime_drop_15_kj_kg_pct:.1f}%</text>'
    )
    pl, pr, pt, pb = px + 46, px + pw_box - 16, py + 58, py + ph_box - 48
    pw, ph = pr - pl, pb - pt
    t_lo, t_hi = 60.0, 3600.0
    y_lo, y_hi = 220.0, 560.0
    x_of = lambda t: pl + (math.log(t) - math.log(t_lo)) / (math.log(t_hi) - math.log(t_lo)) * pw
    y_of = lambda p: pt + (y_hi - p) / (y_hi - y_lo) * ph
    for yt in [250, 350, 450, 550]:
        yy = y_of(yt)
        lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{pl - 6}" y="{yy + 3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{yt}</text>'
        )
    for xt, lbl in [(60, "1m"), (180, "3m"), (600, "10m"), (1800, "30m"), (3600, "1h")]:
        xx = x_of(xt)
        lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{xx:.1f}" y="{pb + 14}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="9.5">{lbl}</text>'
        )
    grid_t = np.geomspace(t_lo, t_hi, 60)
    for work, col, dash, lbl in [
        (0.0, TEAL, "", "Fresh (0 kJ/kg)"),
        (15.0, AMBER, "6 3", "15 kJ/kg"),
        (30.0, CRIMSON, "2 3", "30 kJ/kg"),
    ]:
        ys = [y_of(min(y_hi, predict_capacity_power(profile, float(t), work_kj_kg=work))) for t in grid_t]
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <path d="{_polyline([x_of(float(t)) for t in grid_t], ys)}" fill="none" stroke="{col}" stroke-width="2.2"{da} />')
    lx, ly = px + 16, py + ph_box - 14
    for lbl, col, dash in [("0 kJ/kg", TEAL, ""), ("15 kJ/kg", AMBER, "6 3"), ("30 kJ/kg", CRIMSON, "2 3")]:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <line x1="{lx}" y1="{ly - 4}" x2="{lx + 16}" y2="{ly - 4}" stroke="{col}" stroke-width="2.2"{da} />')
        lines.append(f'  <text x="{lx + 20}" y="{ly}" fill="{INK}" font-family="{SANS}" font-size="10.5">{lbl}</text>')
        lx += 116

    # Right panel: 2.5 h race (9000 s) with 4 attacks + 5-min descent/coast
    n_s = 9000
    power = np.full(n_s, 210.0, dtype=float)
    # Tempo middle block
    power[1800:5400] = 248.0
    # 5-min descent/stop at 4500..4800
    power[4500:4800] = 0.0
    # Four severe-domain attacks
    power[1500:1680] = 380.0  # 3 min
    power[3300:3540] = 360.0  # 4 min
    power[6300:6480] = 370.0  # 3 min
    power[7800:8040] = 345.0  # 4 min final climb

    w_bal_j, cp_series = compute_w_prime_balance(power, profile, fatigue_aware=True)
    dw = compute_domain_work(power, profile.lt1.value, profile.lt2.value)

    rx, ry, rw, rh = 454, 92, 498, 316
    lines.append(
        f'  <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="12" fill="{CARD}" stroke="{BORDER}" />'
    )
    lines.append(
        f'  <text x="{rx + 16}" y="{ry + 25}" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">Simulated 2.5 h race: dynamic CP(E) &amp; W′ balance</text>'
    )
    sub_r = f"CP {cp_series[0]:.0f}→{cp_series[-1]:.0f} W · Min W′ {w_bal_j.min() / 1000:.1f} kJ · Work {dw.total_kj:.0f} kJ ({dw.above_t1_kj / dw.total_kj * 100:.0f}% > LT1)"
    lines.append(
        f'  <text x="{rx + 16}" y="{ry + 42}" fill="{MUTED}" font-family="{MONO}" font-size="10">{_esc(sub_r)}</text>'
    )
    pl, pr, pt, pb = rx + 46, rx + rw - 44, ry + 58, ry + rh - 48
    pw, ph = pr - pl, pb - pt
    x_t = lambda s: pl + s / n_s * pw
    y_p = lambda p: pt + (420.0 - p) / 420.0 * ph
    y_w = lambda kj: pt + (22.0 - kj) / 22.0 * ph

    for yt in [0, 100, 200, 300, 400]:
        yy = y_p(yt)
        lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{pl - 6}" y="{yy + 3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="9.5">{yt}</text>'
        )
    for wt in [0, 5, 10, 15, 20]:
        yy = y_w(wt)
        lines.append(
            f'  <text x="{pr + 6}" y="{yy + 3.5:.1f}" fill="{PLUM}" font-family="{MONO}" font-size="9.5">{wt}kJ</text>'
        )
    for xt, lbl in [(0, "0h"), (1800, "0.5h"), (3600, "1h"), (5400, "1.5h"), (7200, "2h"), (9000, "2.5h")]:
        xx = x_t(xt)
        lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" />')
        lines.append(
            f'  <text x="{xx:.1f}" y="{pb + 14}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="9.5">{lbl}</text>'
        )

    step = 15
    idxs = list(range(0, n_s, step))
    xs = [x_t(i) for i in idxs]
    lines.append(
        f'  <path d="{_polyline(xs, [y_p(float(power[i])) for i in idxs])}" fill="none" stroke="{ATP}" stroke-width="1.3" opacity="0.65" />'
    )
    lines.append(
        f'  <path d="{_polyline(xs, [y_p(float(cp_series[i])) for i in idxs])}" fill="none" stroke="{TEAL}" stroke-width="1.8" stroke-dasharray="5 3" />'
    )
    lines.append(
        f'  <path d="{_polyline(xs, [y_w(float(w_bal_j[i] / 1000.0)) for i in idxs])}" fill="none" stroke="{PLUM}" stroke-width="2.2" />'
    )

    lx, ly = rx + 16, ry + rh - 14
    for lbl, col, dash in [("Power (W)", ATP, ""), ("CP(E) drift", TEAL, "5 3"), ("W′ balance (kJ)", PLUM, "")]:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <line x1="{lx}" y1="{ly - 4}" x2="{lx + 16}" y2="{ly - 4}" stroke="{col}" stroke-width="2.2"{da} />')
        lines.append(f'  <text x="{lx + 20}" y="{ly}" fill="{INK}" font-family="{SANS}" font-size="10.5">{lbl}</text>')
        lx += 135

    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig04-durability-and-wprime.svg", lines)

    return {
        "durability": {
            "onset_kj_kg": round(dur.onset_kj_kg, 2),
            "cp_decay_per_kj_kg": round(dur.cp_decay_per_kj_kg, 5),
            "w_prime_decay_per_kj_kg": round(dur.w_prime_decay_per_kj_kg, 5),
            "cp_drop_15_pct": round(dur.cp_drop_15_kj_kg_pct, 1),
            "w_prime_drop_15_pct": round(dur.w_prime_drop_15_kj_kg_pct, 1),
            "p_5m_fresh": round(predict_capacity_power(profile, 300.0, 0.0), 1),
            "p_5m_15": round(predict_capacity_power(profile, 300.0, 15.0), 1),
            "p_5m_30": round(predict_capacity_power(profile, 300.0, 30.0), 1),
        },
        "race": {
            "cp_start_w": round(float(cp_series[0]), 1),
            "cp_end_w": round(float(cp_series[-1]), 1),
            "initial_w_prime_kj": round(profile.w_prime_kj.value, 1),
            "min_w_prime_kj": round(float(w_bal_j.min() / 1000.0), 2),
            "total_kj": round(dw.total_kj, 1),
            "moderate_kj": round(dw.moderate_kj, 1),
            "heavy_kj": round(dw.heavy_kj, 1),
            "severe_kj": round(dw.severe_kj, 1),
            "above_t1_kj": round(dw.above_t1_kj, 1),
        },
    }


def main() -> None:
    report = {
        "fig01_sensitivity": build_fig01_sensitivity(),
        "fig02_archetypes": build_fig02_archetypes(),
        "fig03_calibration": build_fig03_calibration(),
        "fig04_durability_race": build_fig04_durability_and_wprime(),
    }
    # Invariant self-checks for the 5 Model 1 test-integration upgrades
    arch = report["fig02_archetypes"]
    assert arch["Sprinter"]["tau_aero_s"] > arch["All-rounder"]["tau_aero_s"] > arch["Climber / Diesel"]["tau_aero_s"]
    cal = report["fig03_calibration"]
    assert cal["level3"]["cp"][1] < cal["level2"]["cp"][1] < cal["level1"]["cp"][1]
    assert cal["level3"]["w_prime_kj"][1] < cal["level2"]["w_prime_kj"][1] < cal["level1"]["w_prime_kj"][1]
    assert abs(cal["level3_cpet_only"]["lt1"][0] - cal["truth"]["lt1_w"]) < 1.0
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
