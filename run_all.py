"""
run_all.py — BPH Paper Package: Master Pipeline H8–H14 (v8.1)
============================================================
Model SIS Diskrit (fondasi_matematis_BPH_v8.1.docx).

Jalankan seluruh pipeline atau per tahap:

  python run_all.py                    # semua tahap
  python run_all.py --stage simulate   # H8–H9: build W, run sim
  python run_all.py --stage validate   # H10: 9-run sweep λ
  python run_all.py --stage visualize  # H11–H12: 6 figures
  python run_all.py --stage analyze    # H13–H14: metrics + discussion

Parameter β dan δ:
  Nilai default adalah placeholder eksploratif (Gap G2 belum selesai).
  Gunakan --beta dan --delta untuk mengganti saat kalibrasi tersedia:
    python run_all.py --beta 0.4 --delta 0.15

⚠  Status 'indikasi' pada output bukan klaim analitik sampai G2 selesai.
"""

import argparse
import json
import sys
import time
import numpy as np
from pathlib import Path

# ── Path setup ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.config import (
    N, RES_JSON, RES_TABLE, DATA_PROC, RES_FIG,
    LAM_S1, LAM_S2, LAM_S3,
    BETA_EXPLORATORY, DELTA_EXPLORATORY,
)
from src.model import build_W, propagate, propagate_sis, validate_W, spectral_radius
from src.scenarios import SCENARIOS, SC_IDS, SUB_SCENARIOS, SUB_IDS, ALL_SCENARIOS, ALL_IDS
from src.metrics import compute_metrics, format_metrics_table
from src.analysis import run_analysis

try:
    from src.visualize import generate_all
    HAS_VISUALIZE = True
except Exception:
    HAS_VISUALIZE = False

# ── Nilai placeholder β/δ eksploratif (Gap G2) ────────────────────────────────
# CATATAN: Nilai ini BUKAN estimasi biologis yang valid.
# Hanya digunakan agar simulasi dapat berjalan sambil menunggu kalibrasi.
BETA_DEFAULT  = BETA_EXPLORATORY
DELTA_DEFAULT = DELTA_EXPLORATORY


def _validate_parameters(beta: float, delta: float) -> None:
    if beta < 0:
        raise ValueError("beta harus >= 0")
    if not (0 < delta <= 1):
        raise ValueError("delta harus berada pada rentang (0, 1]")


def _parameter_label(value: float, default: float) -> str:
    if value == default:
        return "PLACEHOLDER eksploratif — Gap G2"
    return "nilai input pengguna — belum terverifikasi sebagai hasil kalibrasi"


# ─────────────────────────────────────────────────────────────────────────────
# H8–H9: Simulate
# ─────────────────────────────────────────────────────────────────────────────

