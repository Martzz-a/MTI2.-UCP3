"""
visualize.py — Semua Gambar Publication-Ready (H11–H12)
=========================================================
Fig 1: Diagram topologi E4/E8/E2 lokal
Fig 2: Distribusi risiko t=0 (inisialisasi)
Fig 3: Heatmap evolusi S1 (4 panel: t=0,5,15,steady)
Fig 4: Kurva konvergensi S1
Fig 5: Heatmap evolusi S2
Fig 6: Overlay konvergensi S1/S2/S3 + steady-state bar chart
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from pathlib import Path

from src.config import (
    GRID, N, CMAP_RISK,
    SC_COLOR, SC_LIGHT, SC_LABEL,
    RES_FIG,
)

plt.rcParams.update({
    "font.family"      : "DejaVu Sans",
    "font.size"        : 9,
    "axes.labelsize"   : 9,
    "axes.titlesize"   : 10,
    "xtick.labelsize"  : 8,
    "ytick.labelsize"  : 8,
    "figure.dpi"       : 150,
    "savefig.dpi"      : 300,
    "savefig.bbox"     : "tight",
    "savefig.facecolor": "white",
})


def to_grid(r: np.ndarray) -> np.ndarray:
    return r.reshape(GRID, GRID)


def _heatmap_panel(ax, r: np.ndarray, title: str,
                   vmin=0, vmax=1, cmap=CMAP_RISK,
                   show_vals=True, fontsize_val=5.5):
    g = to_grid(r)
    im = ax.imshow(g, cmap=cmap, vmin=vmin, vmax=vmax, aspect="equal")
    ax.set_title(title, fontsize=9, pad=4)
    ax.set_xticks(range(GRID))
    ax.set_yticks(range(GRID))
    ax.set_xticklabels([f"j={j+1}" for j in range(GRID)], fontsize=7)
    ax.set_yticklabels([f"i={i+1}" for i in range(GRID)], fontsize=7)
    if show_vals:
        for i in range(GRID):
            for j in range(GRID):
                v = g[i, j]
                ax.text(j, i, f"{v:.3f}", ha="center", va="center",
                        fontsize=fontsize_val,
                        color="white" if v > 0.55 else "black",
                        fontweight="bold")
    return im


def _save(fig, name: str):
    path = RES_FIG / name
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  ✓ {name}")


# ── Fig 1: Topologi ───────────────────────────────────────────────────────────

def fig1_topology():
    """Diagram tiga topologi pada grid 5×5 dengan pusat sebagai simpul acuan."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 4))
    titles = ["E₄ — von Neumann\n(4-connected)", "E₈ — Moore\n(8-connected)",
              "E₂ lokal — Jarak-tertimbang\n(d ≤ 2 unit petak)"]
    center = (2, 2)
    topos = []
    for topo in ["E4", "E8", "E2"]:
        nbrs = []
        for i in range(GRID):
            for j in range(GRID):
                if (i, j) == center:
                    continue
                di, dj = abs(i - center[0]), abs(j - center[1])
                d = float(np.sqrt(di**2 + dj**2))
                if topo == "E4":
                    connected = (di + dj == 1)
                elif topo == "E8":
                    connected = (max(di, dj) == 1)
                else:
                    connected = (0 < d <= 2.0)
                if connected:
                    nbrs.append((i, j, d))
        topos.append(nbrs)

    colors = [SC_COLOR["S1"], SC_COLOR["S2"], SC_COLOR["S3"]]

    for ax, title, nbrs, col in zip(axes, titles, topos, colors):
        ax.set_xlim(-0.5, GRID - 0.5); ax.set_ylim(GRID - 0.5, -0.5)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=9, fontweight="bold", color=col)

        # Edges
        ci, cj = center
        for (ni, nj, d) in nbrs:
            lw = 1.7 if d <= np.sqrt(2) else 1.1
            alpha = 0.70 if d <= np.sqrt(2) else 0.45
            ls = "-" if d <= np.sqrt(2) else "--"
            ax.plot([cj, nj], [ci, ni], color=col, lw=lw, alpha=alpha, ls=ls, zorder=1)

        # Nodes
        nbr_pos = {(i, j) for i, j, _ in nbrs}
        for i in range(GRID):
            for j in range(GRID):
                is_center = (i, j) == center
                is_nbr    = (i, j) in nbr_pos
                fc = col if is_center else ("#fff" if not is_nbr else col)
                ec = col
                alpha = 1.0 if (is_center or is_nbr) else 0.3
                circle = plt.Circle((j, i), 0.17, fc=fc, ec=ec, lw=1.3,
                                    zorder=2, alpha=alpha)
                ax.add_patch(circle)
                ax.text(j, i, f"{i*GRID+j+1}", ha="center", va="center",
                        fontsize=7, color="white" if (is_center or is_nbr) else "#aaa",
                        fontweight="bold", zorder=3)

    fig.suptitle("Gambar 1 — Tiga Topologi Konektivitas Graf Petak Sawah",
                 fontsize=11, fontweight="bold", y=1.03)
    fig.tight_layout(pad=1.4)
    _save(fig, "fig1_topology.png")


