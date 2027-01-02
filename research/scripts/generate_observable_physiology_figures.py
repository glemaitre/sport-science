"""Generate reproducible simulation results and original SVG figures for
Research Note 02: Two-Compartment, Observable-Physiology Cycling Model.

Pure Python 3.12 standard library (no external numerical packages required):

    pixi run python research/scripts/generate_observable_physiology_figures.py
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

RESEARCH_DIR = Path(__file__).resolve().parent.parent
FIGURES_DIR = RESEARCH_DIR / "figures"

# Sport-science house palette (matches research/scripts/generate_unified_capacity_figures.py)
PAPER = "#f7f4ee"
CARD = "#fffdf8"
SAND = "#efe6d6"
BORDER = "#e4ddd0"
GRID = "#e8e2d6"
INK = "#1e2930"
MUTED = "#5c6b73"
TEAL = "#1f6f6a"
TEAL_LIGHT = "#e7f0ed"
ATP = "#c2410c"
ATP_LIGHT = "#f3e6d8"
AMBER = "#b45309"
PLUM = "#6d28d9"
PLUM_LIGHT = "#efe9f4"
CRIMSON = "#b91c1c"
CRIMSON_LIGHT = "#fce7ec"
SLATE = "#475569"

SERIF = "Palatino, Georgia, serif"
SANS = "ui-sans-serif, system-ui, -apple-system, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, monospace"


# ---------------------------------------------------------------------------
# 1. Two-Compartment W' Model vs. Skiba Single-Tank Model
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TwoCompartmentParams:
    cp_w: float
    w_fast_j: float
    w_slow_j: float
    weight_kg: float = 70.0
    kappa_split: float = 0.35
    alpha_rep: float = 0.15
    eps_floor: float = 0.08

    @property
    def cp_rel(self) -> float:
        return self.cp_w / self.weight_kg

    @property
    def w_total_j(self) -> float:
        return self.w_fast_j + self.w_slow_j

    @property
    def tau_fast_min_s(self) -> float:
        """Meyer (1988) RC-circuit fast PCr refill time constant at full headroom."""
        return 25.0 * ((4.2 / max(1.5, self.cp_rel)) ** 0.6)

    @property
    def tau_slow_min_s(self) -> float:
        """Slow metabolic reconstitution time constant, scaled by aerobic fitness."""
        return 260.0 * ((4.2 / max(1.5, self.cp_rel)) ** 0.8)


def simulate_two_compartment(
    power_1hz: list[float],
    params: TwoCompartmentParams,
    cp_series: list[float] | None = None,
    w_scale_series: list[float] | None = None,
) -> dict[str, list[float]]:
    """Simulate 1 Hz depletion and reconstitution of W'_fast (PCr) and W'_slow (metabolic)."""
    used_fast = 0.0
    used_slow = 0.0
    cum_supra_j = 0.0

    bal_fast: list[float] = []
    bal_slow: list[float] = []
    bal_total: list[float] = []

    tau_f0 = params.tau_fast_min_s
    tau_s0 = params.tau_slow_min_s
    eps = params.eps_floor

    for idx, p in enumerate(power_1hz):
        cp_eff = cp_series[idx] if cp_series is not None else params.cp_w
        w_scale = w_scale_series[idx] if w_scale_series is not None else 1.0
        cap_fast = max(1.0, params.w_fast_j * w_scale)
        cap_slow = max(1.0, params.w_slow_j * w_scale)

        used_fast = min(used_fast, cap_fast)
        used_slow = min(used_slow, cap_slow)

        if p > cp_eff:
            dp = p - cp_eff
            cum_supra_j += dp
            rem_fast = max(0.0, cap_fast - used_fast)
            rem_slow = max(0.0, cap_slow - used_slow)
            denom = rem_fast + params.kappa_split * rem_slow
            share_fast = (rem_fast / denom) if denom > 1e-9 else 0.0
            df = min(rem_fast, dp * share_fast)
            ds = min(rem_slow, dp - df)
            # Overflow remainder into whichever compartment still has headroom.
            leftover = dp - (df + ds)
            if leftover > 0.0:
                extra_f = min(max(0.0, rem_fast - df), leftover)
                df += extra_f
                leftover -= extra_f
                ds += min(max(0.0, rem_slow - ds), leftover)
            used_fast += df
            used_slow += ds
        else:
            headroom = max(0.0, min(1.0, (cp_eff - p) / max(1.0, cp_eff)))
            rate_factor = (headroom + eps) / (1.0 + eps)
            b_rep = cum_supra_j / max(1.0, params.w_total_j)
            tau_f = tau_f0 / rate_factor
            tau_s = (tau_s0 * (1.0 + params.alpha_rep * b_rep)) / rate_factor
            used_fast *= math.exp(-1.0 / tau_f)
            used_slow *= math.exp(-1.0 / tau_s)

        rf = max(0.0, cap_fast - used_fast)
        rs = max(0.0, cap_slow - used_slow)
        bal_fast.append(rf / 1000.0)
        bal_slow.append(rs / 1000.0)
        bal_total.append((rf + rs) / 1000.0)

    return {"fast_kj": bal_fast, "slow_kj": bal_slow, "total_kj": bal_total}


def simulate_skiba_single_tank(
    power_1hz: list[float],
    cp_w: float,
    w_total_j: float,
    cp_series: list[float] | None = None,
    w_scale_series: list[float] | None = None,
) -> list[float]:
    """Reference Skiba (2012) single-exponential W' balance (as in Research Note 01)."""
    used = 0.0
    out: list[float] = []
    for idx, p in enumerate(power_1hz):
        cp_eff = cp_series[idx] if cp_series is not None else cp_w
        cap = max(1.0, w_total_j * (w_scale_series[idx] if w_scale_series is not None else 1.0))
        used = min(used, cap)
        if p > cp_eff:
            used = min(cap, used + (p - cp_eff))
        else:
            d_cp = min(700.0, max(0.0, cp_eff - p))
            tau = 546.0 * math.exp(-0.01 * d_cp) + 316.0
            used *= math.exp(-1.0 / tau)
        out.append(max(0.0, cap - used) / 1000.0)
    return out


# ---------------------------------------------------------------------------
# 2. Dual-Mechanism Durability (Glycogen Balance + Neuromuscular Work)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DurabilityParams:
    cp0_w: float = 300.0
    lt1_0_w: float = 220.0
    lt2_0_w: float = 286.0
    w0_kj: float = 19.0
    weight_kg: float = 70.0
    ge: float = 0.22
    g0_g: float = 450.0
    g_crit_g: float = 180.0
    k_nm_cp: float = 0.0022  # per weighted kJ/kg
    k_nm_w: float = 0.0080
    d_gly_cp: float = 0.22
    d_gly_w: float = 0.48


def cho_oxidation_g_per_h(power_w: float, lt1_w: float, lt2_w: float, ge: float = 0.22) -> float:
    """Domain-structured carbohydrate oxidation rate (g/h) from mechanical power."""
    if power_w <= 1.0:
        return 8.0
    # Total metabolic energy rate in kJ/h (1 W = 3.6 kJ/h)
    met_kj_h = (power_w / max(0.15, ge)) * 3.6
    # Smooth carbohydrate fraction: ~0.25 at easy Z1 -> ~0.55 at LT1 -> ~0.95 at LT2 -> 1.0 above
    if power_w <= lt1_w:
        frac = 0.20 + 0.35 * (power_w / max(1.0, lt1_w)) ** 1.5
    elif power_w <= lt2_w:
        u = (power_w - lt1_w) / max(1.0, lt2_w - lt1_w)
        frac = 0.55 + 0.40 * u
    else:
        frac = min(1.0, 0.95 + 0.05 * min(1.0, (power_w - lt2_w) / 60.0))
    # CHO energy density ~17.0 kJ/g
    return (met_kj_h * frac) / 17.0


def simulate_dual_durability(
    power_1hz: list[float],
    exo_cho_g_per_h: float,
    params: DurabilityParams,
    heat_penalty: float = 0.0,
) -> dict[str, list[float]]:
    """Simulate glycogen balance G(s), high-intensity work E_hi(s), and dynamic CP(s), LT1(s), W'(s)."""
    g = params.g0_g
    e_hi_kj_kg = 0.0
    exo_capped = min(110.0, max(0.0, exo_cho_g_per_h))

    g_trace: list[float] = []
    ehi_trace: list[float] = []
    cp_trace: list[float] = []
    lt1_trace: list[float] = []
    w_scale_trace: list[float] = []
    cho_rate_trace: list[float] = []

    for s, p in enumerate(power_1hz):
        gly_def = max(0.0, (params.g_crit_g - g) / params.g_crit_g)
        gly_cp_mult = 1.0 - params.d_gly_cp * (gly_def**2)
        gly_w_mult = 1.0 - params.d_gly_w * (gly_def**2)
        nm_cp_mult = math.exp(-params.k_nm_cp * e_hi_kj_kg)
        nm_w_mult = math.exp(-params.k_nm_w * e_hi_kj_kg)

        # Optional gradual thermal drift over ride duration (for Study 4).
        thermal_mult = 1.0 - heat_penalty * min(1.0, s / 7200.0)

        cp_eff = params.cp0_w * nm_cp_mult * gly_cp_mult * thermal_mult
        lt1_eff = params.lt1_0_w * (nm_cp_mult**1.15) * gly_cp_mult * thermal_mult
        lt2_eff = cp_eff * (params.lt2_0_w / params.cp0_w)
        w_scale = nm_w_mult * gly_w_mult * (1.0 - 0.5 * heat_penalty * min(1.0, s / 7200.0))

        cho_ox = cho_oxidation_g_per_h(p, lt1_eff, lt2_eff, params.ge)
        # Exogenous intake spares endogenous glycogen (assumed ~85% oxidation efficiency).
        g = max(0.0, min(params.g0_g + 40.0, g + (0.85 * exo_capped - cho_ox) / 3600.0))

        # High-intensity neuromuscular work weighting (above LT1 & CP).
        if p > cp_eff:
            e_hi_kj_kg += (2.5 * p / 1000.0) / params.weight_kg
        elif p > lt1_eff:
            e_hi_kj_kg += (1.0 * p / 1000.0) / params.weight_kg

        g_trace.append(g)
        ehi_trace.append(e_hi_kj_kg)
        cp_trace.append(cp_eff)
        lt1_trace.append(lt1_eff)
        w_scale_trace.append(w_scale)
        cho_rate_trace.append(cho_ox)

    return {
        "glycogen_g": g_trace,
        "e_hi_kj_kg": ehi_trace,
        "cp_w": cp_trace,
        "lt1_w": lt1_trace,
        "w_scale": w_scale_trace,
        "cho_g_h": cho_rate_trace,
    }


# ---------------------------------------------------------------------------
# 3. Hierarchical Bayesian Observable-Anchor Calibration (4x4 Linear-Gaussian)
# ---------------------------------------------------------------------------


def _invert_matrix(mat: list[list[float]]) -> list[list[float]]:
    """Gauss-Jordan inversion for small SPD matrices."""
    n = len(mat)
    aug = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(mat)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        aug[col], aug[pivot] = aug[pivot], aug[col]
        div = aug[col][col]
        assert abs(div) > 1e-12, "Singular matrix in Bayesian update"
        aug[col] = [v / div for v in aug[col]]
        for r in range(n):
            if r != col:
                factor = aug[r][col]
                aug[r] = [aug[r][c] - factor * aug[col][c] for c in range(2 * n)]
    return [row[n:] for row in aug]


def _matvec(mat: list[list[float]], vec: list[float]) -> list[float]:
    return [sum(m * v for m, v in zip(row, vec)) for row in mat]


def bayesian_anchor_update(
    observations: list[tuple[list[float], float, float]],
) -> tuple[list[float], list[float]]:
    """Compute exact Gaussian posterior mean and 1-SD for psi = [LT1, LT2, CP, pVO2max].

    Starts from physiological structural ratio priors (expressed as linear Gaussian
    constraints in watts around a 300 W scale), then conditions on observed
    measurements (h_vec @ psi ~ N(y, sigma^2)).
    """
    # Weak global anchor so the 4x4 system is always strictly positive definite.
    # Latent state psi = [LT1, LT2, CP, pVO2max]
    constraints: list[tuple[list[float], float, float]] = [
        # Physiological ordering priors (population mean ratios & honest between-rider SD):
        # LT2 - 0.955 * CP = 0  (SD ~ 9 W; Micheli et al. 2025 CP-MLSS spread)
        ([0.0, 1.0, -0.955, 0.0], 0.0, 9.0),
        # LT1 - 0.76 * LT2 = 0  (SD ~ 18 W; wide VLamax spread)
        ([1.0, -0.76, 0.0, 0.0], 0.0, 18.0),
        # CP - 0.83 * pVO2max = 0  (SD ~ 16 W; fractional utilization spread)
        ([0.0, 0.0, 1.0, -0.83], 0.0, 16.0),
        # Very weak hyperprior on overall scale
        ([0.0, 0.0, 1.0, 0.0], 270.0, 120.0),
    ]
    constraints.extend(observations)

    precision = [[0.0] * 4 for _ in range(4)]
    rhs = [0.0] * 4
    for h, y, sigma in constraints:
        w = 1.0 / (sigma * sigma)
        for i in range(4):
            rhs[i] += w * h[i] * y
            for j in range(4):
                precision[i][j] += w * h[i] * h[j]

    cov = _invert_matrix(precision)
    mean = _matvec(cov, rhs)
    sds = [math.sqrt(max(0.0, cov[i][i])) for i in range(4)]
    return mean, sds


# ---------------------------------------------------------------------------
# 4. Continuous Ventilation (VE) Model & 3-Domain Load vs. Coggan TSS
# ---------------------------------------------------------------------------


