"""
analysis.py — H13–H14: Temuan, Validasi, Discussion Points (v8.1)
================================================================
Revisi v8.1:
  - Model SIS diskrit; hapus referensi sigmoid/ALPHA/GAMMA/BETA
  - Status output: "indikasi pada parameter skenario" atau "belum ditentukan"
  - M4 threshold = 0.1
  - Validasi tren data [14] ditunda (Gap G6)
  - Sub-skenario posisi sumber disertakan

Menghasilkan:
  - h13_metrics.json         : metrik M1–M4 semua skenario + sub-skenario
  - h14_discussion.txt       : poin Discussion terstruktur
  - tabel_H13_metrics.txt    : tabel ASCII siap paper
  - tabel_H14_comparison.txt : perbandingan skenario
"""

import json
import numpy as np

from src.config import RES_JSON, RES_TABLE
from src.metrics import compute_metrics, format_metrics_table


def run_analysis(sim_data: dict, verbose: bool = True) -> dict:
    """
    sim_data = {sc_id: {**propagate_sis_output, 'r0': r0, 'n_edges': int}}
    """
    metrics = {}
    for sc_id, d in sim_data.items():
        m = compute_metrics(sc_id, d, d["r0"])
        m["n_edges"] = d.get("n_edges", None)
        m["beta_used"] = d.get("beta_used")
        m["delta_used"] = d.get("delta_used")
        metrics[sc_id] = m

    beta_used, delta_used = _analysis_parameters(sim_data)

    # ── Tabel M1–M4 ──────────────────────────────────────────────────────────
    tbl = format_metrics_table(metrics)
    if verbose:
        print("\n[analysis] H13 — Metrik M1–M4\n")
        print(tbl)

    tbl_path = RES_TABLE / "tabel_H13_metrics.txt"
    tbl_path.write_text(_ascii_metrics_table(metrics, beta_used, delta_used) + "\n")

    # ── Simpan JSON ───────────────────────────────────────────────────────────
    json_out = {}
    for sc_id, m in metrics.items():
        json_out[sc_id] = {k: v for k, v in m.items()
                           if not isinstance(v, np.ndarray)}
    jpath = RES_JSON / "h13_metrics.json"
    jpath.write_text(json.dumps(json_out, indent=2, default=float))
    if verbose:
        print(f"\n  ✓ {jpath}")
        print(f"  ✓ {tbl_path}")

    # ── Discussion H14 ────────────────────────────────────────────────────────
    disc = _build_discussion(metrics, sim_data)
    dpath = RES_TABLE / "h14_discussion.txt"
    dpath.write_text(disc + "\n")
    if verbose:
        print(f"  ✓ {dpath}")
        print("\n[analysis] H14 — Poin Discussion\n")
        print(disc)

    # ── Tabel perbandingan skenario utama ─────────────────────────────────────
    main_ids = [k for k in ["S1", "S2", "S3"] if k in metrics]
    if len(main_ids) >= 3:
        comp = _comparison_table(metrics, main_ids)
        cpath = RES_TABLE / "tabel_H14_comparison.txt"
        cpath.write_text(comp + "\n")
        if verbose:
            print(f"  ✓ {cpath}")

    # ── Tabel sub-skenario ────────────────────────────────────────────────────
    sub_ids = [k for k in ["Pusat-1", "Sudut-1", "Sudut-4-seimbang", "Sudut-4-tinggi"]
               if k in metrics]
    if sub_ids:
        sub_tbl = _sub_scenario_table(metrics, sub_ids)
        spath = RES_TABLE / "tabel_sub_skenario.txt"
        spath.write_text(sub_tbl + "\n")
        if verbose:
            print(f"  ✓ {spath}")

    return metrics


def _analysis_parameters(sim_data: dict) -> tuple[float | None, float | None]:
    for sc_id in ["S1", "S2", "S3"]:
        if sc_id in sim_data:
            return sim_data[sc_id].get("beta_used"), sim_data[sc_id].get("delta_used")
    for d in sim_data.values():
        return d.get("beta_used"), d.get("delta_used")
    return None, None


def _parameter_note(beta_used: float | None, delta_used: float | None) -> str:
    if beta_used is None or delta_used is None:
        return "  M2–M4 adalah hasil simulasi eksploratif; metadata β dan δ tidak tersedia."
    return (
        "  M2–M4 adalah hasil simulasi eksploratif pada parameter "
        f"β={beta_used:g} dan δ={delta_used:g}."
    )