# ── Fig 2: Inisialisasi r(0) ─────────────────────────────────────────────────

def fig2_init(data: dict):
    """Heatmap kondisi awal r(0) untuk S1, S2, S3."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.5))
    for ax, sc in zip(axes, ["S1", "S2", "S3"]):
        r0 = data[sc]["r0"]
        im = _heatmap_panel(ax, r0, SC_LABEL[sc].split("—")[0].strip(),
                            vmin=0, vmax=0.07)
        ax.set_title(f"{sc}: {SC_LABEL[sc].split('—')[1].strip()}",
                     fontsize=8.5, pad=4)

    cbar_ax = fig.add_axes([0.92, 0.15, 0.015, 0.7])
    fig.colorbar(im, cax=cbar_ax, label="Risiko awal r(0)")
    fig.suptitle("Gambar 2 — Kondisi Awal r(0): Distribusi Sumber Risiko",
                 fontsize=11, fontweight="bold", y=1.02)
    fig.subplots_adjust(left=0.04, right=0.90, wspace=0.38)
    _save(fig, "fig2_init_r0.png")


# ── Fig 3: Evolusi S1 (4 panel) ──────────────────────────────────────────────

def fig3_heatmap_S1(data: dict):
    rh = data["S1"]["r_history"]
    T  = rh.shape[0] - 1
    panels = [
        (rh[0],          "t = 0 (inisialisasi)"),
        (rh[min(5,  T)], f"t = {min(5, T)}"),
        (rh[min(15, T)], f"t = {min(15, T)}"),
        (rh[T],          f"t = {T} (steady state)"),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.4))
    for ax, (r, title) in zip(axes, panels):
        im = _heatmap_panel(ax, r, title)
    cbar_ax = fig.add_axes([0.92, 0.15, 0.015, 0.7])
    fig.colorbar(im, cax=cbar_ax, label="Risiko rₖ(t)")
    fig.suptitle("Gambar 3 — Evolusi Risiko S1: Sumber Tengah (E₄, λ=0.006)",
                 fontsize=11, fontweight="bold", y=1.02)
    fig.subplots_adjust(left=0.04, right=0.90, bottom=0.14, top=0.82, wspace=0.38)
    _save(fig, "fig3_heatmap_S1.png")


# ── Fig 4: Kurva konvergensi S1 ──────────────────────────────────────────────

def fig4_convergence_S1(data: dict):
    deltas = data["S1"]["deltas"]
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    col = SC_COLOR["S1"]
    ax.plot(range(1, len(deltas)+1), deltas,
            color=col, lw=2.0, marker="o", markersize=5, label="S1")
    ax.axhline(1e-6, color="gray", ls="--", lw=0.9, label="threshold ε=10⁻⁶")
    ax.set_yscale("log")
    ax.set_xlabel("Iterasi t")
    ax.set_ylabel("‖r(t+1) − r(t)‖∞  (skala log)")
    ax.set_title("Gambar 4 — Kurva Konvergensi S1 (E₄, λ=0.006)", fontweight="bold")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3, ls="--")
    fig.tight_layout()
    _save(fig, "fig4_convergence_S1.png")


# ── Fig 5: Heatmap S2 ────────────────────────────────────────────────────────

def fig5_heatmap_S2(data: dict):
    rh = data["S2"]["r_history"]
    T  = rh.shape[0] - 1
    panels = [
        (rh[0],         "t = 0"),
        (rh[min(2, T)], f"t = {min(2, T)}"),
        (rh[min(4, T)], f"t = {min(4, T)}"),
        (rh[T],         f"t = {T} (steady)"),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.4))
    for ax, (r, title) in zip(axes, panels):
        im = _heatmap_panel(ax, r, title)
    cbar_ax = fig.add_axes([0.92, 0.15, 0.015, 0.7])
    fig.colorbar(im, cax=cbar_ax, label="Risiko rₖ(t)")
    fig.suptitle("Gambar 5 — Evolusi Risiko S2: Sumber Tepi (E₈, λ=0.006)",
                 fontsize=11, fontweight="bold", y=1.02)
    fig.subplots_adjust(left=0.04, right=0.90, bottom=0.14, top=0.82, wspace=0.38)
    _save(fig, "fig5_heatmap_S2.png")


# ── Fig 6: Overlay konvergensi + bar chart steady-state ──────────────────────

def fig6_overlay(data: dict):
    fig = plt.figure(figsize=(12, 4.5))
    gs  = gridspec.GridSpec(1, 2, width_ratios=[1.4, 1], figure=fig)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    # Panel kiri: kurva konvergensi overlay
    for sc in ["S1", "S2", "S3"]:
        deltas = data[sc]["deltas"]
        ax1.plot(range(1, len(deltas)+1), deltas,
                 color=SC_COLOR[sc], lw=2.2, marker="o", markersize=5,
                 label=SC_LABEL[sc])
    ax1.axhline(1e-6, color="gray", ls="--", lw=0.8, label="ε = 10⁻⁶")
    ax1.set_yscale("log")
    ax1.set_xlabel("Iterasi t")
    ax1.set_ylabel("‖r(t+1) − r(t)‖∞  (skala log)")
    ax1.set_title("Perbandingan Konvergensi", fontweight="bold")
    ax1.legend(fontsize=7.5, framealpha=0.9)
    ax1.grid(True, alpha=0.3, ls="--")

    # Panel kanan: bar chart r*_mean & r*_max
    scs   = ["S1", "S2", "S3"]
    means = [data[sc]["r_mean_steady"] for sc in scs]
    maxes = [data[sc]["r_max_steady"]  for sc in scs]
    x     = np.arange(len(scs))
    w     = 0.35
    bars1 = ax2.bar(x - w/2, means, w, label="r̄*  (mean)",
                    color=[SC_COLOR[s] for s in scs], alpha=0.85)
    bars2 = ax2.bar(x + w/2, maxes, w, label="r*_max",
                    color=[SC_COLOR[s] for s in scs], alpha=0.45,
                    edgecolor=[SC_COLOR[s] for s in scs], linewidth=1.5)
    ax2.set_xticks(x)
    ax2.set_xticklabels(scs)
    y_values = means + maxes
    y_min = max(0.0, min(y_values) - 0.01)
    y_max = min(1.0, max(y_values) + 0.01)
    if y_max <= y_min:
        y_max = y_min + 0.02
    ax2.set_ylim(y_min, y_max)
    ax2.set_ylabel("Nilai risiko r*")
    ax2.set_title("Distribusi Steady State", fontweight="bold")
    ax2.legend(fontsize=8)
    ax2.grid(True, alpha=0.3, ls="--", axis="y")

    for bar in bars1:
        h = bar.get_height()
        offset = (y_max - y_min) * 0.02
        ax2.text(bar.get_x() + bar.get_width()/2, h + offset,
                 f"{h:.5f}", ha="center", fontsize=6.5)

    fig.suptitle("Gambar 6 — Konvergensi & Distribusi Risiko Steady State: S1 vs S2 vs S3",
                 fontsize=11, fontweight="bold", y=1.02)
    fig.tight_layout(pad=1.5)
    _save(fig, "fig6_overlay_and_barplot.png")


# ── Entrypoint ────────────────────────────────────────────────────────────────

def generate_all(data: dict):
    """
    data = {
      'S1': {'r0', 'r_history', 'r_steady', 'deltas',
             'r_max_steady', 'r_mean_steady'},
      'S2': ..., 'S3': ...
    }
    """
    print("\n[visualize] Membuat semua gambar...")
    fig1_topology()
    fig2_init(data)
    fig3_heatmap_S1(data)
    fig4_convergence_S1(data)
    fig5_heatmap_S2(data)
    fig6_overlay(data)
    print(f"  → Tersimpan di: {RES_FIG}/\n")