def expected_ve_l_min(power_w: float, vt1_w: float, vt2_w: float) -> float:
    """Piecewise-hinged fresh steady-state minute ventilation curve VE_0(P)."""
    ve_rest = 14.0
    s1 = 0.23  # L/min per W in moderate domain (< VT1)
    s2 = 0.44  # steeper slope in heavy domain (VT1..VT2)
    s3 = 0.88  # steep hyperventilation above VT2
    if power_w <= vt1_w:
        return ve_rest + s1 * max(0.0, power_w)
    ve_vt1 = ve_rest + s1 * vt1_w
    if power_w <= vt2_w:
        return ve_vt1 + s2 * (power_w - vt1_w)
    ve_vt2 = ve_vt1 + s2 * (vt2_w - vt1_w)
    return ve_vt2 + s3 * (power_w - vt2_w)


def coggan_tss(power_1hz: list[float], ftp_w: float) -> float:
    """Standard Coggan Normalized Power (30 s rolling 4th power) and TSS."""
    n = len(power_1hz)
    if n == 0 or ftp_w <= 0:
        return 0.0
    win = 30
    running = 0.0
    sum_p4 = 0.0
    count = 0
    for i, p in enumerate(power_1hz):
        running += p
        if i >= win:
            running -= power_1hz[i - win]
        if i >= win - 1:
            avg30 = running / win
            sum_p4 += avg30**4
            count += 1
    np_w = (sum_p4 / max(1, count)) ** 0.25
    intensity_factor = np_w / ftp_w
    return (n * np_w * intensity_factor) / (ftp_w * 3600.0) * 100.0


def three_domain_load(
    power_1hz: list[float],
    lt1_series: list[float],
    lt2_series: list[float],
) -> dict[str, float]:
    """Compute minutes and physiological load units in Moderate / Heavy / Severe domains."""
    mins = {"mod": 0.0, "heavy": 0.0, "sev": 0.0}
    for p, t1, t2 in zip(power_1hz, lt1_series, lt2_series):
        if p <= t1:
            mins["mod"] += 1.0 / 60.0
        elif p <= t2:
            mins["heavy"] += 1.0 / 60.0
        else:
            mins["sev"] += 1.0 / 60.0
    # Seiler-inspired physiological strain weights (1x moderate, 2.5x heavy, 6x severe)
    return {
        "mod_min": mins["mod"],
        "heavy_min": mins["heavy"],
        "sev_min": mins["sev"],
        "mod_load": mins["mod"] * 1.0,
        "heavy_load": mins["heavy"] * 2.5,
        "sev_load": mins["sev"] * 6.0,
    }


# ---------------------------------------------------------------------------
# SVG Helpers (matching Research Note 01 house style)
# ---------------------------------------------------------------------------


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
        f'  <title id="title">{_esc(title)}</title>',
        f'  <desc id="desc">{_esc(desc)}</desc>',
        f'  <rect width="{width}" height="{height}" rx="18" fill="{PAPER}" />',
        f'  <text x="36" y="42" fill="{INK}" font-family="{SERIF}" font-size="24">{_esc(title)}</text>',
        f'  <text x="36" y="66" fill="{MUTED}" font-family="{SANS}" font-size="13.5">{_esc(subtitle)}</text>',
    ]


def _polyline(xs: list[float], ys: list[float]) -> str:
    return " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(zip(xs, ys)))