def _ascii_metrics_table(metrics: dict, beta_used: float | None, delta_used: float | None) -> str:
    lines = [
        "TABEL H13 — METRIK UTAMA SIMULASI BPH (v8.1 — Model SIS Diskrit)",
        "=" * 90,
        f"  {'Skenario':<22} {'M1 ρ(W)':>10} {'M2 N_it':>8} {'M3 r̄*':>10} "
        f"{'M4 A*(>0.1)':>12} {'Std':>9} {'Status':>30}",
        "-" * 90,
    ]
    for sc, m in metrics.items():
        lines.append(
            f"  {sc:<22} {m['M1']:>10.4f} {m['M2']:>8d} {m['M3']:>10.6f} "
            f"{m['M4']:>12.4f} {m['std']:>9.6f} {m['status_lokal_label']:>30}"
        )
    lines += [
        "=" * 90,
        "  CATATAN:",
        "  M1 = spectral radius ρ(W)  [8], [9]",
        "  M2 = jumlah iterasi sampai ‖r(t+1)−r(t)‖∞ < 10⁻⁶  (definisi komputasional)",
        "  M3 = rata-rata risiko steady state r̄*",
        "  M4 = proporsi petak r* > 0.1  (ambang operasional visualisasi; bukan ambang ekonomi/biologis BPH)",
        _parameter_note(beta_used, delta_used),
        "  G3 selesai secara numerik untuk parameter eksploratif ini; wajib diulang setelah G2 selesai.",
        "  Residual ekuilibrium numerik disimpan di h13_metrics.json sebagai residual_inf = ‖F(r*)−r*‖∞.",
        "  Status 'indikasi' ≠ klaim analitik/final. β dan δ belum dikalibrasi (Gap G2).",
        "  Validasi tren data [14] ditunda — menunggu model intervensi (Gap G6).",
    ]
    return "\n".join(lines)


def _comparison_table(metrics: dict, ids: list) -> str:
    s = {i: metrics[i] for i in ids}
    lines = [
        "TABEL H14 — PERBANDINGAN SKENARIO UTAMA: IMPLIKASI PRAKTIS (v8.1)",
        "=" * 75,
        f"  {'Aspek':<32} " + "  ".join(f"{i:>12}" for i in ids),
        "-" * 75,
    ]
    rows = [
        ("Topologi konektivitas",    ["E₄ von Neumann", "E₈ Moore", "E₂ d≤2 unit"]),
        ("Nilai λ (unit petak⁻¹)",  ["0.006", "0.006", "0.009"]),
        ("Jumlah sisi |E|",          [str(s[i]["n_edges"]) for i in ids]),
        ("ρ(W)",                     [f"{s[i]['M1']:.4f}" for i in ids]),
        ("Iterasi (M2)",             [str(s[i]["M2"]) for i in ids]),
        ("r̄* mean steady (M3)",      [f"{s[i]['M3']:.6f}" for i in ids]),
        ("A* petak r*>0.1 (M4)",     [f"{s[i]['M4']*100:.1f}%" for i in ids]),
        ("Status",                   [s[i]['status_lokal_label'] for i in ids]),
    ]
    for label, vals in rows:
        row = f"  {label:<32} " + "  ".join(f"{v:>12}" for v in vals)
        lines.append(row)
    lines += [
        "=" * 75,
        "",
        "  PERINGATAN INTERPRETASI:",
        "  β dan δ belum dikalibrasi (Gap G2). M2–M4 adalah hasil simulasi",
        "  eksploratif pada parameter sementara, bukan hasil final penelitian.",
        "  Perbedaan M2/M3 antarskenario tidak dapat diatribusikan hanya pada topologi",
        "  karena λ, jumlah sumber, posisi sumber, dan total risiko awal juga berbeda.",
        "  Validasi tren data [14]: ditunda — lihat Gap G6.",
    ]
    return "\n".join(lines)


def _sub_scenario_table(metrics: dict, ids: list) -> str:
    lines = [
        "TABEL SUB-SKENARIO — POSISI DAN PERSEBARAN SUMBER (v8.1)",
        "=" * 90,
        f"  {'Sub-skenario':<22} {'M1 ρ(W)':>10} {'M2 N_it':>8} "
        f"{'M3 r̄*':>10} {'M4 A*(>0.1)':>12} {'Status':>25}",
        "-" * 90,
    ]
    for sc_id in ids:
        if sc_id not in metrics:
            continue
        m = metrics[sc_id]
        lines.append(
            f"  {sc_id:<22} {m['M1']:>10.4f} {m['M2']:>8d} "
            f"{m['M3']:>10.6f} {m['M4']:>12.4f} {m['status_lokal_label']:>25}"
        )
    lines += [
        "=" * 90,
        "",
        "  Perbandingan yang valid:",
        "  Pusat-1 vs Sudut-1         → efek POSISI terisolasi (massa sama Σr=0.045)",
        "  Pusat-1 vs Sudut-4-seimbang → satu sumber terpusat vs empat sumber tersebar (massa sama; bukan isolasi murni jumlah sumber)",
        "  Sudut-4-tinggi (=S2)        → kasus tekanan tinggi (Σr=0.180)",
    ]
    return "\n".join(lines)


