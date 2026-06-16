"""
model.py — Inti Model Propagasi Risiko BPH (v8.1)
================================================
Implementasi Model SIS Diskrit sesuai fondasi_matematis_BPH_v8.1.docx.

Persamaan (Definisi 3.1):
    r_i(t+1) = (1−δ)·r_i(t) + (1−r_i(t))·[1 − exp(−β · Σ_j W_ij·r_j(t))]

Referensi:
  [9]  Ambang eigenvalue kestabilan lokal
  [10] Prosedur probabilistik SIS + spectral radius

CATATAN (Gap G2):
  β dan δ BELUM DIKALIBRASI. Status biologis/final tidak dapat diklaim secara
  analitik. Semua output status memakai "indikasi" atau "belum ditentukan".
"""

import numpy as np
from src.config import (
    N, GRID, D_MAX_U,
    BETA_EXPLORATORY, DELTA_EXPLORATORY, EPS_TOL, MAX_ITER,
)


# ── Helper koordinat ──────────────────────────────────────────────────────────

def ij_to_k(i: int, j: int) -> int:
    """1-based (i,j) → 0-based k"""
    return (i - 1) * GRID + (j - 1)


def k_to_ij(k: int) -> tuple[int, int]:
    """0-based k → 1-based (i,j)"""
    return (k // GRID + 1, k % GRID + 1)


def dist_petak(k: int, l: int) -> float:
    """Jarak Euclidean antara simpul k dan l (satuan: unit petak)"""
    i1, j1 = k_to_ij(k)
    i2, j2 = k_to_ij(l)
    return float(np.sqrt((i1 - i2) ** 2 + (j1 - j2) ** 2))


# ── Konstruksi W ──────────────────────────────────────────────────────────────

def build_W(topology: str, lam: float) -> np.ndarray:
    """
    Bangun matriks bobot W (N×N), simetrik, diagonal nol, non-negatif.

    Kernel eksponensial (Definisi 2.1 v8.1):
        W_{kl} = exp(-λ · d(k,l))   jika (k,l) ∈ E
                 0                   lainnya

    Parameters
    ----------
    topology : 'E4' | 'E8' | 'E2'
    lam      : laju peluruhan λ (unit petak⁻¹)

    Topologi E2 menggunakan d_max = D_MAX_U = 2 unit petak (Definisi 1.2c v8.1).
    Target: |E₂| = 102, ρ(W, λ=0.009) = 8.7237.
    """
    if lam < 0:
        raise ValueError("lambda harus >= 0")

    W = np.zeros((N, N))
    for k in range(N):
        i1, j1 = k_to_ij(k)
        for l in range(N):
            if k == l:
                continue
            i2, j2 = k_to_ij(l)
            di, dj = abs(i1 - i2), abs(j1 - j2)
            d = dist_petak(k, l)

            if topology == "E4":
                connected = (di + dj == 1)
            elif topology == "E8":
                connected = (max(di, dj) == 1)
            elif topology == "E2":
                # d_max = 2 unit petak (KOREKSI dari v5/v6 yang pakai 325 unit)
                connected = (0 < d <= D_MAX_U)
            else:
                raise ValueError(f"Topologi tidak dikenal: {topology}")

            if connected:
                W[k, l] = np.exp(-lam * d)

    return W


def validate_W(W: np.ndarray) -> dict:
    """Verifikasi properti matematis W."""
    return {
        "symmetric":  bool(np.allclose(W, W.T)),
        "diag_zero":  bool(np.allclose(np.diag(W), 0)),
        "nonneg":     bool((W >= 0).all()),
        "n_edges":    int((W > 0).sum() // 2),
    }


# ── Spectral radius ───────────────────────────────────────────────────────────

def spectral_radius(M: np.ndarray) -> float:
    """
    ρ(M) = max |λᵢ(M)|
    Menggunakan eigvalsh untuk matriks simetrik (lebih stabil & cepat).
    """
    eigs = np.linalg.eigvalsh(M)
    return float(np.max(np.abs(eigs)))


# ── Model SIS Diskrit ─────────────────────────────────────────────────────────

def propagate_sis(
    W: np.ndarray,
    r0: np.ndarray,
    beta: float,
    delta: float,
    max_iter: int = MAX_ITER,
    tol: float = EPS_TOL,
) -> dict:
    """
    Iterasi Model SIS Diskrit (Definisi 3.1 fondasi v8.1):

        r_i(t+1) = (1−δ)·r_i(t) + (1−r_i(t))·[1 − exp(−β · Σ_j W_ij·r_j(t))]

    Sifat kunci:
      - r(t) = 0  ⇒  r(t+1) = 0  (keadaan bebas serangan terjamin)
      - r_i ∈ [0, 1] terjaga secara natural

    Konvergensi: ‖r(t+1) − r(t)‖∞ < tol

    Kestabilan lokal (Teorema 3.1; [9]):
      J(0) = (1−δ)I + βW
      r=0 stabil lokal apabila ρ(J(0)) < 1.
      Pada skenario yang diuji, β·ρ(W) > δ menunjukkan adanya arah
      perturbasi dengan faktor pertumbuhan >1, sehingga r=0 tidak stabil lokal.
      Status r* > 0 diperiksa numerik (Proposisi 3.1 v8.1).

    Returns
    -------
    dict dengan:
        r_steady      : vektor steady-state r* ∈ [0,1]^N
        r_history     : array (T+1, N) semua iterasi
        deltas        : array (T,) norma L∞ per iterasi
        n_iter        : jumlah iterasi sampai konvergen
        converged     : bool
        r_max_steady  : max(r*)
        r_mean_steady : mean(r*)
        rho_W         : ρ(W)
        threshold_ratio : β·ρ(W) / δ  (>1 → r=0 tidak stabil lokal)
        status_lokal  : string deskripsi status kestabilan lokal
    """
    if beta < 0:
        raise ValueError("beta harus >= 0")
    if not (0 < delta <= 1):
        raise ValueError("delta harus berada pada rentang (0, 1]")

    r = r0.copy().astype(float)
    if np.any((r < 0) | (r > 1)):
        raise ValueError("setiap nilai r0 harus berada pada rentang [0, 1]")

    history = [r.copy()]
    deltas  = []
    rho = spectral_radius(W)

    for _ in range(max_iter):
        force = beta * (W @ r)                          # tekanan infeksi
        r_new = (1 - delta) * r + (1 - r) * (1 - np.exp(-force))
        # Jaga batas [0, 1] secara eksplisit (seharusnya terjaga natural)
        r_new = np.clip(r_new, 0.0, 1.0)
        delta_norm = float(np.max(np.abs(r_new - r)))
        deltas.append(delta_norm)
        r = r_new
        history.append(r.copy())
        if delta_norm < tol:
            break

    # Threshold ratio: β·ρ(W) / δ
    # >1 → r=0 tidak stabil lokal; tapi keberadaan r* > 0 perlu verifikasi numerik
    threshold_ratio = (beta * rho / delta) if (delta and delta > 0) else None

    if threshold_ratio > 1:
        status_lokal = (
            f"indikasi pada parameter skenario "
            f"(β·ρ(W)/δ = {threshold_ratio:.4f} > 1; r=0 tidak stabil lokal)"
        )
    else:
        status_lokal = (
            f"r=0 stabil lokal "
            f"(β·ρ(W)/δ = {threshold_ratio:.4f} ≤ 1)"
        )

    force_star = beta * (W @ r)
    F_r = (1 - delta) * r + (1 - r) * (1 - np.exp(-force_star))
    residual_inf = float(np.max(np.abs(F_r - r)))

    return {
        "r_steady"      : r.copy(),
        "r_history"     : np.array(history),
        "deltas"        : np.array(deltas),
        "n_iter"        : len(deltas),
        "converged"     : bool(deltas[-1] < tol) if deltas else False,
        "r_max_steady"  : float(r.max()),
        "r_mean_steady" : float(r.mean()),
        "rho_W"         : rho,
        "threshold_ratio": threshold_ratio,
        "status_lokal"  : status_lokal,
        "residual_inf"  : residual_inf,
    }


# ── Alias publik (backward compat untuk visualize.py) ────────────────────────

def propagate(
    W: np.ndarray,
    r0: np.ndarray,
    beta: float = BETA_EXPLORATORY,
    delta: float = DELTA_EXPLORATORY,
    max_iter: int = MAX_ITER,
    tol: float = EPS_TOL,
    **_ignored,
) -> dict:
    """
    Wrapper publik — memanggil propagate_sis.
    Nilai default beta/delta adalah placeholder eksploratif (Gap G2 belum selesai).
    """
    return propagate_sis(W, r0, beta=beta, delta=delta,
                         max_iter=max_iter, tol=tol)


def make_r0(sources: dict) -> np.ndarray:
    """
    Bangun vektor kondisi awal r(0).
    sources = {k_0based: nilai_r0, ...}
    """
    r = np.zeros(N)
    for k, v in sources.items():
        if not (0 <= float(v) <= 1):
            raise ValueError("setiap nilai r0 harus berada pada rentang [0, 1]")
        r[int(k)] = float(v)
    return r
