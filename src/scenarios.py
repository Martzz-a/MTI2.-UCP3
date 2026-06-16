"""
scenarios.py — Definisi Skenario S1, S2, S3 + Sub-skenario (v8.1)
================================================================
Revisi v8.1:
  - S2: 4 sumber sudut homogen r₀ = 0.045 (bukan 0.060/0.045/0.030/0.009)
  - S3: 5 titik sumber r₀ = 0.045 (bukan 0.028); topologi E2 (bukan Ed)
  - Tambah sub-skenario: Pusat-1, Sudut-1, Sudut-4-seimbang, Sudut-4-tinggi
  - λ = 0.006 untuk S1/S2; λ = 0.009 untuk S3

Referensi r₀:
  r₀ = 0.045 dipilih dari rentang normalisasi pada [13].
  Bukan angka yang tersedia secara eksplisit dalam artikel.
"""

from src.config import LAM_S1, LAM_S2, LAM_S3
from src.model import ij_to_k, make_r0

# ── Skenario Utama ────────────────────────────────────────────────────────────

_SOURCES = {
    # S1: satu sumber tengah, E4, λ=0.006
    # Petak pusat = simpul ke-13 dalam dokumen, tetapi disimpan sebagai
    # indeks Python k=12 karena indexing dimulai dari 0.
    "S1": {ij_to_k(3, 3): 0.045},

    # S2: 4 sumber sudut HOMOGEN r₀=0.045 (REVISI v8.1 — bukan 0.060/0.045/0.030/0.009)
    "S2": {
        ij_to_k(1, 1): 0.045,
        ij_to_k(1, 5): 0.045,
        ij_to_k(5, 1): 0.045,
        ij_to_k(5, 5): 0.045,
    },

    # S3: 5 titik sumber r₀=0.045 (REVISI v8.1 — bukan 0.028)
    "S3": {
        ij_to_k(1, 3): 0.045,
        ij_to_k(2, 2): 0.045,
        ij_to_k(3, 3): 0.045,
        ij_to_k(4, 2): 0.045,
        ij_to_k(5, 3): 0.045,
    },
}

SCENARIOS = {
    "S1": {
        "label"   : "Sumber Tengah — E₄ (von Neumann)",
        "topology": "E4",
        "lambda"  : LAM_S1,
        "sources" : _SOURCES["S1"],
        "r0"      : make_r0(_SOURCES["S1"]),
        "r0_sum"  : 0.045,
    },
    "S2": {
        "label"   : "Sumber Sudut Homogen — E₈ (Moore), r₀=0.045 per sudut",
        "topology": "E8",
        "lambda"  : LAM_S2,
        "sources" : _SOURCES["S2"],
        "r0"      : make_r0(_SOURCES["S2"]),
        "r0_sum"  : 0.180,
    },
    "S3": {
        "label"   : "Multi-sumber — E₂ lokal d≤2 (eksploratif), r₀=0.045 per titik",
        "topology": "E2",
        "lambda"  : LAM_S3,
        "sources" : _SOURCES["S3"],
        "r0"      : make_r0(_SOURCES["S3"]),
        "r0_sum"  : 0.225,
    },
}

SC_IDS = ["S1", "S2", "S3"]

# ── Sub-skenario Posisi dan Persebaran Sumber (Revisi wajib #2 dan #3 v8.1) ───
#
# Tujuan: S0b vs S2 BUKAN isolasi efek posisi (beda jumlah sumber DAN massa).
# Sub-skenario ini mengisolasi efek posisi secara terkontrol.
#
#   Pusat-1 vs Sudut-1       → efek posisi TERISOLASI (massa sama, topologi sama)
#   Pusat-1 vs Sudut-4-seimbang → satu sumber terpusat vs empat sumber tersebar
#                                  (massa sama; bukan isolasi murni jumlah sumber)
#   Sudut-4-tinggi (= S2)    → tekanan awal tinggi (kasus)

_SUB_SOURCES = {
    "Pusat-1": {
        # Petak pusat = simpul ke-13 dalam dokumen; indeks Python k=12.
        ij_to_k(3, 3): 0.045,
    },
    "Sudut-1": {
        ij_to_k(1, 1): 0.045,   # k=0, sudut kiri atas
    },
    "Sudut-4-seimbang": {
        ij_to_k(1, 1): 0.01125,
        ij_to_k(1, 5): 0.01125,
        ij_to_k(5, 1): 0.01125,
        ij_to_k(5, 5): 0.01125,
        # Σr(0) = 0.045 — sama dengan Pusat-1
    },
    "Sudut-4-tinggi": {
        ij_to_k(1, 1): 0.045,
        ij_to_k(1, 5): 0.045,
        ij_to_k(5, 1): 0.045,
        ij_to_k(5, 5): 0.045,
        # Sama persis dengan S2 — Σr(0) = 0.180
    },
}

SUB_SCENARIOS = {
    "Pusat-1": {
        "label"   : "Pusat-1 — E₈, 1 sumber tengah (baseline posisi)",
        "topology": "E8",
        "lambda"  : LAM_S2,
        "sources" : _SUB_SOURCES["Pusat-1"],
        "r0"      : make_r0(_SUB_SOURCES["Pusat-1"]),
        "r0_sum"  : 0.045,
        "tujuan"  : "Baseline posisi pusat",
    },
    "Sudut-1": {
        "label"   : "Sudut-1 — E₈, 1 sumber sudut kiri atas",
        "topology": "E8",
        "lambda"  : LAM_S2,
        "sources" : _SUB_SOURCES["Sudut-1"],
        "r0"      : make_r0(_SUB_SOURCES["Sudut-1"]),
        "r0_sum"  : 0.045,
        "tujuan"  : "ISOLASI: pusat vs sudut, massa sama",
    },
    "Sudut-4-seimbang": {
        "label"   : "Sudut-4-seimbang — E₈, 4 sudut Σr(0)=0.045",
        "topology": "E8",
        "lambda"  : LAM_S2,
        "sources" : _SUB_SOURCES["Sudut-4-seimbang"],
        "r0"      : make_r0(_SUB_SOURCES["Sudut-4-seimbang"]),
        "r0_sum"  : 0.045,
        "tujuan"  : "Multi-sumber, massa awal SAMA dengan Pusat-1",
    },
    "Sudut-4-tinggi": {
        "label"   : "Sudut-4-tinggi (=S2) — E₈, 4 sudut r₀=0.045",
        "topology": "E8",
        "lambda"  : LAM_S2,
        "sources" : _SUB_SOURCES["Sudut-4-tinggi"],
        "r0"      : make_r0(_SUB_SOURCES["Sudut-4-tinggi"]),
        "r0_sum"  : 0.180,
        "tujuan"  : "Tekanan awal tinggi (skenario kasus)",
    },
}

SUB_IDS = ["Pusat-1", "Sudut-1", "Sudut-4-seimbang", "Sudut-4-tinggi"]

ALL_SCENARIOS = {**SCENARIOS, **SUB_SCENARIOS}
ALL_IDS       = SC_IDS + SUB_IDS