def _build_discussion(metrics: dict, sim_data: dict) -> str:
    main_ids = [k for k in ["S1", "S2", "S3"] if k in metrics]
    s = {i: metrics[i] for i in main_ids} if main_ids else {}

    lines = [
        "H14 — POIN DISKUSI (DRAFT DISCUSSION SECTION) — v8.1",
        "=" * 72,
        "",
        "⚠  PERINGATAN: β dan δ belum dikalibrasi (Gap G2).",
        "   Semua klaim status di bawah adalah 'indikasi numerik', BUKAN",
        "   klaim analitik. Jangan gunakan 'endemik terbukti'.",
        "",
    ]

    if s:
        lines += [
            "§ D1. Spectral Radius dan Kestabilan Lokal",
            "-" * 40,
            "Dari Teorema 3.1 [9], Jacobian di sekitar r=0 adalah J(0)=(1−δ)I+βW.",
            "Keadaan bebas serangan stabil lokal apabila ρ(J(0))<1. Pada parameter yang diuji,",
            "β·ρ(W) > δ menunjukkan adanya arah perturbasi dengan faktor pertumbuhan >1.",
            "Nilai ρ(W) per skenario:",
        ]
        for i in main_ids:
            ratio = metrics[i].get("threshold_ratio")
            ratio_str = f", β·ρ(W)/δ = {ratio:.4f}" if ratio else ""
            lines.append(f"  • {i}: ρ(W) = {metrics[i]['M1']:.4f}{ratio_str}")
        lines += [
            "Keberadaan kandidat titik tetap positif r* > 0 diperiksa melalui",
            "simulasi numerik dan residual titik tetap. Residual kecil belum",
            "membuktikan kestabilan analitik r*. Analisis kestabilan r* memerlukan",
            "evaluasi Jacobian di sekitar r* atau uji perturbasi numerik khusus.",
            "",
        ]

        s1 = s.get("S1", {}); s2 = s.get("S2", {}); s3 = s.get("S3", {})
        if s1 and s2 and s3:
            lines += [
                "§ D2. Perbandingan Eksploratif Antar-Skenario Utama",
                "-" * 40,
                f"Kecepatan konvergensi: S1={s1['M2']} iter, S2={s2['M2']} iter, S3={s3['M2']} iter.",
                f"S3 (E₂ lokal, |E|={s3['n_edges']}) menggunakan λ=0.009 (sensitivitas).",
                "Perbedaan M2 dan M3 tidak dapat diatribusikan hanya pada topologi",
                "karena skenario juga berbeda dalam nilai λ, jumlah sumber, posisi",
                "sumber, dan total risiko awal. Untuk efek topologi murni, gunakan",
                "perbandingan dengan kondisi awal dan λ yang sama.",
                "Perbandingan kecepatan antar skenario tetap eksploratif karena β/δ",
                "yang digunakan belum terverifikasi sebagai hasil kalibrasi (Gap G2).",
                "",
                "§ D3. M4 — Proporsi Petak Berisiko (threshold 0.1)",
                "-" * 40,
                "M4 = proporsi petak r* > 0.1 (ambang operasional visualisasi; bukan ambang ekonomi/biologis BPH).",
                f"  • S1: {s1['M4']*100:.1f}%  • S2: {s2['M4']*100:.1f}%  • S3: {s3['M4']*100:.1f}%",
                "Ambang 0.1 berbeda dari versi lama (0.5) dan hanya digunakan",
                "sebagai ambang operasional visualisasi risiko penelitian ini.",
                "",
            ]

    lines += [
        "§ D4. Sub-skenario Posisi Sumber",
        "-" * 40,
        "Perbandingan Pusat-1 vs Sudut-1 (massa sama, topologi E₈) menghasilkan",
        "efek posisi sumber yang terisolasi. Perbandingan Pusat-1 vs",
        "Sudut-4-seimbang menguji perubahan dari satu sumber terpusat menjadi",
        "empat sumber tersebar dengan total risiko awal yang sama; perbandingan",
        "ini bukan isolasi murni efek jumlah sumber. Lihat tabel_sub_skenario.txt untuk detail.",
        "",
        "§ D5. Validasi Tren Data [14] — Ditunda",
        "-" * 40,
        "Validasi tren data [14] DITUNDA.",
        "Data [14] melaporkan tren populasi menurun → konsisten dengan skenario",
        "intervensi, bukan tanpa intervensi. Validasi dilakukan setelah",
        "skenario intervensi diimplementasikan (Gap G6).",
        "",
        "§ D6. Keterbatasan dan Gap",
        "-" * 40,
        "  • Gap G2: β dan δ belum dikalibrasi — prioritas utama sebelum final.",
        "  • Gap G3: Selesai secara numerik untuk parameter eksploratif; ulangi setelah G2 selesai.",
        "  • Gap G6: Validasi tren data [14] menunggu model intervensi.",
        "  • Grid 5×5 = 25 petak: skala lahan = 1 ha sebagai asumsi geometris eksploratif; perlu validasi lebih luas.",
        "  • Model deterministik: tidak memasukkan stokastisitas cuaca/musim.",
        "",
        "=" * 72,
    ]
    return "\n".join(lines)