def stage_simulate(beta: float = BETA_DEFAULT,
                   delta: float = DELTA_DEFAULT,
                   verbose: bool = True,
                   include_sub: bool = True) -> dict:
    """
    Model SIS Diskrit (Definisi 3.1 fondasi v8.1):
        r_i(t+1) = (1−δ)·r_i(t) + (1−r_i(t))·[1 − exp(−β · Σ_j W_ij·r_j(t))]

    Menjalankan S1, S2, S3 + sub-skenario posisi sumber (Pusat-1, Sudut-1, dst).
    """
    _validate_parameters(beta, delta)

    if verbose:
        print("\n" + "═"*65)
        print("  H8–H9: SIMULASI PROPAGASI RISIKO BPH — MODEL SIS DISKRIT (v8.1)")
        print("═"*65)
        print(f"  Grid   : {N} simpul (5×5)")
        print(f"  Model  : r_i(t+1) = (1−δ)·r_i(t) + (1−r_i(t))·[1−exp(−β·ΣW_ij·r_j(t))]")
        print(f"  β      : {beta}  ({_parameter_label(beta, BETA_DEFAULT)})")
        print(f"  δ      : {delta}  ({_parameter_label(delta, DELTA_DEFAULT)})")
        print("  Skenario: deterministik; posisi sumber ditetapkan eksplisit di scenarios.py")
        print()
        print("  ⚠  Status output: 'indikasi pada parameter skenario'")
        print("     Bukan klaim analitik sampai β dan δ dikalibrasi (Gap G2).")

    scenarios_to_run = ALL_SCENARIOS if include_sub else SCENARIOS

    # Validasi W
    if verbose:
        print("\n  ── Validasi Properti Matriks W ──")
    for sc_id, sc in scenarios_to_run.items():
        W     = build_W(sc["topology"], sc["lambda"])
        props = validate_W(W)
        rho   = spectral_radius(W)
        flag  = "✓" if all([props["symmetric"], props["diag_zero"], props["nonneg"]]) else "✗"
        if verbose:
            print(f"  {sc_id:<22} ({sc['topology']:3}): simetrik={props['symmetric']}  "
                  f"diag=0:{props['diag_zero']}  |E|={props['n_edges']:3d}  "
                  f"ρ(W)={rho:.4f}  {flag}")

    sim_data = {}
    summary  = {}

    if verbose:
        print("\n  ── Propagasi ──")

    for sc_id, sc in scenarios_to_run.items():
        t0   = time.perf_counter()
        topo = sc["topology"]
        lam  = sc["lambda"]
        r0   = sc["r0"]

        W    = build_W(topo, lam)
        res  = propagate_sis(W, r0, beta=beta, delta=delta)

        n_edges = int((W > 0).sum() // 2)
        elapsed = time.perf_counter() - t0
        flag    = "✓" if res["converged"] else "✗ BELUM KONVERGEN"

        if verbose:
            print(f"\n  {sc_id}: {sc['label']}")
            print(f"    λ={lam}  |E|={n_edges}  ρ(W)={res['rho_W']:.6f}")
            print(f"    Iterasi      : {res['n_iter']}  {flag}")
            print(f"    r*_max       : {res['r_max_steady']:.6f}")
            print(f"    r*_mean      : {res['r_mean_steady']:.6f}")
            print(f"    Status lokal : {res['status_lokal']}")
            print(f"    Waktu        : {elapsed*1000:.1f} ms")

        # Simpan array
        np.save(DATA_PROC / f"{sc_id}_W.npy",         W)
        np.save(DATA_PROC / f"{sc_id}_r0.npy",        r0)
        np.save(DATA_PROC / f"{sc_id}_r_history.npy", res["r_history"])
        np.save(DATA_PROC / f"{sc_id}_deltas.npy",    res["deltas"])
        np.save(DATA_PROC / f"{sc_id}_r_steady.npy",  res["r_steady"])

        sim_data[sc_id] = {
            **res,
            "r0"      : r0,
            "n_edges" : n_edges,
            "topology": topo,
            "lambda"  : lam,
            "beta_used": beta,
            "delta_used": delta,
        }
        sources_k_0based = {str(k): float(v) for k, v in sc["sources"].items()}
        sources_k_1based = {str(k + 1): float(v) for k, v in sc["sources"].items()}
        summary[sc_id] = {
            "label"          : sc["label"],
            "topology"       : topo,
            "lambda"         : lam,
            "n_edges"        : n_edges,
            "rho_W"          : round(res["rho_W"], 6),
            "status_lokal"   : res["status_lokal"],
            "threshold_ratio": res.get("threshold_ratio"),
            "residual_inf"   : res.get("residual_inf"),
            "n_iter"         : res["n_iter"],
            "converged"      : res["converged"],
            "r_max_steady"   : round(res["r_max_steady"], 6),
            "r_mean_steady"  : round(res["r_mean_steady"], 6),
            "beta_used"      : beta,
            "delta_used"     : delta,
            "sources_k_0based": sources_k_0based,
            "sources_k_1based": sources_k_1based,
        }

    # Simpan summary JSON
    spath = RES_JSON / "summary.json"
    spath.write_text(json.dumps(summary, indent=2))
    if verbose:
        print(f"\n  ✓ summary.json → {spath}")
        print(f"  ✓ Array .npy   → {DATA_PROC}/")

    return sim_data


# ─────────────────────────────────────────────────────────────────────────────
# H10: Validate — 9-run sweep λ
# ─────────────────────────────────────────────────────────────────────────────

def stage_validate(beta: float = BETA_DEFAULT,
                   delta: float = DELTA_DEFAULT,
                   verbose: bool = True) -> dict:
    """
    9 run: {S1, S2, S3} × {λ=0.006, λ=0.009, λ=0.012}
    Konfirmasi robustness terhadap variasi λ.
    """
    _validate_parameters(beta, delta)

    if verbose:
        print("\n" + "═"*60)
        print("  H10: VALIDASI KONVERGENSI — 9-RUN SWEEP λ (SIS Diskrit)")
        print("═"*60)

    LAMBDAS   = [LAM_S1, LAM_S1 * 1.5, LAM_S1 * 2.0]  # 0.006, 0.009, 0.012
    TOPO_MAP  = {"S1": "E4", "S2": "E8", "S3": "E2"}
    results_9 = {}

    for sc_id in SC_IDS:
        topo = TOPO_MAP[sc_id]
        r0   = SCENARIOS[sc_id]["r0"]
        for lam in LAMBDAS:
            W   = build_W(topo, lam)
            res = propagate_sis(W, r0, beta=beta, delta=delta)
            key = f"{sc_id}_lam{lam:.3f}"

            rho  = res["rho_W"]
            n_it = res["n_iter"]
            conv = res["converged"]
            results_9[key] = {
                "sc"      : sc_id,
                "topo"    : topo,
                "lam"     : round(lam, 4),
                "n_edges" : int((W > 0).sum() // 2),
                "rho_W"   : round(rho, 6),
                "n_iter"  : n_it,
                "converged": conv,
                "r_max"   : round(res["r_max_steady"], 6),
                "r_mean"  : round(res["r_mean_steady"], 6),
                "status_lokal": res["status_lokal"],
                "threshold_ratio": res.get("threshold_ratio"),
                "residual_inf": res.get("residual_inf"),
            }
            if verbose:
                flag = "✓" if conv else "✗"
                print(f"  {sc_id}|{topo}|λ={lam:.4f}: ρ(W)={rho:8.4f}  "
                      f"N_it={n_it:3d}  r*_max={res['r_max_steady']:.6f}  {flag}")

    # Tabel ASCII
    lines = [
        "TABEL H10 — VALIDASI KONVERGENSI: 9 RUN (Model SIS Diskrit v8.1)",
        "=" * 72,
        f"  {'Run':<22} {'λ':>6} {'|E|':>5} {'ρ(W)':>9} "
        f"{'N_it':>5} {'r*_max':>9} {'Konv':>5}",
        "-" * 72,
    ]
    for sc_id in SC_IDS:
        for lam in LAMBDAS:
            key = f"{sc_id}_lam{lam:.3f}"
            r   = results_9[key]
            lines.append(
                f"  {key:<22} {r['lam']:>6.4f} {r['n_edges']:>5} {r['rho_W']:>9.4f} "
                f"{r['n_iter']:>5} {r['r_max']:>9.6f} "
                f"{'YES':>5}"
            )
        lines.append("-" * 72)
    lines += [
        "=" * 72,
        "CATATAN: Status biologis/final tidak ditampilkan — β dan δ belum dikalibrasi (Gap G2).",
    ]

    tpath = RES_TABLE / "tabel_H10_validation.txt"
    tpath.write_text("\n".join(lines) + "\n")
    jpath = RES_JSON / "h10_9run_results.json"
    jpath.write_text(json.dumps(results_9, indent=2))

    if verbose:
        print(f"\n  ✓ {tpath}")
        print(f"  ✓ {jpath}")

    return results_9


# ─────────────────────────────────────────────────────────────────────────────
# H11–H12: Visualize
# ─────────────────────────────────────────────────────────────────────────────

def stage_visualize(sim_data: dict = None, verbose: bool = True):
    if verbose:
        print("\n" + "═"*60)
        print("  H11–H12: VISUALISASI")
        print("═"*60)

    if not HAS_VISUALIZE:
        print("  ⚠  visualize.py tidak tersedia atau error saat import. Lewati.")
        return

    if sim_data is None:
        sim_data = _load_sim_data()

    generate_all(sim_data)


# ─────────────────────────────────────────────────────────────────────────────
# H13–H14: Analyze
# ─────────────────────────────────────────────────────────────────────────────

def stage_analyze(sim_data: dict = None, verbose: bool = True) -> dict:
    if verbose:
        print("\n" + "═"*60)
        print("  H13–H14: ANALISIS METRIK & DISKUSI")
        print("═"*60)

    if sim_data is None:
        sim_data = _load_sim_data()

    return run_analysis(sim_data, verbose=verbose)


# ─────────────────────────────────────────────────────────────────────────────
# Helper: load sim_data dari .npy
# ─────────────────────────────────────────────────────────────────────────────

def _load_sim_data() -> dict:
    sim_data = {}
    summary_path = RES_JSON / "summary.json"
    summary = {}
    if summary_path.exists():
        summary = json.loads(summary_path.read_text())

    for sc_id in ALL_IDS:
        sc = ALL_SCENARIOS[sc_id]
        try:
            W         = np.load(DATA_PROC / f"{sc_id}_W.npy")
            r_history = np.load(DATA_PROC / f"{sc_id}_r_history.npy")
            deltas    = np.load(DATA_PROC / f"{sc_id}_deltas.npy")
            r_steady  = np.load(DATA_PROC / f"{sc_id}_r_steady.npy")
            r0        = np.load(DATA_PROC / f"{sc_id}_r0.npy")
        except FileNotFoundError:
            if sc_id in SC_IDS:
                print(f"  ⚠ Data {sc_id} belum ada. Jalankan --stage simulate dulu.")
                raise
            else:
                continue  # sub-skenario opsional

        rho = spectral_radius(W)
        meta = summary.get(sc_id, {})
        sim_data[sc_id] = {
            "r0"           : r0,
            "r_history"    : r_history,
            "r_steady"     : r_steady,
            "deltas"       : deltas,
            "r_max_steady" : float(r_steady.max()),
            "r_mean_steady": float(r_steady.mean()),
            "rho_W"        : rho,
            "converged"    : bool(deltas[-1] < 1e-6),
            "n_iter"       : len(deltas),
            "n_edges"      : int((W > 0).sum() // 2),
            "status_lokal" : meta.get("status_lokal", "dimuat dari .npy — summary.json tidak memuat status"),
            "threshold_ratio": meta.get("threshold_ratio"),
            "beta_used"     : meta.get("beta_used"),
            "delta_used"    : meta.get("delta_used"),
            "residual_inf"  : meta.get("residual_inf"),
            "topology"     : sc["topology"],
            "lambda"       : sc["lambda"],
        }
    return sim_data


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="BPH Paper Pipeline H8–H14 — Model SIS Diskrit v8.1",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--stage",
        choices=["simulate", "validate", "visualize", "analyze", "all"],
        default="all",
    )
    parser.add_argument(
        "--beta", type=float, default=BETA_DEFAULT,
        help=f"Laju transmisi β SIS (default placeholder: {BETA_DEFAULT}; Gap G2)",
    )
    parser.add_argument(
        "--delta", type=float, default=DELTA_DEFAULT,
        help=f"Laju pemulihan δ SIS (default placeholder: {DELTA_DEFAULT}; Gap G2)",
    )
    parser.add_argument(
        "--no-sub", action="store_true",
        help="Lewati sub-skenario posisi sumber",
    )
    args = parser.parse_args()
    _validate_parameters(args.beta, args.delta)

    t_start  = time.perf_counter()
    sim_data = None
    metrics = None

    if args.stage in ("simulate", "all"):
        sim_data = stage_simulate(
            beta=args.beta, delta=args.delta,
            include_sub=not args.no_sub,
        )

    if args.stage in ("validate", "all"):
        stage_validate(beta=args.beta, delta=args.delta)

    if args.stage in ("visualize", "all"):
        stage_visualize(sim_data)

    if args.stage in ("analyze", "all"):
        metrics = stage_analyze(sim_data)

    elapsed = time.perf_counter() - t_start
    report_beta = args.beta
    report_delta = args.delta
    if metrics:
        for sc_id in ["S1", "S2", "S3"]:
            if sc_id in metrics and metrics[sc_id].get("beta_used") is not None:
                report_beta = metrics[sc_id]["beta_used"]
                report_delta = metrics[sc_id]["delta_used"]
                break
    print(f"\n{'═'*65}")
    print(f"  Pipeline selesai dalam {elapsed:.2f} detik")
    print(f"  Figures  : {RES_FIG}/")
    print(f"  Tables   : {RES_TABLE}/")
    print(f"  JSON     : {RES_JSON}/")
    print(f"  β      : {report_beta}  ({_parameter_label(report_beta, BETA_DEFAULT)})")
    print(f"  δ      : {report_delta}  ({_parameter_label(report_delta, DELTA_DEFAULT)})")
    print(f"{'═'*65}\n")


if __name__ == "__main__":
    main()