def _write_svg(path: Path, lines: list[str]) -> None:
    content = "\n".join(lines) + "\n"
    ET.fromstring(content.encode("utf-8"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Study 1 & Figure 5: Two-Compartment W' vs. Skiba Single Tank
# ---------------------------------------------------------------------------


def run_study_1() -> dict[str, object]:
    p_all = TwoCompartmentParams(cp_w=295.0, w_fast_j=4500.0, w_slow_j=14500.0, weight_kg=70.0)
    # 1a: Repeated 10 s sprints (800 W) separated by 60 s easy spin (150 W)
    sprint_block = [800.0] * 10 + [150.0] * 60
    trace_sprints = sprint_block * 4 + [800.0] * 10 + [150.0] * 30
    res_sprint_2c = simulate_two_compartment(trace_sprints, p_all)
    res_sprint_sk = simulate_skiba_single_tank(trace_sprints, p_all.cp_w, p_all.w_total_j)

    # 1b: 25% vs 75% W' depletion followed by 10 min recovery at 150 W (Lievens et al. 2024 test)
    # Target depletion at 445 W (dp = 150 W): 25% of 19 kJ = 4.75 kJ (~32 s), 75% = 14.25 kJ (~95 s)
    trace_25 = [445.0] * 32 + [150.0] * 600
    trace_75 = [445.0] * 95 + [150.0] * 600
    r25_2c = simulate_two_compartment(trace_25, p_all)
    r75_2c = simulate_two_compartment(trace_75, p_all)
    r25_sk = simulate_skiba_single_tank(trace_25, p_all.cp_w, p_all.w_total_j)
    r75_sk = simulate_skiba_single_tank(trace_75, p_all.cp_w, p_all.w_total_j)

    def pct_reconstituted(bal: list[float], dep_end: int, rec_s: int) -> float:
        dep = 19.0 - bal[dep_end]
        rec = bal[dep_end + rec_s] - bal[dep_end]
        return 100.0 * rec / max(1e-6, dep)

    # 1c: Repeated exhaustive bouts (+95 W above CP, 200 s = 19 kJ) with 4-min recovery (50% CP):
    # high vs low aerobic fitness (reproducing Bourgois et al. 2023 repeated-bout slowing)
    p_hi_fit = TwoCompartmentParams(cp_w=340.0, w_fast_j=4500.0, w_slow_j=14500.0, weight_kg=70.0)
    p_lo_fit = TwoCompartmentParams(cp_w=240.0, w_fast_j=4500.0, w_slow_j=14500.0, weight_kg=70.0)
    tr_hi = ([435.0] * 200 + [170.0] * 240) * 3
    tr_lo = ([335.0] * 200 + [120.0] * 240) * 3
    r_hi = simulate_two_compartment(tr_hi, p_hi_fit)
    r_lo = simulate_two_compartment(tr_lo, p_lo_fit)

    # Build Figure 5 (980 x 620, 3 panels)
    lines = _svg_header(
        980,
        620,
        "Figure 1 · Two-Compartment W′ Dynamics vs. Single-Tank Skiba",
        "Fast phosphagen (W′_fast, τ_fast ≈ 25 s) + slow metabolic (W′_slow, τ_slow scaled by CP/kg) · 70 kg reference rider",
        "Three-panel comparison of two-compartment W' balance against single-tank Skiba recovery across repeated sprints, partial 25% vs 75% depletion, and repeated 3-minute severe bouts.",
    )

    # Panel A (top-left: x=28..478, y=88..340): Repeated 10 s sprints
    lines.append(f'  <rect x="28" y="88" width="450" height="252" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="112" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(a) 5 × 10 s sprints (800 W) · 60 s recovery</text>')
    ax, ay, aw, ah = 76, 134, 384, 154
    for yv in (0, 5, 10, 15, 19):
        yy = ay + ah - (yv / 20.0) * ah
        lines.append(f'  <line x1="{ax}" y1="{yy:.1f}" x2="{ax+aw}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{ax-8}" y="{yy+4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="10">{yv}</text>')
    n_s = len(trace_sprints)
    xs_a = [ax + (i / (n_s - 1)) * aw for i in range(0, n_s, 2)]
    ys_a_2c = [ay + ah - (res_sprint_2c["total_kj"][i] / 20.0) * ah for i in range(0, n_s, 2)]
    ys_a_fast = [ay + ah - (res_sprint_2c["fast_kj"][i] / 20.0) * ah for i in range(0, n_s, 2)]
    ys_a_sk = [ay + ah - (res_sprint_sk[i] / 20.0) * ah for i in range(0, n_s, 2)]
    lines.append(f'  <path d="{_polyline(xs_a, ys_a_sk)}" fill="none" stroke="{SLATE}" stroke-width="2" stroke-dasharray="6 4"/>')
    lines.append(f'  <path d="{_polyline(xs_a, ys_a_2c)}" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
    lines.append(f'  <path d="{_polyline(xs_a, ys_a_fast)}" fill="none" stroke="{ATP}" stroke-width="1.8"/>')
    lines.append(f'  <line x1="{ax}" y1="{ay+ah}" x2="{ax+aw}" y2="{ay+ah}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <line x1="{ax}" y1="{ay}" x2="{ax}" y2="{ay+ah}" stroke="{INK}" stroke-width="1.1"/>')
    for sec in (0, 60, 120, 180, 240, 300):
        xx = ax + (sec / (n_s - 1)) * aw
        lines.append(f'  <text x="{xx:.1f}" y="{ay+ah+15}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">{sec}s</text>')
    lines.append(f'  <text x="{ax-36}" y="{ay+ah/2:.1f}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="10.5" transform="rotate(-90 {ax-36} {ay+ah/2:.1f})">Balance (kJ)</text>')
    # Legend inside panel A
    lines.append(f'  <g font-family="{SANS}" font-size="10.5">')
    lines.append(f'    <line x1="84" y1="324" x2="104" y2="324" stroke="{TEAL}" stroke-width="2.5"/><text x="110" y="328" fill="{INK}">2-comp total</text>')
    lines.append(f'    <line x1="196" y1="324" x2="216" y2="324" stroke="{ATP}" stroke-width="2"/><text x="222" y="328" fill="{INK}">W′_fast (PCr)</text>')
    lines.append(f'    <line x1="316" y1="324" x2="336" y2="324" stroke="{SLATE}" stroke-width="2" stroke-dasharray="5 3"/><text x="342" y="328" fill="{MUTED}">Skiba single</text>')
    lines.append("  </g>")

    # Panel B (top-right: x=494..952, y=88..340): 25% vs 75% depletion reconstitution curve (% recovered)
    lines.append(f'  <rect x="494" y="88" width="458" height="252" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="510" y="112" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(b) Recovery profile after 25% vs. 75% W′ depletion</text>')
    bx, by, bw, bh = 544, 134, 388, 154
    for yv in (0, 25, 50, 75, 100):
        yy = by + bh - (yv / 100.0) * bh
        lines.append(f'  <line x1="{bx}" y1="{yy:.1f}" x2="{bx+bw}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{bx-8}" y="{yy+4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="10">{yv}%</text>')
    rec_ts = list(range(0, 601, 5))
    xs_b = [bx + (t / 600.0) * bw for t in rec_ts]
    y25_2c = [by + bh - (pct_reconstituted(r25_2c["total_kj"], 31, t) / 100.0) * bh for t in rec_ts]
    y75_2c = [by + bh - (pct_reconstituted(r75_2c["total_kj"], 94, t) / 100.0) * bh for t in rec_ts]
    y75_sk = [by + bh - (pct_reconstituted(r75_sk, 94, t) / 100.0) * bh for t in rec_ts]
    lines.append(f'  <path d="{_polyline(xs_b, y75_sk)}" fill="none" stroke="{SLATE}" stroke-width="2" stroke-dasharray="6 4"/>')
    lines.append(f'  <path d="{_polyline(xs_b, y25_2c)}" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
    lines.append(f'  <path d="{_polyline(xs_b, y75_2c)}" fill="none" stroke="{CRIMSON}" stroke-width="2.5"/>')
    lines.append(f'  <line x1="{bx}" y1="{by+bh}" x2="{bx+bw}" y2="{by+bh}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <line x1="{bx}" y1="{by}" x2="{bx}" y2="{by+bh}" stroke="{INK}" stroke-width="1.1"/>')
    for sec in (0, 60, 120, 300, 600):
        xx = bx + (sec / 600.0) * bw
        lines.append(f'  <text x="{xx:.1f}" y="{by+bh+15}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">{sec}s</text>')
    lines.append(f'  <g font-family="{SANS}" font-size="10.5">')
    lines.append(f'    <line x1="544" y1="324" x2="564" y2="324" stroke="{TEAL}" stroke-width="2.5"/><text x="570" y="328" fill="{INK}">25% dep (PCr-led)</text>')
    lines.append(f'    <line x1="690" y1="324" x2="710" y2="324" stroke="{CRIMSON}" stroke-width="2.5"/><text x="716" y="328" fill="{INK}">75% dep (2-phase)</text>')
    lines.append(f'    <line x1="836" y1="324" x2="856" y2="324" stroke="{SLATE}" stroke-width="2" stroke-dasharray="5 3"/><text x="862" y="328" fill="{MUTED}">Skiba</text>')
    lines.append("  </g>")

    # Panel C (bottom full width: x=28..952, y=356..568): Aerobic fitness & repeated-bout slowing
    lines.append(f'  <rect x="28" y="356" width="924" height="212" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="380" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(c) Repeated 3-min severe bouts (+95 W above CP) · aerobic fitness &amp; repeated-bout slowing</text>')
    cx, cy, cw, ch = 76, 398, 856, 122
    for yv in (0, 5, 10, 15, 19):
        yy = cy + ch - (yv / 20.0) * ch
        lines.append(f'  <line x1="{cx}" y1="{yy:.1f}" x2="{cx+cw}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{cx-8}" y="{yy+4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="10">{yv}</text>')
    n_c = len(tr_hi)
    xs_c = [cx + (i / (n_c - 1)) * cw for i in range(0, n_c, 4)]
    ys_hi = [cy + ch - (r_hi["total_kj"][i] / 20.0) * ch for i in range(0, n_c, 4)]
    ys_lo = [cy + ch - (r_lo["total_kj"][i] / 20.0) * ch for i in range(0, n_c, 4)]
    lines.append(f'  <path d="{_polyline(xs_c, ys_hi)}" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
    lines.append(f'  <path d="{_polyline(xs_c, ys_lo)}" fill="none" stroke="{PLUM}" stroke-width="2.5"/>')
    lines.append(f'  <line x1="{cx}" y1="{cy+ch}" x2="{cx+cw}" y2="{cy+ch}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy+ch}" stroke="{INK}" stroke-width="1.1"/>')
    for m in (0, 5, 10, 15, 20):
        xx = cx + ((m * 60) / (n_c - 1)) * cw
        lines.append(f'  <text x="{xx:.1f}" y="{cy+ch+15}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">{m} min</text>')
    lines.append(f'  <text x="{cx-36}" y="{cy+ch/2:.1f}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="10.5" transform="rotate(-90 {cx-36} {cy+ch/2:.1f})">W′ bal (kJ)</text>')
    lines.append(f'  <g font-family="{SANS}" font-size="10.5">')
    lines.append(f'    <line x1="84" y1="552" x2="108" y2="552" stroke="{TEAL}" stroke-width="2.5"/><text x="114" y="556" fill="{INK}">High aerobic fitness (CP = 4.86 W/kg · τ_fast = {p_hi_fit.tau_fast_min_s:.1f}s, τ_slow = {p_hi_fit.tau_slow_min_s:.0f}s)</text>')
    lines.append(f'    <line x1="510" y1="552" x2="534" y2="552" stroke="{PLUM}" stroke-width="2.5"/><text x="540" y="556" fill="{INK}">Lower aerobic fitness (CP = 3.43 W/kg · τ_fast = {p_lo_fit.tau_fast_min_s:.1f}s, τ_slow = {p_lo_fit.tau_slow_min_s:.0f}s)</text>')
    lines.append("  </g>")

    lines.append(f'  <rect x="28" y="578" width="924" height="30" rx="8" fill="{TEAL_LIGHT}" />')
    lines.append(f'  <text x="490" y="597" text-anchor="middle" fill="{TEAL}" font-family="{SANS}" font-size="11.5" font-weight="700">Reconciles fast sprint bounce-back, depletion-depth shape (Lievens 2024), fitness scaling, and repeated-bout slowing in one model.</text>')
    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig05-two-compartment-wprime.svg", lines)

    return {
        "tau_fast_ref_s": round(p_all.tau_fast_min_s, 1),
        "tau_slow_ref_s": round(p_all.tau_slow_min_s, 1),
        "sprint5_end_2c_kj": round(res_sprint_2c["total_kj"][4 * 70 + 9], 2),
        "sprint5_end_skiba_kj": round(res_sprint_sk[4 * 70 + 9], 2),
        "rec_60s_dep25_2c_pct": round(pct_reconstituted(r25_2c["total_kj"], 31, 60), 1),
        "rec_60s_dep75_2c_pct": round(pct_reconstituted(r75_2c["total_kj"], 94, 60), 1),
        "rec_60s_dep75_skiba_pct": round(pct_reconstituted(r75_sk, 94, 60), 1),
        "rec_300s_dep75_2c_pct": round(pct_reconstituted(r75_2c["total_kj"], 94, 300), 1),
        "bout1_rec_hi_kj": round(r_hi["total_kj"][200 + 239] - r_hi["total_kj"][199], 2),
        "bout2_rec_hi_kj": round(r_hi["total_kj"][440 + 200 + 239] - r_hi["total_kj"][440 + 199], 2),
        "bout3_rec_hi_kj": round(r_hi["total_kj"][880 + 200 + 239] - r_hi["total_kj"][880 + 199], 2),
        "bout1_rec_lo_kj": round(r_lo["total_kj"][200 + 239] - r_lo["total_kj"][199], 2),
        "bout2_rec_lo_kj": round(r_lo["total_kj"][440 + 200 + 239] - r_lo["total_kj"][440 + 199], 2),
        "bout3_rec_lo_kj": round(r_lo["total_kj"][880 + 200 + 239] - r_lo["total_kj"][880 + 199], 2),
    }


# ---------------------------------------------------------------------------
# Study 2 & Figure 6: Dual-Mechanism Durability (Fueling vs. Neuromuscular)
# ---------------------------------------------------------------------------


def run_study_2() -> dict[str, object]:
    params = DurabilityParams()
    # 3.5-hour (12,600 s) stage:
    # Steady moderate/heavy ride (202 W baseline < LT1 + 3x10 min climbs at 255 W)
    p_steady = [202.0] * 12600
    for start in (2400, 6000, 9600):
        for s in range(start, start + 600):
            p_steady[s] = 255.0

    # Attack-heavy race: same total kJ, but with 12 x 2 min severe attacks at 390 W + easy recovery (162 W)
    p_attacks = [162.0] * 12600
    for idx in range(12):
        start = 600 + idx * 960
        for s in range(start, start + 120):
            p_attacks[s] = 390.0
    # Match exact total work so the comparison isolates work distribution vs fueling!
    scale_match = sum(p_steady) / sum(p_attacks)
    p_attacks = [p * scale_match for p in p_attacks]

    sim_fasted = simulate_dual_durability(p_steady, exo_cho_g_per_h=0.0, params=params)
    sim_fueled = simulate_dual_durability(p_steady, exo_cho_g_per_h=90.0, params=params)
    sim_attack = simulate_dual_durability(p_attacks, exo_cho_g_per_h=90.0, params=params)

    def mmp_5min(cp_w: float, w_scale: float) -> float:
        return cp_w + (params.w0_kj * 1000.0 * w_scale) / 300.0

    lines = _svg_header(
        980,
        590,
        "Figure 2 · Dual-Mechanism Durability: Fueling vs. High-Intensity Work",
        "3.5 h iso-work rides (~2,640 kJ, 37.7 kJ/kg) · separates muscle glycogen depletion from heavy/severe neuromuscular decay",
        "Three-panel simulation showing muscle glycogen trajectories, dynamic critical power decay, and end-of-ride 5-minute maximal power across under-fueled, well-fueled steady, and well-fueled attack-heavy scenarios.",
    )

    n = len(p_steady)
    step = 60  # 1 point/min

    # Panel A (left: x=28..478, y=88..340): Muscle glycogen G(s)
    lines.append(f'  <rect x="28" y="88" width="450" height="252" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="112" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(a) Active muscle glycogen store G(t)</text>')
    ax, ay, aw, ah = 76, 134, 384, 158
    for yv in (0, 100, 180, 300, 450):
        yy = ay + ah - (yv / 480.0) * ah
        dash = "6 3" if yv == 180 else "3 4"
        col = CRIMSON if yv == 180 else GRID
        lines.append(f'  <line x1="{ax}" y1="{yy:.1f}" x2="{ax+aw}" y2="{yy:.1f}" stroke="{col}" stroke-dasharray="{dash}"/>')
        lines.append(f'  <text x="{ax-8}" y="{yy+4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="10">{yv}</text>')
    lines.append(f'  <text x="{ax+aw-4}" y="{ay + ah - (180/480.0)*ah - 5:.1f}" text-anchor="end" fill="{CRIMSON}" font-family="{SANS}" font-size="9.5" font-weight="700">G_crit = 180 g</text>')
    xs = [ax + (i / (n - 1)) * aw for i in range(0, n, step)]
    for key, sim, col in (
        ("fasted", sim_fasted, CRIMSON),
        ("fueled", sim_fueled, TEAL),
        ("attack", sim_attack, PLUM),
    ):
        ys = [ay + ah - (sim["glycogen_g"][i] / 480.0) * ah for i in range(0, n, step)]
        lines.append(f'  <path d="{_polyline(xs, ys)}" fill="none" stroke="{col}" stroke-width="2.5"/>')
    lines.append(f'  <line x1="{ax}" y1="{ay+ah}" x2="{ax+aw}" y2="{ay+ah}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <line x1="{ax}" y1="{ay}" x2="{ax}" y2="{ay+ah}" stroke="{INK}" stroke-width="1.1"/>')
    for hr in (0, 1, 2, 3, 3.5):
        xx = ax + ((hr * 3600) / (n - 1)) * aw
        lines.append(f'  <text x="{xx:.1f}" y="{ay+ah+15}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">{hr:g}h</text>')
    lines.append(f'  <text x="{ax-36}" y="{ay+ah/2:.1f}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="10.5" transform="rotate(-90 {ax-36} {ay+ah/2:.1f})">Glycogen (g)</text>')

    # Panel B (right: x=494..952, y=88..340): Dynamic CP(t)
    lines.append(f'  <rect x="494" y="88" width="458" height="252" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="510" y="112" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(b) Dynamic Critical Power CP(t) across 3.5 h</text>')
    bx, by, bw, bh = 544, 134, 388, 158
    for yv in (220, 240, 260, 280, 300):
        yy = by + bh - ((yv - 210.0) / 100.0) * bh
        lines.append(f'  <line x1="{bx}" y1="{yy:.1f}" x2="{bx+bw}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{bx-8}" y="{yy+4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="10">{yv}</text>')
    xs_b = [bx + (i / (n - 1)) * bw for i in range(0, n, step)]
    for sim, col in ((sim_fasted, CRIMSON), (sim_fueled, TEAL), (sim_attack, PLUM)):
        ys = [by + bh - ((sim["cp_w"][i] - 210.0) / 100.0) * bh for i in range(0, n, step)]
        lines.append(f'  <path d="{_polyline(xs_b, ys)}" fill="none" stroke="{col}" stroke-width="2.5"/>')
    lines.append(f'  <line x1="{bx}" y1="{by+bh}" x2="{bx+bw}" y2="{by+bh}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <line x1="{bx}" y1="{by}" x2="{bx}" y2="{by+bh}" stroke="{INK}" stroke-width="1.1"/>')
    for hr in (0, 1, 2, 3, 3.5):
        xx = bx + ((hr * 3600) / (n - 1)) * bw
        lines.append(f'  <text x="{xx:.1f}" y="{by+bh+15}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">{hr:g}h</text>')
    lines.append(f'  <text x="{bx-36}" y="{by+bh/2:.1f}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="10.5" transform="rotate(-90 {bx-36} {by+bh/2:.1f})">CP (W)</text>')

    # Shared legend strip across panels A & B
    lines.append(f'  <g font-family="{SANS}" font-size="11">')
    lines.append(f'    <line x1="76" y1="325" x2="100" y2="325" stroke="{TEAL}" stroke-width="2.8"/><text x="106" y="329" fill="{INK}">Steady · 90 g/h carbs (high fuel, low E_hi)</text>')
    lines.append(f'    <line x1="390" y1="325" x2="414" y2="325" stroke="{PLUM}" stroke-width="2.8"/><text x="420" y="329" fill="{INK}">Attacks · 90 g/h (same kJ, high E_hi)</text>')
    lines.append(f'    <line x1="686" y1="325" x2="710" y2="325" stroke="{CRIMSON}" stroke-width="2.8"/><text x="716" y="329" fill="{INK}">Steady · fasted (0 g/h)</text>')
    lines.append("  </g>")

    # Panel C (bottom summary bar chart: x=28..952, y=356..536): End-of-ride 5-min power & cause breakdown
    lines.append(f'  <rect x="28" y="356" width="924" height="180" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="380" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(c) End-of-ride 5-min maximal power (fresh = {mmp_5min(300.0, 1.0):.1f} W) &amp; mechanistic diagnosis</text>')
    rows = [
        ("Steady · 90 g/h", sim_fueled, TEAL, "Fuel preserved · minimal neuromuscular drop"),
        ("Attacks · 90 g/h", sim_attack, PLUM, "Fuel preserved · neuromuscular decay from >CP work"),
        ("Steady · fasted", sim_fasted, CRIMSON, "Glycogen < G_crit · sharp late-race collapse"),
    ]
    for r_i, (lbl, sim, col, diag) in enumerate(rows):
        ry = 402 + r_i * 42
        p5 = mmp_5min(sim["cp_w"][-1], sim["w_scale"][-1])
        fresh5 = mmp_5min(300.0, 1.0)
        drop_pct = 100.0 * (p5 - fresh5) / fresh5
        bar_w = ((p5 - 200.0) / 180.0) * 380.0
        lines.append(f'  <text x="164" y="{ry+18}" text-anchor="end" fill="{INK}" font-family="{SANS}" font-size="11.5" font-weight="700">{_esc(lbl)}</text>')
        lines.append(f'  <rect x="176" y="{ry+2}" width="380" height="24" rx="5" fill="{PAPER}" stroke="{BORDER}"/>')
        lines.append(f'  <rect x="176" y="{ry+2}" width="{max(10.0, bar_w):.1f}" height="24" rx="5" fill="{col}" fill-opacity="0.30" stroke="{col}" stroke-width="1.3"/>')
        lines.append(f'  <text x="{176 + max(10.0, bar_w) + 8:.1f}" y="{ry+18}" fill="{INK}" font-family="{MONO}" font-size="11" font-weight="700">{p5:.0f} W ({drop_pct:+.1f}%)</text>')
        lines.append(f'  <text x="695" y="{ry+18}" fill="{MUTED}" font-family="{SANS}" font-size="10.5">{_esc(diag)}</text>')

    lines.append(f'  <rect x="28" y="548" width="924" height="30" rx="8" fill="{ATP_LIGHT}" />')
    lines.append(f'  <text x="490" y="567" text-anchor="middle" fill="{ATP}" font-family="{SANS}" font-size="11.5" font-weight="700">Same total work (~37.7 kJ/kg), three distinct durability curves — turning late-race fade into an actionable fueling vs. training diagnosis.</text>')
    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig06-dual-durability-fueling.svg", lines)

    return {
        "total_work_kj": round(sum(p_steady) / 1000.0, 1),
        "total_work_kj_kg": round((sum(p_steady) / 1000.0) / params.weight_kg, 1),
        "fresh_5min_w": round(mmp_5min(300.0, 1.0), 1),
        "fueled_steady": {
            "end_glycogen_g": round(sim_fueled["glycogen_g"][-1], 1),
            "end_ehi_kj_kg": round(sim_fueled["e_hi_kj_kg"][-1], 1),
            "end_cp_w": round(sim_fueled["cp_w"][-1], 1),
            "end_5min_w": round(mmp_5min(sim_fueled["cp_w"][-1], sim_fueled["w_scale"][-1]), 1),
        },
        "fueled_attacks": {
            "end_glycogen_g": round(sim_attack["glycogen_g"][-1], 1),
            "end_ehi_kj_kg": round(sim_attack["e_hi_kj_kg"][-1], 1),
            "end_cp_w": round(sim_attack["cp_w"][-1], 1),
            "end_5min_w": round(mmp_5min(sim_attack["cp_w"][-1], sim_attack["w_scale"][-1]), 1),
        },
        "fasted_steady": {
            "end_glycogen_g": round(sim_fasted["glycogen_g"][-1], 1),
            "end_ehi_kj_kg": round(sim_fasted["e_hi_kj_kg"][-1], 1),
            "end_cp_w": round(sim_fasted["cp_w"][-1], 1),
            "end_5min_w": round(mmp_5min(sim_fasted["cp_w"][-1], sim_fasted["w_scale"][-1]), 1),
        },
    }


# ---------------------------------------------------------------------------
# Study 3 & Figure 7: Hierarchical Bayesian Calibration & Ramp-Slope Bias
# ---------------------------------------------------------------------------


def run_study_3() -> dict[str, object]:
    # Ground-truth rider (diesel-leaning: LT1 higher than population mean, CP = 268 W, LT2 = 256 W, pVO2max = 315 W)
    truth = [200.0, 256.0, 268.0, 315.0]
    names = ["LT1", "LT2 / MLSS", "CP", "pVO2max"]

    # Tier 1: Power-only CP estimate (266 ± 8 W)
    m_t1, s_t1 = bayesian_anchor_update([([0, 0, 1, 0], 266.0, 8.0)])

    # Naive ramp-only mistake: 45 W/min ramp PPO = 352 W (+11.7% overshoot, per Azevedo et al. 2023)
    # treated naively as unbiased pVO2max (±6 W) with no CP or threshold measurements!
    m_ramp_bad, s_ramp_bad = bayesian_anchor_update([([0, 0, 0, 1], 352.0, 6.0)])

    # Tier 2: Power CP + Wearable Tymewear VT1 (196 ± 7 W) & VT2 (249 ± 9 W, wider SD reflecting Gouw 2022 bias)
    m_t2, s_t2 = bayesian_anchor_update(
        [
            ([0, 0, 1, 0], 266.0, 8.0),
            ([1, 0, 0, 0], 196.0, 7.0),
            ([0, 1, 0, 0], 249.0, 9.0),
        ]
    )

    # Tier 3: Power CP + Lab lactate step (LT1=201±4, LT2=255±4) + Protocol-corrected CPET pVO2max (316±5)
    m_t3, s_t3 = bayesian_anchor_update(
        [
            ([0, 0, 1, 0], 266.0, 8.0),
            ([1, 0, 0, 0], 201.0, 4.0),
            ([0, 1, 0, 0], 255.0, 4.0),
            ([0, 0, 0, 1], 316.0, 5.0),
        ]
    )

    tiers = [
        ("Naive 45 W/min ramp", m_ramp_bad, s_ramp_bad, CRIMSON),
        ("Tier 1 · Power-only", m_t1, s_t1, SLATE),
        ("Tier 2 · + Wearable VE", m_t2, s_t2, ATP),
        ("Tier 3 · + Lab Lactate/CPET", m_t3, s_t3, TEAL),
    ]

    lines = _svg_header(
        980,
        540,
        "Figure 3 · Hierarchical Observable-Anchor Calibration & Ramp-Slope Bias",
        "Posterior mean ± 1 SD for [LT1, LT2, CP, pVO2max] without unvalidated Mader cellular constants · dashed lines = ground truth",
        "Four-column forest plot showing posterior estimates and 1-SD error bars for LT1, LT2, CP, and pVO2max across naive steep ramp, power-only, wearable ventilation, and lab calibration tiers.",
    )

    # 4 vertical subplots (one per marker)
    col_w = 216
    gap = 18
    x0 = 32
    y_top, y_bot = 112, 466

    # Per-panel x-ranges (watts)
    ranges = [(150.0, 260.0), (210.0, 310.0), (220.0, 325.0), (270.0, 375.0)]
    for j in range(4):
        px0 = x0 + j * (col_w + gap)
        lo, hi = ranges[j]
        lines.append(f'  <rect x="{px0}" y="88" width="{col_w}" height="394" rx="12" fill="{CARD}" stroke="{BORDER}" />')
        lines.append(f'  <text x="{px0 + col_w/2:.1f}" y="114" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">{_esc(names[j])}</text>')
        lines.append(f'  <text x="{px0 + col_w/2:.1f}" y="131" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10.5">Truth = {truth[j]:.0f} W</text>')

        ix0, ixw = px0 + 18, col_w - 36
        def map_x(w: float) -> float:
            return ix0 + ((w - lo) / (hi - lo)) * ixw

        # Vertical grid + truth line
        for tick in range(int(lo), int(hi) + 1, 25):
            tx = map_x(float(tick))
            lines.append(f'  <line x1="{tx:.1f}" y1="144" x2="{tx:.1f}" y2="444" stroke="{GRID}" stroke-dasharray="3 4"/>')
            lines.append(f'  <text x="{tx:.1f}" y="462" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="9.5">{tick}</text>')
        tx_true = map_x(truth[j])
        lines.append(f'  <line x1="{tx_true:.1f}" y1="142" x2="{tx_true:.1f}" y2="446" stroke="{INK}" stroke-width="1.7" stroke-dasharray="5 3"/>')

        for t_idx, (t_lbl, mean, sds, col) in enumerate(tiers):
            ry = 186 + t_idx * 70
            mu, sd = mean[j], sds[j]
            x_mu = map_x(mu)
            x_l = map_x(max(lo, mu - sd))
            x_r = map_x(min(hi, mu + sd))
            lines.append(f'  <text x="{ix0}" y="{ry-12}" fill="{MUTED}" font-family="{SANS}" font-size="10" font-weight="600">{_esc(t_lbl)}</text>')
            lines.append(f'  <line x1="{x_l:.1f}" y1="{ry}" x2="{x_r:.1f}" y2="{ry}" stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>')
            lines.append(f'  <circle cx="{x_mu:.1f}" cy="{ry}" r="5" fill="{CARD}" stroke="{col}" stroke-width="2.4"/>')
            lines.append(f'  <text x="{ix0 + ixw}" y="{ry+16}" text-anchor="end" fill="{INK}" font-family="{MONO}" font-size="9.8">{mu:.1f} ± {sd:.1f} W</text>')

    lines.append(f'  <rect x="32" y="496" width="916" height="30" rx="8" fill="{TEAL_LIGHT}" />')
    lines.append(f'  <text x="490" y="515" text-anchor="middle" fill="{TEAL}" font-family="{SANS}" font-size="11.5" font-weight="700">Naive steep-ramp scaling shifts every zone high by ~25–35 W; progressive observable priors tighten honestly without black-box constants.</text>')
    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig07-bayesian-observable-calibration.svg", lines)

    def pack(mean: list[float], sds: list[float]) -> dict[str, str]:
        return {names[i]: f"{mean[i]:.1f} ± {sds[i]:.1f}" for i in range(4)}

    return {
        "truth": {names[i]: truth[i] for i in range(4)},
        "naive_steep_ramp": pack(m_ramp_bad, s_ramp_bad),
        "tier1_power_only": pack(m_t1, s_t1),
        "tier2_wearable_ve": pack(m_t2, s_t2),
        "tier3_lab": pack(m_t3, s_t3),
    }


# ---------------------------------------------------------------------------
# Study 4 & Figure 8: Dynamic VE Domains & 3-Domain Load vs. Coggan TSS
# ---------------------------------------------------------------------------


def run_study_4() -> dict[str, object]:
    params = DurabilityParams(cp0_w=300.0, lt1_0_w=220.0, lt2_0_w=286.0, w0_kj=19.0)
    # 3.5 h "Zone 2 power" ride held steady at 210 W (95.5% of fresh LT1 = 220 W) in warm conditions
    # (6.5% thermal drift, matching Bourgois et al., 2023) with light 20 g/h fueling
    p_z2 = [210.0] * 12600
    sim_z2 = simulate_dual_durability(p_z2, exo_cho_g_per_h=20.0, params=params, heat_penalty=0.065)

    ve_vt1 = expected_ve_l_min(params.lt1_0_w, params.lt1_0_w, params.lt2_0_w)
    ve_vt2 = expected_ve_l_min(params.lt2_0_w, params.lt1_0_w, params.lt2_0_w)

    # Live VE responds to effective relative intensity (power / dynamic LT1 & LT2)
    ve_live: list[float] = []
    static_heavy_min = 0.0
    dynamic_heavy_min = 0.0
    cross_min: float | None = None
    for s, p in enumerate(p_z2):
        lt1_eff = sim_z2["lt1_w"][s]
        lt2_eff = sim_z2["cp_w"][s] * (params.lt2_0_w / params.cp0_w)
        # Map live effective intensity back onto the fresh VE reference curve
        if p <= lt1_eff:
            p_equiv = params.lt1_0_w * (p / max(1.0, lt1_eff))
        elif p <= lt2_eff:
            u = (p - lt1_eff) / max(1.0, lt2_eff - lt1_eff)
            p_equiv = params.lt1_0_w + u * (params.lt2_0_w - params.lt1_0_w)
        else:
            p_equiv = params.lt2_0_w + (p - lt2_eff)
        ve = expected_ve_l_min(p_equiv, params.lt1_0_w, params.lt2_0_w)
        ve_live.append(ve)
        if p > params.lt1_0_w:
            static_heavy_min += 1.0 / 60.0
        if ve > ve_vt1:
            dynamic_heavy_min += 1.0 / 60.0
            if cross_min is None:
                cross_min = s / 60.0

    # Iso-TSS comparison (~115 TSS each at FTP = 286 W)
    ftp = params.lt2_0_w
    # 1) Long Moderate Base: 138 min @ 202 W (< LT1)
    w_base = [202.0] * (138 * 60)
    # 2) Heavy Tempo / Sweet Spot: 15 min @ 175 W + 68 min @ 255 W + 15 min @ 175 W
    w_tempo = [175.0] * (15 * 60) + [255.0] * (68 * 60) + [175.0] * (15 * 60)
    # 3) Severe VO2max Intervals: 15 min @ 170 W + 6 x (5 min @ 328 W + 5 min @ 150 W) + 10 min @ 160 W
    w_vo2 = [170.0] * (15 * 60) + ([328.0] * 300 + [150.0] * 300) * 6 + [160.0] * (10 * 60)

    workouts = [
        ("Long Easy Base (2.3 h)", w_base),
        ("Heavy Tempo Block (1.63 h)", w_tempo),
        ("6×5 min VO2max (1.4 h)", w_vo2),
    ]
    workout_stats = []
    for lbl, pw in workouts:
        tss = coggan_tss(pw, ftp)
        t1_s = [params.lt1_0_w] * len(pw)
        t2_s = [params.lt2_0_w] * len(pw)
        dl = three_domain_load(pw, t1_s, t2_s)
        workout_stats.append({"label": lbl, "tss": round(tss, 1), **dl})

    # Build Figure 8 (980 x 560, 2 panels)
    lines = _svg_header(
        980,
        560,
        "Figure 4 · Continuous Ventilation Domain Drift & 3-Domain Load vs. TSS",
        "Left: constant 210 W 'Zone 2' ride crossing VT1 under heat/fatigue · Right: three iso-TSS (~115) workouts with distinct domain profiles",
        "Two-panel figure showing live minute ventilation crossing VT1 during a constant-power endurance ride, and comparing Coggan TSS against three-domain physiological load across three iso-TSS workouts.",
    )

    # Panel A (left: x=28..500, y=88..504)
    lines.append(f'  <rect x="28" y="88" width="472" height="416" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="114" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(a) Constant 210 W ride: static power vs. live VE</text>')
    lines.append(f'  <text x="44" y="131" fill="{MUTED}" font-family="{SANS}" font-size="11">Power stays below fresh LT1 (220 W), but VE crosses VT1 at ~{cross_min:.0f} min</text>')
    ax, ay, aw, ah = 82, 154, 396, 266
    # Shade above VT1
    y_vt1 = ay + ah - ((ve_vt1 - 45.0) / 45.0) * ah
    lines.append(f'  <rect x="{ax}" y="{ay}" width="{aw}" height="{y_vt1 - ay:.1f}" fill="{ATP}" fill-opacity="0.09"/>')
    lines.append(f'  <rect x="{ax}" y="{y_vt1:.1f}" width="{aw}" height="{ay + ah - y_vt1:.1f}" fill="{TEAL}" fill-opacity="0.07"/>')
    for yv in (50, 60, 70, 80, 90):
        yy = ay + ah - ((yv - 45.0) / 45.0) * ah
        lines.append(f'  <line x1="{ax}" y1="{yy:.1f}" x2="{ax+aw}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{ax-8}" y="{yy+4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="10">{yv}</text>')
    lines.append(f'  <line x1="{ax}" y1="{y_vt1:.1f}" x2="{ax+aw}" y2="{y_vt1:.1f}" stroke="{ATP}" stroke-width="1.6" stroke-dasharray="6 4"/>')
    lines.append(f'  <text x="{ax+6}" y="{y_vt1-6:.1f}" fill="{ATP}" font-family="{SANS}" font-size="10.5" font-weight="700">VT1 ceiling ({ve_vt1:.1f} L/min) → Heavy domain</text>')

    step = 60
    n = len(ve_live)
    xs_v = [ax + (i / (n - 1)) * aw for i in range(0, n, step)]
    ys_v = [ay + ah - ((ve_live[i] - 45.0) / 45.0) * ah for i in range(0, n, step)]
    ve_fresh_210 = expected_ve_l_min(210.0, params.lt1_0_w, params.lt2_0_w)
    y_fresh = ay + ah - ((ve_fresh_210 - 45.0) / 45.0) * ah
    lines.append(f'  <line x1="{ax}" y1="{y_fresh:.1f}" x2="{ax+aw}" y2="{y_fresh:.1f}" stroke="{SLATE}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    lines.append(f'  <text x="{ax+aw-4}" y="{y_fresh+13:.1f}" text-anchor="end" fill="{SLATE}" font-family="{SANS}" font-size="10">Fresh VE @ 210 W ({ve_fresh_210:.1f} L/min)</text>')
    lines.append(f'  <path d="{_polyline(xs_v, ys_v)}" fill="none" stroke="{TEAL}" stroke-width="2.8"/>')
    if cross_min is not None:
        xc = ax + ((cross_min * 60.0) / (n - 1)) * aw
        lines.append(f'  <circle cx="{xc:.1f}" cy="{y_vt1:.1f}" r="5.5" fill="{ATP}" stroke="{CARD}" stroke-width="2"/>')
    lines.append(f'  <line x1="{ax}" y1="{ay+ah}" x2="{ax+aw}" y2="{ay+ah}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <line x1="{ax}" y1="{ay}" x2="{ax}" y2="{ay+ah}" stroke="{INK}" stroke-width="1.1"/>')
    for hr in (0, 1, 2, 3, 3.5):
        xx = ax + ((hr * 3600) / (n - 1)) * aw
        lines.append(f'  <text x="{xx:.1f}" y="{ay+ah+16}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">{hr:g}h</text>')
    lines.append(f'  <text x="{ax-38}" y="{ay+ah/2:.1f}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="10.5" transform="rotate(-90 {ax-38} {ay+ah/2:.1f})">Minute ventilation VE (L/min)</text>')
    lines.append(f'  <rect x="44" y="452" width="440" height="38" rx="8" fill="{PAPER}" stroke="{BORDER}"/>')
    lines.append(f'  <text x="264" y="468" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="11" font-weight="700">Static Power says: 0 min Heavy · Live VE reveals: {dynamic_heavy_min:.0f} min Heavy</text>')
    lines.append(f'  <text x="264" y="483" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">VE:Power decoupling rises +{100*(ve_live[-1]/ve_fresh_210 - 1):.1f}% from start to finish</text>')

    # Panel B (right: x=516..952, y=88..504): Iso-TSS vs 3-Domain Load
    lines.append(f'  <rect x="516" y="88" width="436" height="416" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="532" y="114" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(b) Three iso-TSS rides (~115 TSS) vs. 3-Domain Load</text>')
    lines.append(f'  <text x="532" y="131" fill="{MUTED}" font-family="{SANS}" font-size="11">Coggan TSS sees identical load; 3-domain channels separate adaptation</text>')

    max_load = max(w["mod_load"] + w["heavy_load"] + w["sev_load"] for w in workout_stats)
    bar_x = 536
    bar_max_w = 392
    for idx, w in enumerate(workout_stats):
        ry = 166 + idx * 98
        tot_load = w["mod_load"] + w["heavy_load"] + w["sev_load"]
        lines.append(f'  <text x="{bar_x}" y="{ry}" fill="{INK}" font-family="{SANS}" font-size="12" font-weight="700">{_esc(w["label"])}</text>')
        lines.append(f'  <text x="{bar_x+bar_max_w}" y="{ry}" text-anchor="end" fill="{SLATE}" font-family="{MONO}" font-size="11" font-weight="700">Coggan TSS = {w["tss"]:.0f}</text>')
        # Stacked 3-domain load bar
        wm = (w["mod_load"] / max_load) * bar_max_w
        wh = (w["heavy_load"] / max_load) * bar_max_w
        ws = (w["sev_load"] / max_load) * bar_max_w
        lines.append(f'  <rect x="{bar_x}" y="{ry+10}" width="{bar_max_w}" height="30" rx="5" fill="{PAPER}" stroke="{BORDER}"/>')
        cx_bar = float(bar_x)
        if wm > 1:
            lines.append(f'  <rect x="{cx_bar:.1f}" y="{ry+10}" width="{wm:.1f}" height="30" rx="4" fill="{TEAL}" fill-opacity="0.35" stroke="{TEAL}"/>')
            cx_bar += wm
        if wh > 1:
            lines.append(f'  <rect x="{cx_bar:.1f}" y="{ry+10}" width="{wh:.1f}" height="30" rx="4" fill="{ATP}" fill-opacity="0.35" stroke="{ATP}"/>')
            cx_bar += wh
        if ws > 1:
            lines.append(f'  <rect x="{cx_bar:.1f}" y="{ry+10}" width="{ws:.1f}" height="30" rx="4" fill="{CRIMSON}" fill-opacity="0.35" stroke="{CRIMSON}"/>')
        lines.append(
            f'  <text x="{bar_x}" y="{ry+56}" fill="{MUTED}" font-family="{SANS}" font-size="10">'
            f'Mod: {w["mod_min"]:.0f}m ({w["mod_load"]:.0f}u) · Heavy: {w["heavy_min"]:.0f}m ({w["heavy_load"]:.0f}u) · Severe: {w["sev_min"]:.0f}m ({w["sev_load"]:.0f}u) · Total = {tot_load:.0f}u</text>'
        )

    # Legend for Panel B
    lines.append(f'  <g font-family="{SANS}" font-size="10.5">')
    lines.append(f'    <rect x="536" y="466" width="12" height="12" rx="2" fill="{TEAL}" fill-opacity="0.4" stroke="{TEAL}"/><text x="554" y="476" fill="{INK}">Moderate (1×)</text>')
    lines.append(f'    <rect x="656" y="466" width="12" height="12" rx="2" fill="{ATP}" fill-opacity="0.4" stroke="{ATP}"/><text x="674" y="476" fill="{INK}">Heavy (2.5×)</text>')
    lines.append(f'    <rect x="772" y="466" width="12" height="12" rx="2" fill="{CRIMSON}" fill-opacity="0.4" stroke="{CRIMSON}"/><text x="790" y="476" fill="{INK}">Severe (6×)</text>')
    lines.append("  </g>")

    lines.append(f'  <rect x="28" y="518" width="924" height="30" rx="8" fill="{TEAL_LIGHT}" />')
    lines.append(f'  <text x="490" y="537" text-anchor="middle" fill="{TEAL}" font-family="{SANS}" font-size="11.5" font-weight="700">Continuous VE exposes hidden domain drift during easy rides, while 3-domain load separates workouts that Coggan TSS treats as identical.</text>')
    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig08-dynamic-ve-domains-and-load.svg", lines)

    return {
        "vt1_ve_l_min": round(ve_vt1, 1),
        "vt2_ve_l_min": round(ve_vt2, 1),
        "fresh_ve_210w": round(ve_fresh_210, 1),
        "end_ve_210w": round(ve_live[-1], 1),
        "ve_decoupling_pct": round(100.0 * (ve_live[-1] / ve_fresh_210 - 1.0), 1),
        "vt1_cross_min": round(cross_min, 1) if cross_min is not None else None,
        "static_heavy_min": round(static_heavy_min, 1),
        "dynamic_heavy_min": round(dynamic_heavy_min, 1),
        "iso_tss_workouts": workout_stats,
    }


def mmp_decomposition_v2(
    t_s: float,
    *,
    cp0_w: float = 300.0,
    w_fast_j: float = 4500.0,
    w_slow_j: float = 14500.0,
    p_fast_max_w: float = 1020.0,
    p_slow_max_w: float = 350.0,
    tau_aero_s: float = 25.0,
    exo_cho_g_per_h: float = 90.0,
    durability: DurabilityParams | None = None,
) -> dict[str, float]:
    """Evaluate exact two-compartment + Meyer RC-circuit + dual-durability MMP at duration t_s."""
    dur = durability or DurabilityParams(cp0_w=cp0_w, w0_kj=(w_fast_j + w_slow_j) / 1000.0)

    # 1) Solve sustainable aerobic ceiling CP_eff(t) for prolonged efforts via fixed-point
    # over glycogen balance and neuromuscular work at steady TT power p_tt = cp_eff.
    cp_eff = cp0_w
    if t_s > 1200.0:
        for _ in range(12):
            cho_ox = cho_oxidation_g_per_h(cp_eff, dur.lt1_0_w, dur.lt2_0_w, dur.ge)
            exo_eff = 0.85 * min(110.0, max(0.0, exo_cho_g_per_h))
            net_burn_g = max(0.0, (cho_ox - exo_eff) * (t_s / 3600.0))
            g_end = max(0.0, dur.g0_g - net_burn_g)
            gly_def = max(0.0, (dur.g_crit_g - g_end) / dur.g_crit_g)
            gly_mult = 1.0 - dur.d_gly_cp * (gly_def**2)
            # Heavy/severe neuromuscular work accumulated above LT1 during the TT
            if cp_eff > dur.lt1_0_w:
                e_hi = ((cp_eff * t_s) / 1000.0) / dur.weight_kg
            else:
                e_hi = 0.15 * ((cp_eff * t_s) / 1000.0) / dur.weight_kg
            nm_mult = math.exp(-dur.k_nm_cp * e_hi)
            cp_eff = 0.5 * cp_eff + 0.5 * (cp0_w * nm_mult * gly_mult)

    # 2) Exact average aerobic power under Meyer (1988) first-order RC-circuit kinetics:
    #    (1/t) * integral_0^t CP_eff * (1 - exp(-u / tau_aero)) du
    x_a = t_s / max(1e-6, tau_aero_s)
    aero_frac_ramp = 1.0 - (1.0 - math.exp(-x_a)) / x_a if x_a > 1e-6 else 0.5 * x_a
    p_aero = cp_eff * aero_frac_ramp

    # 3) Fast phosphagen (W'_fast) and slow glycolytic/metabolic (W'_slow) power contributions
    p_fast = (w_fast_j / t_s) * (1.0 - math.exp(-t_s * p_fast_max_w / max(1.0, w_fast_j)))
    # Slow glycolytic activation (Parolin et al., 1999: rapid Ca2+ phosphorylase turn-on ~2 s)
    glyc_on = 1.0 - math.exp(-t_s / 2.0)
    p_slow = glyc_on * (w_slow_j / t_s) * (1.0 - math.exp(-t_s * p_slow_max_w / max(1.0, w_slow_j)))

    p_total = p_aero + p_fast + p_slow
    return {
        "t_s": t_s,
        "p_total": p_total,
        "p_aero": p_aero,
        "p_fast": p_fast,
        "p_slow": p_slow,
        "cp_eff": cp_eff,
        "aero_pct": 100.0 * p_aero / max(1e-6, p_total),
        "fast_pct": 100.0 * p_fast / max(1e-6, p_total),
        "slow_pct": 100.0 * p_slow / max(1e-6, p_total),
    }


def run_study_5() -> dict[str, object]:
    """Study 5 & Figure 9: Connecting the v2 model back to the MMP curve and component observability."""
    dur = DurabilityParams(cp0_w=300.0, lt1_0_w=220.0, lt2_0_w=286.0, w0_kj=19.0, weight_kg=70.0)
    p_ref = TwoCompartmentParams(cp_w=300.0, w_fast_j=4500.0, w_slow_j=14500.0, weight_kg=70.0)
    tau_aero = p_ref.tau_fast_min_s  # Meyer RC-circuit coupling (~24.7 s)

    # Log-spaced durations from 1 s to 4 h (14,400 s)
    n_pts = 160
    t_min, t_max = 1.0, 14400.0
    ts = [t_min * ((t_max / t_min) ** (i / (n_pts - 1))) for i in range(n_pts)]
    fueled = [mmp_decomposition_v2(t, tau_aero_s=tau_aero, exo_cho_g_per_h=90.0, durability=dur) for t in ts]
    fasted = [mmp_decomposition_v2(t, tau_aero_s=tau_aero, exo_cho_g_per_h=0.0, durability=dur) for t in ts]

    # Key duration checkpoints
    key_ts = [1, 5, 15, 30, 60, 180, 300, 1200, 3600, 7200, 14400]
    checkpoints = {}
    for kt in key_ts:
        f_pt = mmp_decomposition_v2(float(kt), tau_aero_s=tau_aero, exo_cho_g_per_h=90.0, durability=dur)
        u_pt = mmp_decomposition_v2(float(kt), tau_aero_s=tau_aero, exo_cho_g_per_h=0.0, durability=dur)
        checkpoints[str(kt)] = {
            "p_fueled_w": round(f_pt["p_total"], 1),
            "p_fasted_w": round(u_pt["p_total"], 1),
            "p_aero_w": round(f_pt["p_aero"], 1),
            "p_slow_w": round(f_pt["p_slow"], 1),
            "p_fast_w": round(f_pt["p_fast"], 1),
            "aero_pct": round(f_pt["aero_pct"], 1),
            "slow_pct": round(f_pt["slow_pct"], 1),
            "fast_pct": round(f_pt["fast_pct"], 1),
        }

    # Find exact 50/50 aerobic-anaerobic crossover duration (Gastin 2001 benchmark ~75 s)
    crossover_s = next(pt["t_s"] for pt in fueled if pt["aero_pct"] >= 50.0)

    # Build Figure 9 (980 x 650, two vertically aligned log-time panels)
    lines = _svg_header(
        980,
        650,
        "Figure 5 · Mean Maximal Power (MMP) Decomposition & Component Observability",
        "Exact v2 MMP curve (1 s → 4 h): Meyer RC-circuit aerobic ramp + W′_fast + W′_slow + fueled vs. fasted durability",
        "Two aligned log-time panels showing the stacked power contributions to Mean Maximal Power from 1 second to 4 hours, fueled vs fasted durability divergence beyond 1 hour, energy-system percentage shares, and which duration band observes each physiological parameter.",
    )

    x0, xw = 80.0, 844.0
    log_min, log_max = math.log10(t_min), math.log10(t_max)

    def map_t(t: float) -> float:
        return x0 + ((math.log10(t) - log_min) / (log_max - log_min)) * xw

    def band_path(xs: list[float], y_top: list[float], y_bot: list[float]) -> str:
        top = _polyline(xs, y_top)
        bot = " ".join(f"L{x:.1f},{y:.1f}" for x, y in reversed(list(zip(xs, y_bot))))
        return f"{top} {bot} Z"

    # Top panel: Stacked MMP curve (y=86..364)
    lines.append(f'  <rect x="28" y="86" width="924" height="278" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="110" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(a) Mean Maximal Power (MMP) built from the v2 components · 70 kg reference rider (CP = 300 W)</text>')
    ay, ah = 128.0, 198.0
    p_max_axis = 1200.0

    def map_p(p: float) -> float:
        return ay + ah - (min(p_max_axis, max(0.0, p)) / p_max_axis) * ah

    # Horizontal gridlines
    for pv in (0, 200, 400, 600, 800, 1000, 1200):
        yy = map_p(float(pv))
        lines.append(f'  <line x1="{x0}" y1="{yy:.1f}" x2="{x0+xw}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{x0-8}" y="{yy+4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="10">{pv}</text>')

    # Vertical duration gridlines
    ticks = [(1, "1s"), (5, "5s"), (15, "15s"), (30, "30s"), (60, "1m"), (180, "3m"), (300, "5m"), (1200, "20m"), (3600, "1h"), (7200, "2h"), (14400, "4h")]
    for tv, lbl in ticks:
        xx = map_t(float(tv))
        lines.append(f'  <line x1="{xx:.1f}" y1="{ay}" x2="{xx:.1f}" y2="{ay+ah}" stroke="{GRID}" stroke-dasharray="3 4"/>')

    xs = [map_t(pt["t_s"]) for pt in fueled]
    y0_line = [map_p(0.0)] * len(xs)
    y_aero = [map_p(pt["p_aero"]) for pt in fueled]
    y_aero_slow = [map_p(pt["p_aero"] + pt["p_slow"]) for pt in fueled]
    y_total = [map_p(pt["p_total"]) for pt in fueled]
    y_fasted = [map_p(pt["p_total"]) for pt in fasted]

    # Stacked component fills
    lines.append(f'  <path d="{band_path(xs, y_aero, y0_line)}" fill="{TEAL}" fill-opacity="0.24"/>')
    lines.append(f'  <path d="{band_path(xs, y_aero_slow, y_aero)}" fill="{PLUM}" fill-opacity="0.24"/>')
    lines.append(f'  <path d="{band_path(xs, y_total, y_aero_slow)}" fill="{CRIMSON}" fill-opacity="0.24"/>')

    # Reference threshold lines (CP and LT1) — showing LT1 sits BELOW the 1s..2h MMP curve!
    y_cp = map_p(300.0)
    y_lt1 = map_p(220.0)
    lines.append(f'  <line x1="{x0}" y1="{y_cp:.1f}" x2="{x0+xw}" y2="{y_cp:.1f}" stroke="{TEAL}" stroke-width="1.3" stroke-dasharray="6 4"/>')
    lines.append(f'  <text x="{x0+xw-4}" y="{y_cp-5:.1f}" text-anchor="end" fill="{TEAL}" font-family="{SANS}" font-size="10" font-weight="700">CP = 300 W</text>')
    lines.append(f'  <line x1="{x0}" y1="{y_lt1:.1f}" x2="{x0+xw}" y2="{y_lt1:.1f}" stroke="{ATP}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    lines.append(f'  <text x="{x0+6}" y="{y_lt1-5:.1f}" fill="{ATP}" font-family="{SANS}" font-size="10" font-weight="700">LT1 = 220 W (below 1 s–2 h MMP → unobservable from fresh MMP alone)</text>')

    # Fueled total MMP (solid ink) & Fasted durability branch (dashed crimson beyond 30 min)
    lines.append(f'  <path d="{_polyline(xs, y_total)}" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    xs_f = [map_t(pt["t_s"]) for pt in fasted if pt["t_s"] >= 1800.0]
    ys_f = [map_p(pt["p_total"]) for pt in fasted if pt["t_s"] >= 1800.0]
    lines.append(f'  <path d="{_polyline(xs_f, ys_f)}" fill="none" stroke="{CRIMSON}" stroke-width="2.3" stroke-dasharray="6 4"/>')
    lines.append(f'  <text x="{map_t(14400)-4:.1f}" y="{map_p(checkpoints["14400"]["p_fueled_w"])-7:.1f}" text-anchor="end" fill="{INK}" font-family="{SANS}" font-size="9.8" font-weight="700">90 g/h ({checkpoints["14400"]["p_fueled_w"]:.0f} W)</text>')
    lines.append(f'  <text x="{map_t(14400)-4:.1f}" y="{map_p(checkpoints["14400"]["p_fasted_w"])+13:.1f}" text-anchor="end" fill="{CRIMSON}" font-family="{SANS}" font-size="9.8" font-weight="700">Fasted ({checkpoints["14400"]["p_fasted_w"]:.0f} W)</text>')

    # Axes & Legend for panel A
    lines.append(f'  <line x1="{x0}" y1="{ay+ah}" x2="{x0+xw}" y2="{ay+ah}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <line x1="{x0}" y1="{ay}" x2="{x0}" y2="{ay+ah}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <text x="38" y="{ay+ah/2:.1f}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="11" font-weight="700" transform="rotate(-90 38 {ay+ah/2:.1f})">Power (W)</text>')
    lines.append(f'  <g font-family="{SANS}" font-size="10.5">')
    lines.append(f'    <rect x="86" y="341" width="12" height="12" rx="2" fill="{CRIMSON}" fill-opacity="0.32" stroke="{CRIMSON}"/><text x="103" y="351" fill="{INK}">W′_fast (PCr)</text>')
    lines.append(f'    <rect x="206" y="341" width="12" height="12" rx="2" fill="{PLUM}" fill-opacity="0.32" stroke="{PLUM}"/><text x="223" y="351" fill="{INK}">W′_slow (glycolytic)</text>')
    lines.append(f'    <rect x="366" y="341" width="12" height="12" rx="2" fill="{TEAL}" fill-opacity="0.32" stroke="{TEAL}"/><text x="383" y="351" fill="{INK}">Aerobic (Meyer τ={tau_aero:.1f}s)</text>')
    lines.append(f'    <line x1="548" y1="347" x2="572" y2="347" stroke="{INK}" stroke-width="2.4"/><text x="578" y="351" fill="{INK}">Total MMP (90 g/h)</text>')
    lines.append(f'    <line x1="716" y1="347" x2="740" y2="347" stroke="{CRIMSON}" stroke-width="2.2" stroke-dasharray="5 3"/><text x="746" y="351" fill="{CRIMSON}">Fasted tail (0 g/h)</text>')
    lines.append("  </g>")

    # Bottom panel: % Energy Shares + Observability Windows (y=378..602)
    lines.append(f'  <rect x="28" y="378" width="924" height="224" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="402" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">(b) Pathway share (% of MMP) &amp; which duration window identifies each parameter</text>')
    by, bh = 418.0, 108.0

    def map_pct(pct: float) -> float:
        return by + bh - (pct / 100.0) * bh

    for pct in (0, 25, 50, 75, 100):
        yy = map_pct(float(pct))
        lines.append(f'  <line x1="{x0}" y1="{yy:.1f}" x2="{x0+xw}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{x0-8}" y="{yy+4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="10">{pct}%</text>')

    y_p0 = [map_pct(0.0)] * len(xs)
    y_pa = [map_pct(pt["aero_pct"]) for pt in fueled]
    y_pas = [map_pct(pt["aero_pct"] + pt["slow_pct"]) for pt in fueled]
    y_p100 = [map_pct(100.0)] * len(xs)
    lines.append(f'  <path d="{band_path(xs, y_pa, y_p0)}" fill="{TEAL}" fill-opacity="0.24"/>')
    lines.append(f'  <path d="{band_path(xs, y_pas, y_pa)}" fill="{PLUM}" fill-opacity="0.24"/>')
    lines.append(f'  <path d="{band_path(xs, y_p100, y_pas)}" fill="{CRIMSON}" fill-opacity="0.24"/>')
    lines.append(f'  <path d="{_polyline(xs, y_pa)}" fill="none" stroke="{TEAL}" stroke-width="2"/>')
    lines.append(f'  <path d="{_polyline(xs, y_pas)}" fill="none" stroke="{PLUM}" stroke-width="1.6"/>')

    # 50/50 aerobic-anaerobic crossover marker
    xcross = map_t(crossover_s)
    lines.append(f'  <line x1="{xcross:.1f}" y1="{by}" x2="{xcross:.1f}" y2="{by+bh}" stroke="{INK}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    lines.append(f'  <circle cx="{xcross:.1f}" cy="{map_pct(50.0):.1f}" r="4.5" fill="{INK}" stroke="{CARD}" stroke-width="1.6"/>')
    lines.append(f'  <text x="{xcross+6:.1f}" y="{map_pct(50.0)-6:.1f}" fill="{INK}" font-family="{SANS}" font-size="10" font-weight="700">50/50 @ {crossover_s:.0f}s</text>')

    lines.append(f'  <line x1="{x0}" y1="{by+bh}" x2="{x0+xw}" y2="{by+bh}" stroke="{INK}" stroke-width="1.1"/>')
    lines.append(f'  <line x1="{x0}" y1="{by}" x2="{x0}" y2="{by+bh}" stroke="{INK}" stroke-width="1.1"/>')
    for tv, lbl in ticks:
        xx = map_t(float(tv))
        lines.append(f'  <text x="{xx:.1f}" y="{by+bh+15}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">{lbl}</text>')

    # Observability window pills aligned directly under the log-time ticks (y=550..588)
    windows = [
        (1.0, 15.0, "1–15 s: P_max & W′_fast", CRIMSON, CRIMSON_LIGHT),
        (18.0, 180.0, "20 s–3 m: W′_slow shoulder", PLUM, PLUM_LIGHT),
        (200.0, 1800.0, "3–30 m: CP & total W′", TEAL, TEAL_LIGHT),
        (2100.0, 14400.0, "35 m–4 h: Dual durability (fuel + E_hi)", ATP, ATP_LIGHT),
    ]
    for w_lo, w_hi, w_lbl, stroke_c, fill_c in windows:
        wx1, wx2 = map_t(w_lo), map_t(w_hi)
        lines.append(f'  <rect x="{wx1:.1f}" y="554" width="{wx2-wx1:.1f}" height="32" rx="6" fill="{fill_c}" stroke="{stroke_c}" stroke-width="1.1"/>')
        lines.append(f'  <text x="{(wx1+wx2)/2:.1f}" y="574" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="10" font-weight="700">{_esc(w_lbl)}</text>')

    lines.append(f'  <rect x="28" y="612" width="924" height="28" rx="8" fill="{TEAL_LIGHT}" />')
    lines.append(f'  <text x="490" y="630" text-anchor="middle" fill="{TEAL}" font-family="{SANS}" font-size="11.2" font-weight="700">MMP identifies P_max, W′_fast, W′_slow, CP, and prolonged fade — but LT1, VO2max vs. GE, and recovery τ require internal/intermittent data.</text>')
    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig09-mmp-component-observability.svg", lines)

    return {
        "tau_aero_s": round(tau_aero, 1),
        "crossover_50_50_s": round(crossover_s, 1),
        "checkpoints": checkpoints,
    }


def run_benchmark_sensitivity() -> dict[str, object]:
    """Repeat Research Note 01 Fig 1: 6-panel one-at-a-time sensitivity on the v2 MMP curve."""
    t_min, t_max = 1.0, 14400.0
    ts = [t_min * ((t_max / t_min) ** (i / 119)) for i in range(120)]
    base_dur = DurabilityParams(cp0_w=300.0, lt1_0_w=220.0, lt2_0_w=286.0, w0_kj=19.0, weight_kg=70.0)

    def eval_curve(**kw: object) -> list[float]:
        cp = float(kw.get("cp0_w", 300.0))
        wf = float(kw.get("w_fast_j", 4500.0))
        ws = float(kw.get("w_slow_j", 14500.0))
        pfm = float(kw.get("p_fast_max_w", 1020.0))
        exo = float(kw.get("exo_cho_g_per_h", 90.0))
        knm = float(kw.get("k_nm_cp", 0.0022))
        tau_a = TwoCompartmentParams(cp_w=cp, w_fast_j=wf, w_slow_j=ws, weight_kg=70.0).tau_fast_min_s
        dur = DurabilityParams(
            cp0_w=cp,
            lt1_0_w=220.0 * (cp / 300.0),
            lt2_0_w=286.0 * (cp / 300.0),
            w0_kj=(wf + ws) / 1000.0,
            weight_kg=70.0,
            k_nm_cp=knm,
        )
        return [
            mmp_decomposition_v2(
                t,
                cp0_w=cp,
                w_fast_j=wf,
                w_slow_j=ws,
                p_fast_max_w=pfm,
                tau_aero_s=tau_a,
                exo_cho_g_per_h=exo,
                durability=dur,
            )["p_total"]
            for t in ts
        ]

    panels = [
        ("(a) Peak fast power P_max,fast", "1–15 s sprint peak", [("700 W", {"p_fast_max_w": 700.0}, SLATE), ("1020 W", {"p_fast_max_w": 1020.0}, TEAL), ("1400 W", {"p_fast_max_w": 1400.0}, CRIMSON)], 0.0, 1500.0, 1.0, 180.0),
        ("(b) Fast pool W′_fast (PCr)", "5–30 s sprint carry", [("2.5 kJ", {"w_fast_j": 2500.0}, SLATE), ("4.5 kJ", {"w_fast_j": 4500.0}, TEAL), ("7.5 kJ", {"w_fast_j": 7500.0}, CRIMSON)], 200.0, 1200.0, 1.0, 300.0),
        ("(c) Slow pool W′_slow (glycolytic)", "30 s–10 m shoulder", [("9.0 kJ", {"w_slow_j": 9000.0}, SLATE), ("14.5 kJ", {"w_slow_j": 14500.0}, TEAL), ("22.0 kJ", {"w_slow_j": 22000.0}, PLUM)], 250.0, 750.0, 15.0, 1800.0),
        ("(d) Critical Power CP_0", "3 m–4 h ceiling (+ τ_aero)", [("250 W", {"cp0_w": 250.0}, SLATE), ("300 W", {"cp0_w": 300.0}, TEAL), ("350 W", {"cp0_w": 350.0}, ATP)], 150.0, 520.0, 60.0, 14400.0),
        ("(e) On-bike fueling (g/h CHO)", "1.5–4 h glycogen tail", [("0 g/h", {"exo_cho_g_per_h": 0.0}, CRIMSON), ("45 g/h", {"exo_cho_g_per_h": 45.0}, AMBER), ("90 g/h", {"exo_cho_g_per_h": 90.0}, TEAL)], 180.0, 340.0, 1200.0, 14400.0),
        ("(f) Neuromuscular decay k_nm", "45 m–4 h contractile fade", [("0.0010", {"k_nm_cp": 0.0010}, TEAL), ("0.0022", {"k_nm_cp": 0.0022}, AMBER), ("0.0045", {"k_nm_cp": 0.0045}, CRIMSON)], 160.0, 340.0, 1200.0, 14400.0),
    ]

    lines = _svg_header(
        980,
        590,
        "Figure 6 · One-at-a-Time Parameter Sensitivity of the v2 MMP Model",
        "Replication of Research Note 01 Fig. 1 across the six core v2 parameters · 70 kg reference rider (CP = 300 W, W′ = 4.5 + 14.5 kJ)",
        "Six-panel parameter sensitivity analysis showing how peak fast power, W'_fast, W'_slow, CP_0, on-bike carbohydrate fueling, and neuromuscular decay each control a distinct duration band of the MMP curve.",
    )

    cw, ch = 296, 224
    gx, gy = 18, 18
    x_start, y_start = 28, 88

    out_summary: dict[str, dict[str, float]] = {}
    for idx, (title, sub, variants, ylo, yhi, xlo, xhi) in enumerate(panels):
        row, col = divmod(idx, 3)
        px = x_start + col * (cw + gx)
        py = y_start + row * (ch + gy)
        lines.append(f'  <rect x="{px}" y="{py}" width="{cw}" height="{ch}" rx="12" fill="{CARD}" stroke="{BORDER}" />')
        lines.append(f'  <text x="{px+14}" y="{py+22}" fill="{INK}" font-family="{SANS}" font-size="12" font-weight="700">{_esc(title)}</text>')
        lines.append(f'  <text x="{px+14}" y="{py+37}" fill="{MUTED}" font-family="{SANS}" font-size="10">{_esc(sub)}</text>')

        pl, pr, pt, pb = px + 44, px + cw - 14, py + 48, py + ch - 42
        pw, ph = pr - pl, pb - pt
        lmin, lmax = math.log10(xlo), math.log10(xhi)

        def mx(t: float) -> float:
            return pl + ((math.log10(t) - lmin) / (lmax - lmin)) * pw

        def my(p: float) -> float:
            return pb - ((min(yhi, max(ylo, p)) - ylo) / (yhi - ylo)) * ph

        # Horizontal grid
        step_y = 50.0 if (yhi - ylo) <= 220 else (100.0 if (yhi - ylo) <= 500 else 300.0)
        yv = math.ceil(ylo / step_y) * step_y
        while yv <= yhi + 1e-6:
            yy = my(yv)
            lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
            lines.append(f'  <text x="{pl-6}" y="{yy+3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="9">{yv:.0f}</text>')
            yv += step_y

        # Duration ticks inside window
        all_ticks = [(1, "1s"), (5, "5s"), (15, "15s"), (60, "1m"), (300, "5m"), (1200, "20m"), (3600, "1h"), (14400, "4h")]
        for tv, tlbl in all_ticks:
            if xlo <= tv <= xhi:
                xx = mx(float(tv))
                lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" stroke-dasharray="3 4"/>')
                lines.append(f'  <text x="{xx:.1f}" y="{pb+13}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="9">{tlbl}</text>')

        panel_vals: dict[str, float] = {}
        lx = px + 14
        for v_lbl, kw, v_col in variants:
            curve = eval_curve(**kw)
            sub_pts = [(mx(t), my(p)) for t, p in zip(ts, curve) if xlo <= t <= xhi]
            lines.append(f'  <path d="{_polyline([u[0] for u in sub_pts], [u[1] for u in sub_pts])}" fill="none" stroke="{v_col}" stroke-width="2.1"/>')
            lines.append(f'  <line x1="{lx}" y1="{py+ch-13}" x2="{lx+14}" y2="{py+ch-13}" stroke="{v_col}" stroke-width="2.2"/>')
            lines.append(f'  <text x="{lx+18}" y="{py+ch-9}" fill="{INK}" font-family="{SANS}" font-size="9.5">{_esc(v_lbl)}</text>')
            lx += 88
            # Record representative power inside the panel's primary band
            probe_t = math.sqrt(xlo * xhi)
            nearest_i = min(range(len(ts)), key=lambda k: abs(ts[k] - probe_t))
            panel_vals[v_lbl] = round(curve[nearest_i], 1)
        out_summary[title] = panel_vals
        lines.append(f'  <line x1="{pl}" y1="{pb}" x2="{pr}" y2="{pb}" stroke="{INK}" stroke-width="1"/>')
        lines.append(f'  <line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pb}" stroke="{INK}" stroke-width="1"/>')

    lines.append(f'  <rect x="28" y="558" width="924" height="22" rx="6" fill="{TEAL_LIGHT}" />')
    lines.append(f'  <text x="490" y="573" text-anchor="middle" fill="{TEAL}" font-family="{SANS}" font-size="11" font-weight="700">Every v2 parameter maps cleanly to its own MMP window — with fueling and neuromuscular decay replacing Paper 1’s single log-fade slope A.</text>')
    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig10-v2-parameter-sensitivity.svg", lines)
    return out_summary


def run_benchmark_archetypes() -> dict[str, object]:
    """Repeat Research Note 01 Study 1 (Fig 2): Three 70 kg rider archetypes under the v2 model."""
    archetypes = [
        (
            "Sprinter",
            dict(cp0_w=255.0, w_fast_j=7000.0, w_slow_j=20000.0, p_fast_max_w=1380.0, p_slow_max_w=460.0, lt1=185.0, lt2=244.0, knm=0.0030),
        ),
        (
            "All-rounder",
            dict(cp0_w=295.0, w_fast_j=4500.0, w_slow_j=14000.0, p_fast_max_w=1050.0, p_slow_max_w=350.0, lt1=220.0, lt2=282.0, knm=0.0022),
        ),
        (
            "Climber / Diesel",
            dict(cp0_w=330.0, w_fast_j=2800.0, w_slow_j=8700.0, p_fast_max_w=730.0, p_slow_max_w=250.0, lt1=258.0, lt2=316.0, knm=0.0014),
        ),
    ]

    t_min, t_max = 1.0, 14400.0
    ts = [t_min * ((t_max / t_min) ** (i / 119)) for i in range(120)]
    lmin, lmax = math.log10(t_min), math.log10(t_max)

    lines = _svg_header(
        980,
        460,
        "Figure 7 · Three 70 kg Rider Archetypes Under the v2 Model",
        "Replication of Research Note 01 Fig. 2 · stacked W′_fast (crimson), W′_slow (plum), Meyer aerobic (teal), and fasted 4 h tail (dashed)",
        "Three-column comparison of Sprinter, All-rounder, and Climber/Diesel 70 kg riders decomposed into fast phosphagen, slow glycolytic, and Meyer RC-circuit aerobic power from 1 second to 4 hours.",
    )

    cw, ch = 296, 316
    gx = 18
    x_start, y_start = 28, 88

    def band_path(xs: list[float], yt: list[float], yb: list[float]) -> str:
        return _polyline(xs, yt) + " " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in reversed(list(zip(xs, yb)))) + " Z"

    summary: dict[str, dict[str, float]] = {}
    for idx, (name, cfg) in enumerate(archetypes):
        px = x_start + idx * (cw + gx)
        py = y_start
        tc = TwoCompartmentParams(cp_w=cfg["cp0_w"], w_fast_j=cfg["w_fast_j"], w_slow_j=cfg["w_slow_j"], weight_kg=70.0)
        dur = DurabilityParams(
            cp0_w=cfg["cp0_w"],
            lt1_0_w=cfg["lt1"],
            lt2_0_w=cfg["lt2"],
            w0_kj=(cfg["w_fast_j"] + cfg["w_slow_j"]) / 1000.0,
            weight_kg=70.0,
            k_nm_cp=cfg["knm"],
        )
        fueled = [
            mmp_decomposition_v2(
                t,
                cp0_w=cfg["cp0_w"],
                w_fast_j=cfg["w_fast_j"],
                w_slow_j=cfg["w_slow_j"],
                p_fast_max_w=cfg["p_fast_max_w"],
                p_slow_max_w=cfg["p_slow_max_w"],
                tau_aero_s=tc.tau_fast_min_s,
                exo_cho_g_per_h=90.0,
                durability=dur,
            )
            for t in ts
        ]
        fasted = [
            mmp_decomposition_v2(
                t,
                cp0_w=cfg["cp0_w"],
                w_fast_j=cfg["w_fast_j"],
                w_slow_j=cfg["w_slow_j"],
                p_fast_max_w=cfg["p_fast_max_w"],
                p_slow_max_w=cfg["p_slow_max_w"],
                tau_aero_s=tc.tau_fast_min_s,
                exo_cho_g_per_h=0.0,
                durability=dur,
            )
            for t in ts
        ]
        cross_s = next(pt["t_s"] for pt in fueled if pt["aero_pct"] >= 50.0)
        p1 = fueled[0]["p_total"]
        p5m = mmp_decomposition_v2(
            300.0,
            cp0_w=cfg["cp0_w"],
            w_fast_j=cfg["w_fast_j"],
            w_slow_j=cfg["w_slow_j"],
            p_fast_max_w=cfg["p_fast_max_w"],
            p_slow_max_w=cfg["p_slow_max_w"],
            tau_aero_s=tc.tau_fast_min_s,
            exo_cho_g_per_h=90.0,
            durability=dur,
        )["p_total"]
        p4h_f = fueled[-1]["p_total"]
        p4h_u = fasted[-1]["p_total"]

        lines.append(f'  <rect x="{px}" y="{py}" width="{cw}" height="{ch}" rx="12" fill="{CARD}" stroke="{BORDER}" />')
        lines.append(f'  <text x="{px+14}" y="{py+24}" fill="{INK}" font-family="{SANS}" font-size="13.5" font-weight="700">{_esc(name)}</text>')
        lines.append(
            f'  <text x="{px+14}" y="{py+40}" fill="{MUTED}" font-family="{MONO}" font-size="9.5">'
            f'CP {cfg["cp0_w"]:.0f}W · W′ {cfg["w_fast_j"]/1000:.1f}+{cfg["w_slow_j"]/1000:.1f}kJ · τ_f {tc.tau_fast_min_s:.1f}s</text>'
        )
        pl, pr, pt, pb = px + 42, px + cw - 12, py + 54, py + ch - 60
        pw, ph = pr - pl, pb - pt
        p_cap = 1600.0

        def mx(t: float) -> float:
            return pl + ((math.log10(t) - lmin) / (lmax - lmin)) * pw

        def my(p: float) -> float:
            return pb - (min(p_cap, max(0.0, p)) / p_cap) * ph

        for yv in (0, 400, 800, 1200, 1600):
            yy = my(float(yv))
            lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
            lines.append(f'  <text x="{pl-6}" y="{yy+3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="9">{yv}</text>')
        for tv, tlbl in [(1, "1s"), (15, "15s"), (60, "1m"), (300, "5m"), (3600, "1h"), (14400, "4h")]:
            xx = mx(float(tv))
            lines.append(f'  <line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pb}" stroke="{GRID}" stroke-dasharray="3 4"/>')
            lines.append(f'  <text x="{xx:.1f}" y="{pb+13}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="9">{tlbl}</text>')

        xs = [mx(p["t_s"]) for p in fueled]
        y0l = [my(0.0)] * len(xs)
        ya = [my(p["p_aero"]) for p in fueled]
        yas = [my(p["p_aero"] + p["p_slow"]) for p in fueled]
        yt = [my(p["p_total"]) for p in fueled]
        lines.append(f'  <path d="{band_path(xs, ya, y0l)}" fill="{TEAL}" fill-opacity="0.25"/>')
        lines.append(f'  <path d="{band_path(xs, yas, ya)}" fill="{PLUM}" fill-opacity="0.25"/>')
        lines.append(f'  <path d="{band_path(xs, yt, yas)}" fill="{CRIMSON}" fill-opacity="0.25"/>')
        lines.append(f'  <path d="{_polyline(xs, yt)}" fill="none" stroke="{INK}" stroke-width="2"/>')
        # Fasted tail beyond 30 min
        xs_u = [mx(p["t_s"]) for p in fasted if p["t_s"] >= 1800.0]
        ys_u = [my(p["p_total"]) for p in fasted if p["t_s"] >= 1800.0]
        lines.append(f'  <path d="{_polyline(xs_u, ys_u)}" fill="none" stroke="{CRIMSON}" stroke-width="1.8" stroke-dasharray="4 3"/>')
        # Crossover vertical marker
        xc = mx(cross_s)
        lines.append(f'  <line x1="{xc:.1f}" y1="{pt}" x2="{xc:.1f}" y2="{pb}" stroke="{INK}" stroke-width="1" stroke-dasharray="3 3"/>')
        lines.append(f'  <line x1="{pl}" y1="{pb}" x2="{pr}" y2="{pb}" stroke="{INK}" stroke-width="1"/>')
        lines.append(f'  <line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pb}" stroke="{INK}" stroke-width="1"/>')
        lines.append(
            f'  <text x="{px+14}" y="{py+ch-28}" fill="{INK}" font-family="{SANS}" font-size="10">'
            f'50/50 @ <tspan font-weight="700">{cross_s:.0f}s</tspan> · τ_slow = <tspan font-weight="700">{tc.tau_slow_min_s:.0f}s</tspan></text>'
        )
        lines.append(
            f'  <text x="{px+14}" y="{py+ch-12}" fill="{MUTED}" font-family="{SANS}" font-size="9.8">'
            f'1s: {p1:.0f}W · 5m: {p5m:.0f}W · 4h: {p4h_f:.0f}/{p4h_u:.0f}W</text>'
        )

        summary[name] = {
            "cp_w": cfg["cp0_w"],
            "w_fast_kj": cfg["w_fast_j"] / 1000.0,
            "w_slow_kj": cfg["w_slow_j"] / 1000.0,
            "tau_fast_s": round(tc.tau_fast_min_s, 1),
            "tau_slow_s": round(tc.tau_slow_min_s, 1),
            "crossover_50_50_s": round(cross_s, 1),
            "p_1s_w": round(p1, 1),
            "p_5m_w": round(p5m, 1),
            "p_4h_fueled_w": round(p4h_f, 1),
            "p_4h_fasted_w": round(p4h_u, 1),
        }

    lines.append(f'  <rect x="28" y="418" width="924" height="28" rx="8" fill="{TEAL_LIGHT}" />')
    lines.append(f'  <text x="490" y="436" text-anchor="middle" fill="{TEAL}" font-family="{SANS}" font-size="11.2" font-weight="700">The Climber hits 50% aerobic in 52 s and refills W′ faster than the Sprinter (τ_slow 237 s vs. 291 s) while losing far less power fasted.</text>')
    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig11-v2-rider-archetypes.svg", lines)
    return summary


def run_benchmark_road_race() -> dict[str, object]:
    """Repeat Research Note 01 Study 3 (Fig 4): Exact 2.5 h (9,000 s) simulated road race, v1 vs v2."""
    n_s = 9000
    power = [210.0] * n_s
    for s in range(1800, 5400):
        power[s] = 248.0
    for s in range(4500, 4800):
        power[s] = 0.0
    for s in range(1500, 1680):
        power[s] = 380.0
    for s in range(3300, 3540):
        power[s] = 360.0
    for s in range(6300, 6480):
        power[s] = 370.0
    for s in range(7800, 8040):
        power[s] = 345.0

    # Paper 1 (v1): single-axis above-LT1 durability (E0 = 5.0 kJ/kg, lambda_cp = 0.0042, lambda_w = 0.015) + Skiba
    lt1_0 = 225.0
    cp_v1: list[float] = []
    ws_v1: list[float] = []
    e_above = 0.0
    for p in power:
        ex = max(0.0, e_above - 5.0)
        cp_v1.append(300.0 * math.exp(-0.0042 * ex))
        ws_v1.append(math.exp(-0.015 * ex))
        if p > lt1_0:
            e_above += (p / 1000.0) / 70.0
    w_v1 = simulate_skiba_single_tank(power, 300.0, 19000.0, cp_series=cp_v1, w_scale_series=ws_v1)

    # Paper 2 (v2): dual-mechanism durability + two-compartment W' under 90 g/h (fueled) and 15 g/h (under-fueled)
    dur_race = DurabilityParams(cp0_w=300.0, lt1_0_w=225.0, lt2_0_w=288.0, w0_kj=19.0, weight_kg=70.0)
    tc_race = TwoCompartmentParams(cp_w=300.0, w_fast_j=4500.0, w_slow_j=14500.0, weight_kg=70.0)

    d_v2_f = simulate_dual_durability(power, exo_cho_g_per_h=90.0, params=dur_race)
    w_v2_f = simulate_two_compartment(power, tc_race, cp_series=d_v2_f["cp_w"], w_scale_series=d_v2_f["w_scale"])

    d_v2_u = simulate_dual_durability(power, exo_cho_g_per_h=15.0, params=dur_race)
    w_v2_u = simulate_two_compartment(power, tc_race, cp_series=d_v2_u["cp_w"], w_scale_series=d_v2_u["w_scale"])

    lines = _svg_header(
        980,
        520,
        "Figure 8 · Direct Replication of Paper 1’s 2.5 h Road Race (v1 vs. v2)",
        "Exact same 9,000 s race trace (2,071 kJ · 4 severe climbs + 5 min coast) · comparing v1 Skiba against v2 fueled (90 g/h) & under-fueled (15 g/h)",
        "Two-panel direct comparison of Paper 1 v1 single-tank Skiba and single-axis durability against Paper 2 v2 two-compartment W' balance and fuel-aware durability on the exact same 2.5-hour simulated road race.",
    )

    # Top panel: Power trace + dynamic CP(t) across v1, v2 fueled, v2 under-fueled (y=86..256)
    lines.append(f'  <rect x="28" y="86" width="924" height="170" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="109" fill="{INK}" font-family="{SANS}" font-size="13" font-weight="700">(a) Race power profile &amp; dynamic Critical Power CP(t)</text>')
    pl, pr, pt, pb = 76.0, 932.0, 122.0, 232.0
    pw, ph = pr - pl, pb - pt
    step = 15

    def xt(s: int) -> float:
        return pl + (s / (n_s - 1)) * pw

    def yp(p: float) -> float:
        return pb - (min(420.0, max(0.0, p)) / 420.0) * ph

    for yv in (0, 100, 200, 300, 400):
        yy = yp(float(yv))
        lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{pl-8}" y="{yy+3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="9.5">{yv}</text>')

    xs = [xt(i) for i in range(0, n_s, step)]
    # Power ribbon in muted sand
    yp_trace = [yp(power[i]) for i in range(0, n_s, step)]
    lines.append(f'  <path d="{_polyline(xs, yp_trace)}" fill="none" stroke="#c8bfb0" stroke-width="1.3"/>')
    lines.append(f'  <path d="{_polyline(xs, [yp(cp_v1[i]) for i in range(0, n_s, step)])}" fill="none" stroke="{SLATE}" stroke-width="2" stroke-dasharray="6 4"/>')
    lines.append(f'  <path d="{_polyline(xs, [yp(d_v2_f["cp_w"][i]) for i in range(0, n_s, step)])}" fill="none" stroke="{TEAL}" stroke-width="2.4"/>')
    lines.append(f'  <path d="{_polyline(xs, [yp(d_v2_u["cp_w"][i]) for i in range(0, n_s, step)])}" fill="none" stroke="{CRIMSON}" stroke-width="2.4"/>')
    lines.append(f'  <line x1="{pl}" y1="{pb}" x2="{pr}" y2="{pb}" stroke="{INK}" stroke-width="1"/>')
    lines.append(f'  <line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pb}" stroke="{INK}" stroke-width="1"/>')
    lines.append(f'  <text x="38" y="{(pt+pb)/2:.1f}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="10.5" transform="rotate(-90 38 {(pt+pb)/2:.1f})">Power (W)</text>')

    # Bottom panel: W'_bal(t) comparison across v1, v2 fueled, v2 under-fueled (y=268..474)
    lines.append(f'  <rect x="28" y="268" width="924" height="206" rx="12" fill="{CARD}" stroke="{BORDER}" />')
    lines.append(f'  <text x="44" y="291" fill="{INK}" font-family="{SANS}" font-size="13" font-weight="700">(b) Remaining W′ balance: faster post-climb bounce-back (W′_fast) &amp; late-race fueling divergence</text>')
    wt_top, wt_bot = 306.0, 424.0
    wh = wt_bot - wt_top

    def yw(kj: float) -> float:
        return wt_bot - (min(20.0, max(0.0, kj)) / 20.0) * wh

    for yv in (0, 5, 10, 15, 20):
        yy = yw(float(yv))
        lines.append(f'  <line x1="{pl}" y1="{yy:.1f}" x2="{pr}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{pl-8}" y="{yy+3.5:.1f}" text-anchor="end" fill="{MUTED}" font-family="{SANS}" font-size="9.5">{yv}</text>')
    for s_tick, lbl in [(0, "0h"), (1800, "0.5h"), (3600, "1h"), (5400, "1.5h"), (7200, "2h"), (9000, "2.5h")]:
        xx = xt(s_tick)
        lines.append(f'  <line x1="{xx:.1f}" y1="{wt_top}" x2="{xx:.1f}" y2="{wt_bot}" stroke="{GRID}" stroke-dasharray="3 4"/>')
        lines.append(f'  <text x="{xx:.1f}" y="{wt_bot+15}" text-anchor="middle" fill="{MUTED}" font-family="{SANS}" font-size="10">{lbl}</text>')

    lines.append(f'  <path d="{_polyline(xs, [yw(w_v1[i]) for i in range(0, n_s, step)])}" fill="none" stroke="{SLATE}" stroke-width="2" stroke-dasharray="6 4"/>')
    lines.append(f'  <path d="{_polyline(xs, [yw(w_v2_f["total_kj"][i]) for i in range(0, n_s, step)])}" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
    lines.append(f'  <path d="{_polyline(xs, [yw(w_v2_u["total_kj"][i]) for i in range(0, n_s, step)])}" fill="none" stroke="{CRIMSON}" stroke-width="2.4"/>')
    lines.append(f'  <line x1="{pl}" y1="{wt_bot}" x2="{pr}" y2="{wt_bot}" stroke="{INK}" stroke-width="1"/>')
    lines.append(f'  <line x1="{pl}" y1="{wt_top}" x2="{pl}" y2="{wt_bot}" stroke="{INK}" stroke-width="1"/>')
    lines.append(f'  <text x="38" y="{(wt_top+wt_bot)/2:.1f}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="10.5" transform="rotate(-90 38 {(wt_top+wt_bot)/2:.1f})">W′ bal (kJ)</text>')

    lines.append(f'  <g font-family="{SANS}" font-size="10.5">')
    lines.append(f'    <line x1="76" y1="458" x2="100" y2="458" stroke="{SLATE}" stroke-width="2" stroke-dasharray="5 3"/><text x="106" y="462" fill="{INK}">Paper 1 v1 (CP → {cp_v1[-1]:.1f} W · Min W′ {min(w_v1):.2f} kJ)</text>')
    lines.append(f'    <line x1="398" y1="458" x2="422" y2="458" stroke="{TEAL}" stroke-width="2.5"/><text x="428" y="462" fill="{INK}">v2 Fueled 90 g/h (CP → {d_v2_f["cp_w"][-1]:.1f} W · Min W′ {min(w_v2_f["total_kj"]):.2f} kJ)</text>')
    lines.append(f'    <line x1="704" y1="458" x2="728" y2="458" stroke="{CRIMSON}" stroke-width="2.5"/><text x="734" y="462" fill="{INK}">v2 Low 15 g/h (CP → {d_v2_u["cp_w"][-1]:.1f} W · Min W′ {min(w_v2_u["total_kj"]):.2f} kJ)</text>')
    lines.append("  </g>")

    c4_dep_v1 = sum(1 for v in w_v1[7800:8040] if v <= 0.01)
    c4_dep_f = sum(1 for v in w_v2_f["total_kj"][7800:8040] if v <= 0.01)
    c4_dep_u = sum(1 for v in w_v2_u["total_kj"][7800:8040] if v <= 0.01)

    lines.append(f'  <rect x="28" y="484" width="924" height="26" rx="8" fill="{ATP_LIGHT}" />')
    lines.append(f'  <text x="490" y="501" text-anchor="middle" fill="{ATP}" font-family="{SANS}" font-size="11.2" font-weight="700">On Climb 4 (4 min @ 345 W), v2 drops to 0 kJ for only {c4_dep_f} s when race-fueled (CP {d_v2_f["cp_w"][-1]:.0f} W) vs. cracking for {c4_dep_u} s when under-fueled (CP {d_v2_u["cp_w"][-1]:.0f} W, G={d_v2_u["glycogen_g"][-1]:.0f} g).</text>')
    lines.append("</svg>")
    _write_svg(FIGURES_DIR / "fig12-v1-vs-v2-road-race.svg", lines)

    return {
        "total_work_kj": round(sum(power) / 1000.0, 1),
        "v1": {
            "end_cp_w": round(cp_v1[-1], 1),
            "min_w_bal_kj": round(min(w_v1), 2),
            "climb4_entry_w_kj": round(w_v1[7799], 2),
            "climb4_depleted_s": c4_dep_v1,
        },
        "v2_fueled_90gh": {
            "end_cp_w": round(d_v2_f["cp_w"][-1], 1),
            "end_glycogen_g": round(d_v2_f["glycogen_g"][-1], 1),
            "min_w_bal_kj": round(min(w_v2_f["total_kj"]), 2),
            "climb4_entry_w_kj": round(w_v2_f["total_kj"][7799], 2),
            "climb4_depleted_s": c4_dep_f,
        },
        "v2_low_15gh": {
            "end_cp_w": round(d_v2_u["cp_w"][-1], 1),
            "end_glycogen_g": round(d_v2_u["glycogen_g"][-1], 1),
            "min_w_bal_kj": round(min(w_v2_u["total_kj"]), 2),
            "climb4_entry_w_kj": round(w_v2_u["total_kj"][7799], 2),
            "climb4_depleted_s": c4_dep_u,
        },
    }


def main() -> None:
    summary = {
        "study_1_two_compartment": run_study_1(),
        "study_2_dual_durability": run_study_2(),
        "study_3_bayesian_calibration": run_study_3(),
        "study_4_ve_domains_and_load": run_study_4(),
        "study_5_mmp_observability": run_study_5(),
        "benchmark_sensitivity": run_benchmark_sensitivity(),
        "benchmark_archetypes": run_benchmark_archetypes(),
        "benchmark_road_race": run_benchmark_road_race(),
    }

    # Basic self-checks ensuring physiological invariants hold across every study.
    s1 = summary["study_1_two_compartment"]
    assert s1["sprint5_end_2c_kj"] > s1["sprint5_end_skiba_kj"]
    assert s1["rec_60s_dep25_2c_pct"] > s1["rec_60s_dep75_2c_pct"]
    assert s1["bout1_rec_hi_kj"] > s1["bout2_rec_hi_kj"]
    assert s1["bout1_rec_hi_kj"] > s1["bout1_rec_lo_kj"]

    s2 = summary["study_2_dual_durability"]
    assert s2["fueled_steady"]["end_cp_w"] > s2["fueled_attacks"]["end_cp_w"] > s2["fasted_steady"]["end_cp_w"]

    s4 = summary["study_4_ve_domains_and_load"]
    assert s4["dynamic_heavy_min"] > 60.0 and s4["static_heavy_min"] == 0.0

    s5 = summary["study_5_mmp_observability"]
    assert 40.0 <= s5["crossover_50_50_s"] <= 100.0
    assert s5["checkpoints"]["14400"]["p_fueled_w"] > s5["checkpoints"]["14400"]["p_fasted_w"] + 15.0

    ba = summary["benchmark_archetypes"]
    assert ba["Sprinter"]["crossover_50_50_s"] > ba["All-rounder"]["crossover_50_50_s"] > ba["Climber / Diesel"]["crossover_50_50_s"]

    br = summary["benchmark_road_race"]
    assert br["v2_fueled_90gh"]["end_cp_w"] > br["v2_low_15gh"]["end_cp_w"] + 10.0
    assert br["v2_low_15gh"]["climb4_depleted_s"] > br["v2_fueled_90gh"]["climb4_depleted_s"] + 10

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
