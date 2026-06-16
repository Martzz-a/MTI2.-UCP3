"""
metrics.py — Hitung Metrik M1–M4 (v8.1)
======================================
M1 : ρ(W)    — spectral radius [8], [9]
M2 : N_iter  — kecepatan konvergensi numerik (definisi komputasional peneliti)
M3 : r̄*      — rata-rata risiko steady state (kontribusi model)
M4 : A*      — proporsi petak r* > 0.1 (REVISI v8.1: dari 0.5 → 0.1)
               Petak dengan skor risiko >0,1 dikategorikan sebagai berisiko
               menurut ambang operasional visualisasi penelitian ini; bukan
               ambang ekonomi atau biologis BPH.
               Keputusan peneliti — dinyatakan eksplisit di Methods.

Revisi v8.1:
  - M4 threshold: r* > 0.1 (bukan 0.5) — sesuai Bab 5 fondasi v8.1
  - Validasi tren data [14] DIHAPUS — dilakukan nanti dengan skenario intervensi
  - Status output: "belum ditentukan" atau "indikasi pada parameter skenario"
    (BUKAN klaim kondisi endemik/final) sampai β dan δ dikalibrasi

Catatan Gap G2:
  Metrik M2–M4 memerlukan β dan δ yang telah dikalibrasi untuk interpretasi
  penuh. Nilai numerik saat ini bersifat eksploratif.
"""

import numpy as np
from src.config import THRESH


def compute_metrics(sc_id: str, res: dict, r0: np.ndarray) -> dict:
    """
    Parameters
    ----------
    sc_id : ID skenario
    res   : output dari model.propagate() / propagate_sis()
    r0    : vektor kondisi awal

    Returns
    -------
    dict metrik M1–M4 + status indikasi
    """
    r_star = res["r_steady"]
    n      = len(r_star)

    # M1: spectral radius ρ(W)
    M1 = res["rho_W"]

    # M2: kecepatan konvergensi (jumlah iterasi) — definisi komputasional
    M2 = res["n_iter"]

    # M3: rata-rata risiko steady state
    M3 = float(np.mean(r_star))

    # M4: proporsi petak r* > 0.1  (REVISI v8.1 — bukan 0.5)
    # Ambang 0.1 = ambang operasional visualisasi; bukan ambang ekonomi/biologis.
    M4 = float(np.sum(r_star > 0.1) / n)

    # Status kestabilan lokal dari model
    # Gunakan threshold_ratio jika tersedia; jika tidak, "belum ditentukan"
    threshold_ratio = res.get("threshold_ratio", None)
    status_lokal    = res.get("status_lokal", "belum ditentukan")

    # CATATAN: Jangan cetak klaim kondisi endemik/final.
    # Gunakan "indikasi pada parameter skenario" atau "belum ditentukan"
    # sampai β dan δ dikalibrasi (Gap G2).
    if threshold_ratio is None:
        status_lokal_label = "belum ditentukan"
    elif threshold_ratio > 1:
        status_lokal_label = "indikasi pada parameter skenario"
    else:
        status_lokal_label = "indikasi stabil pada parameter skenario"

    return {
        "sc"            : sc_id,
        "rho_W"         : round(M1, 6),
        "n_edges"       : res.get("n_edges", None),
        "status_lokal_label" : status_lokal_label,
        "status_lokal"  : status_lokal,
        "threshold_ratio": round(threshold_ratio, 6) if threshold_ratio is not None else None,
        "n_iter"        : M2,
        "M1"            : round(M1, 6),
        "M2"            : M2,
        "M3"            : round(M3, 6),
        "M4"            : round(M4, 6),
        "std"           : round(float(np.std(r_star)), 6),
        "residual_inf"  : round(float(res.get("residual_inf")), 12) if res.get("residual_inf") is not None else None,
        "speed"         : round(1.0 / M2, 6) if M2 > 0 else 0.0,
        # Validasi tren data [14] DITUNDA — dilakukan setelah skenario intervensi
        # tersedia dan menghasilkan pola tren menurun (Gap G6)
        "spearman_rho"  : None,
        "spearman_note" : "Ditunda — menunggu model intervensi (Gap G6)",
    }


def format_metrics_table(metrics: dict) -> str:
    """Cetak tabel ringkas metrik M1–M4 ke terminal."""
    header = (
        f"{'ID':<20} {'ρ(W)':>10} {'N_iter':>7} {'r̄*':>8} "
        f"{'A*(>0.1)':>9} {'Std':>8} {'Status':>35}"
    )
    sep = "─" * len(header)
    lines = [sep, header, sep]

    for sid, m in metrics.items():
        lines.append(
            f"{sid:<20} {m['M1']:>10.4f} {m['M2']:>7d} {m['M3']:>8.6f} "
            f"{m['M4']:>9.4f} {m['std']:>8.6f} {m['status_lokal_label']:>35}"
        )
    lines.append(sep)
    lines.append(
        "CATATAN: Status 'indikasi' bukan klaim analitik. β dan δ belum dikalibrasi (Gap G2)."
    )
    lines.append(
        "M4 threshold = 0.1: ambang operasional visualisasi, bukan ambang ekonomi/biologis BPH."
    )
    lines.append(
        "Validasi tren data [14]: ditunda — menunggu model intervensi (Gap G6)."
    )
    return "\n".join(lines)
