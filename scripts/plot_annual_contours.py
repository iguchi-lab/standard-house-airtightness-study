"""Generate annual contour figures from the published 120-case CSV.

Run from any directory with Python, Matplotlib, NumPy, and Noto Sans CJK JP.
No additional simulations are performed.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
C = np.array([0, 0.30, 0.59, 1.19, 2.37, 4.74])
CASES = {
    "①": ("全館・基礎", "熱回収なし"),
    "②": ("個別・床", "熱回収なし"),
    "③": ("個別・基礎", "熱回収なし"),
    "④": ("個別・基礎", "全熱交換"),
    "⑤": ("全館・基礎", "全熱交換"),
}
METRICS = {
    "heating": ("暖房顕熱負荷", "暖房顕熱", 1000),
    "cooling": ("冷房負荷（顕熱＋潜熱）", "冷房合計", 500),
    "total": ("暖冷房合計負荷", "暖冷房合計", 1000),
    "electricity": ("空調消費電力量", "暖冷房消費電力量", 500),
}
DETAIL_FILES = {
    "①": ("reports", "annual_load_contours_grid", "electricity_contours"),
    "②": ("individual-ac", "annual_load_contours", "annual_electricity_contours"),
    "③": ("individual-ac-foundation", "annual_load_contours", "annual_electricity_contours"),
    "④": ("individual-ac-foundation-erv", "annual_load_contours", "annual_electricity_contours"),
    "⑤": ("central-ac-foundation-erv", "annual_load_contours", "annual_electricity_contours"),
}
INK = "#172b3a"
MUTED = "#465c6e"

def read_data():
    with (ROOT / "comparison/annual_results.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 120
    datasets = {}
    for case in CASES:
        selected = [r for r in rows if r["方式"] == case]
        keys = [(int(r["断熱等級"]), float(r["C値 [cm²/m²]"])) for r in selected]
        assert len(keys) == 24 and set(keys) == {(g, c) for g in range(4, 8) for c in C}
        assert all(int(r["年間評価時間 [h]"]) == 8760 for r in selected)
        ua = np.array(sorted({float(r["UA値 [W/(m²·K)]"]) for r in selected}))
        assert len(ua) == 4
        ordered = sorted(selected, key=lambda r: (float(r["UA値 [W/(m²·K)]"]), float(r["C値 [cm²/m²]"])))
        assert [(float(r["UA値 [W/(m²·K)]"]), float(r["C値 [cm²/m²]"])) for r in ordered] == [(u,c) for u in ua for c in C]
        expected = (0.34,0.46,0.62,0.89) if case == "②" else (0.39,0.50,0.65,0.89)
        np.testing.assert_allclose(ua, expected, atol=1e-10)
        z = {k: np.array([float(r[column + " [kWh/年]"]) for r in ordered]).reshape(len(ua), len(C))
             for k, (_, column, _) in METRICS.items()}
        assert all(np.all(np.isfinite(values)) and np.all(values >= 0) for values in z.values())
        np.testing.assert_allclose(z["heating"] + z["cooling"], z["total"], atol=1e-8)
        datasets[case] = (ua, z)
    return datasets

def bilinear(x, y, z, xx, yy):
    # Piecewise-linear along each physical coordinate (not the grade index).
    middle = np.stack([np.interp(xx, x, row) for row in z])
    return np.stack([np.interp(yy, y, col) for col in middle.T], axis=1)

def panel(ax, ua, z, levels):
    xx = np.unique(np.r_[C, np.linspace(C[0], C[-1], 141)])
    yy = np.unique(np.r_[ua, np.linspace(ua[0], ua[-1], 113)])
    dense = bilinear(C, ua, z, xx, yy)
    np.testing.assert_allclose(dense[np.ix_(np.searchsorted(yy, ua), np.searchsorted(xx, C))], z)
    ax.set_facecolor("#f0f3f6")
    cf = ax.contourf(xx, yy, dense, levels=levels, cmap="viridis")
    visible = levels[(levels > z.min()) & (levels < z.max())]
    if visible.size:
        ax.contour(xx, yy, dense, levels=visible, colors="#182633", linewidths=0.54, alpha=0.57)
    cg, ug = np.meshgrid(C, ua)
    ax.scatter(cg.ravel(), ug.ravel(), s=19, c="#112131", edgecolors="white",
               linewidths=0.74, clip_on=False, zorder=10)
    ax.set(xlim=(C[0], C[-1]), ylim=(0.34, 0.89), xlabel="C値 [cm²/m²]", ylabel="UA値 [W/(m²·K)]")
    ax.set_xticks([0, .59, 1.19, 2.37, 4.74], ["0", "0.59", "1.19", "2.37", "4.74"])
    ax.set_yticks([.34, .50, .65, .75, .89])
    ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
    ax.tick_params(length=3, color="#617586")
    for s in ax.spines.values():
        s.set(color="#7c90a2", linewidth=.75)
    return cf

def colorbar(fig, cf, cax, levels, horizontal=False):
    ticks = levels if len(levels) <= (6 if horizontal else 10) else levels[::2]
    if ticks[-1] != levels[-1] and (not horizontal or len(ticks) < 6):
        ticks = np.r_[ticks, levels[-1]]
    cb = fig.colorbar(cf, cax=cax, ticks=ticks, orientation="horizontal" if horizontal else "vertical",
                      format=ticker.StrMethodFormatter("{x:,.0f}"))
    cb.ax.tick_params(labelsize=8, length=3)
    if horizontal:
        cb.set_label("kWh/年", fontsize=8, color=MUTED, labelpad=1.8)
    else:
        cb.ax.set_title("kWh/年", fontsize=9, pad=9, color=MUTED)
    cb.outline.set_linewidth(.65)

def save(fig, path):
    fig.savefig(path, dpi=143, facecolor="white", pil_kwargs={"optimize": True})
    plt.close(fig)

def main():
    plt.rcParams.update({"font.family":"Noto Sans CJK JP", "font.size":9.8,
                         "text.color":INK,"axes.labelcolor":INK, "axes.titlecolor":INK,
                         "xtick.color":MUTED, "ytick.color":MUTED, "axes.unicode_minus":False})
    datasets = read_data()
    dest = ROOT / "comparison/contours"
    dest.mkdir(exist_ok=True)
    captions = "● 計算点（各方式24点）   ／   計算点間は双線形補間、範囲外は外挿なし"
    bounds = {}
    for metric, (title, _, step) in METRICS.items():
        max_val = max(z[metric].max() for ua, z in datasets.values())
        levels = np.arange(0, (np.ceil(max_val / step) + 1) * step, step)
        bounds[metric] = levels
        print(f"{metric}: 0..{levels[-1]:g} by {step:g}")
        fig = plt.figure(figsize=(11.7, 6.9))
        grid = fig.add_gridspec(2, 3, left=.085, right=.969, top=.82, bottom=.15,
                               wspace=.42, hspace=.62)
        fig.text(.085,.943,title,fontsize=22,weight="bold")
        fig.text(.085,.893,"5方式の年間比較  |  同じ軸・同じ色尺度",fontsize=11.5,color=MUTED)
        for i,(case,(equipment,ventilation)) in enumerate(CASES.items()):
            ax=fig.add_subplot(grid[i//3,i%3])
            ua,z=datasets[case]
            cf=panel(ax,ua,z[metric],levels)
            ax.set_title(f"{case} {equipment} ／ {ventilation}",fontsize=11,loc="left",pad=10)
        colorbar(fig,cf,fig.add_axes([.79,.161,.023,.226]),levels)
        fig.text(.085,.059,captions,fontsize=10,color=MUTED)
        save(fig,dest/f"{metric}.png")
    for case, (directory, load_name, power_name) in DETAIL_FILES.items():
        ua,data=datasets[case]
        for metrics,key,title in [
            (("heating","cooling","total"),load_name,"年間暖冷房負荷"),
            (("electricity",),power_name,"年間空調消費電力量"),
        ]:
            multiple = len(metrics) > 1
            fig = plt.figure(figsize=(11.65 if multiple else 6.2, 4.55))
            left = .076 if multiple else .13
            grid = fig.add_gridspec(1, len(metrics), left=left, right=.962 if multiple else .93,
                                   top=.755, bottom=.37, wspace=.40)
            fig.text(left,.914,f"{case} {title}",fontsize=19,weight="bold")
            fig.text(left,.855,f"{CASES[case][0]} ／ {CASES[case][1]}  |  指標ごとの共通色尺度",fontsize=10,color=MUTED)
            fig.text(left,.051,captions,fontsize=8.8,color=MUTED)
            for i,metric in enumerate(metrics):
                ax=fig.add_subplot(grid[0,i])
                z = data[metric]
                detail_levels = bounds[metric]
                assert detail_levels[0] == 0 <= z.min() and detail_levels[-1] >= z.max()
                cf=panel(ax,ua,z,detail_levels)
                if multiple:
                    ax.set_title(METRICS[metric][0],fontsize=10,loc="left",pad=9)
                bbox=ax.get_position()
                colorbar(fig,cf,fig.add_axes([bbox.x0,.202,bbox.width,.033]),detail_levels,horizontal=True)
            save(fig,ROOT/directory/f"{key}.png")

if __name__ == "__main__":
    main()
