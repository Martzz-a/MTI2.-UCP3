"""
config.py — Parameter Resmi BPH Risk Propagation (v8.1)
=======================================================
SATU TEMPAT untuk semua konstanta. Tidak ada duplikasi di modul lain.
Semua nilai berdasarkan fondasi_matematis_BPH_v8.1.docx.

Revisi v8.1:
  - Model SIS diskrit menggantikan sigmoid lama
  - Hapus ALPHA, GAMMA, BETA (sigmoid); ganti BETA_SIS dan DELTA_SIS
  - D_MAX_U = 2 unit petak (bukan 325); |E₂| = 102, ρ(W) = 8.7237
  - λ = 0.006 untuk S1/S2, λ = 0.009 untuk S3
  - BETA_EXPLORATORY dan DELTA_EXPLORATORY adalah parameter sementara (Gap G2)
"""

from pathlib import Path

# ── Direktori ────────────────────────────────────────────────────────────────
ROOT       = Path(__file__).resolve().parent.parent
DATA_RAW   = ROOT / "data" / "raw"
DATA_EXTERNAL = ROOT / "data" / "external"
DATA_PROC  = ROOT / "data" / "processed"
RES_FIG    = ROOT / "results" / "figures"
RES_TABLE  = ROOT / "results" / "tables"
RES_JSON   = ROOT / "results" / "json"

for d in [DATA_RAW, DATA_EXTERNAL, DATA_PROC, RES_FIG, RES_TABLE, RES_JSON]:
    d.mkdir(parents=True, exist_ok=True)

# ── Grid ──────────────────────────────────────────────────────────────────────
GRID     = 5          # 5×5 petak sawah
N        = GRID * GRID  # = 25 simpul
DX_KM    = 0.02       # ukuran petak (km)

# ── Parameter model SIS diskrit (v8.1) ───────────────────────────────────────
# Definisi 3.1 fondasi v8.1:
#   r_i(t+1) = (1−δ)·r_i(t) + (1−r_i(t))·[1 − exp(−β · Σ_j W_ij·r_j(t))]
#
# β = laju transmisi per sisi per iterasi  [BELUM DIKALIBRASI — Gap G2]
# δ = laju pemulihan per iterasi           [BELUM DIKALIBRASI — Gap G2]
#
# CATATAN: Nilai di bawah adalah placeholder eksploratif.
# Status biologis/final TIDAK dapat diklaim secara analitik sampai G2 selesai.
BETA_EXPLORATORY  = 0.3  # sementara — wajib dikalibrasi (Gap G2)
DELTA_EXPLORATORY = 0.1  # sementara — wajib dikalibrasi (Gap G2)
BETA_SIS  = None         # nilai terkalibrasi resmi belum tersedia (Gap G2)
DELTA_SIS = None         # nilai terkalibrasi resmi belum tersedia (Gap G2)

# Threshold kestabilan lokal (Teorema 3.1):
#   J(0) = (1−δ)I + βW
#   r=0 stabil lokal apabila ρ(J(0)) < 1.
#   Untuk skenario yang diuji, β·ρ(W) > δ menunjukkan adanya arah perturbasi
#   dengan faktor pertumbuhan >1, sehingga r=0 tidak stabil lokal.
# Nilai numerik THRESH tidak dapat dihitung sampai β dan δ dikalibrasi.
THRESH    = None   # belum dapat dihitung — Gap G2

# ── Parameter λ dispersal (v8.1) ─────────────────────────────────────────────
# λₙ dalam satuan unit petak⁻¹ (1 unit petak = 20 m = 0.02 km)
# Nilai λ merupakan parameter eksploratif untuk analisis sensitivitas.
# Studi spasial BPH [11] mendukung relevansi konektivitas spasial,
# tetapi tidak menyediakan estimasi kernel jarak untuk grid 20 m.
LAM_S1   = 0.006      # λₙ S1 & S2
LAM_S2   = 0.006      # sama dengan S1
LAM_S3   = 0.009      # λₙ S3 (sensitivitas)

# ── Topologi S3: d_max = 2 unit petak (Definisi 1.2c v8.1) ───────────────────
# KOREKSI dari v5/v6: d_max bukan 6.5 km / 325 unit petak.
# d_max = 2 unit petak → |E₂| = 102, ρ(W,λ=0.009) = 8.7237
D_MAX_U  = 2.0        # unit petak (E₂ lokal, eksploratif)

# ── Numerik ───────────────────────────────────────────────────────────────────
EPS_TOL  = 1e-6       # toleransi konvergensi L∞
MAX_ITER = 500        # iterasi maksimum (lebih besar untuk SIS)

# ── Topologi ──────────────────────────────────────────────────────────────────
TOPO_NAMES = {
    "E4": "von Neumann (4-connected)",
    "E8": "Moore (8-connected)",
    "E2": "Jarak-tertimbang lokal d≤2 (E₂)",
}

# ── Warna per skenario (konsisten di semua gambar) ────────────────────────────
SC_COLOR = {
    "S1":              "#3C3489",
    "S2":              "#085041",
    "S3":              "#633806",
    "Pusat-1":         "#1a6fa8",
    "Sudut-1":         "#b5390d",
    "Sudut-4-seimbang":"#2e8b57",
    "Sudut-4-tinggi":  "#8b0057",
}
SC_LIGHT = {
    "S1": "#EEEDFE",
    "S2": "#E1F5EE",
    "S3": "#FAEEDA",
}
SC_LABEL = {
    "S1":              "S1 — E₄, sumber tengah (von Neumann)",
    "S2":              "S2 — E₈, 4 sudut homogen (Moore)",
    "S3":              "S3 — E₂ lokal d≤2, 5 titik (eksploratif)",
    "Pusat-1":         "Pusat-1 — E₈, 1 sumber tengah",
    "Sudut-1":         "Sudut-1 — E₈, 1 sumber sudut kiri atas",
    "Sudut-4-seimbang":"Sudut-4-seimbang — E₈, 4 sudut Σr(0)=0.045",
    "Sudut-4-tinggi":  "Sudut-4-tinggi (=S2) — E₈, 4 sudut r₀=0.045",
}

CMAP_RISK = "YlOrRd"
