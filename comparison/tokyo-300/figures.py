"""Rebuild the figures from the public CSVs with NumPy and Matplotlib."""
from pathlib import Path
import csv
import os

import matplotlib as mpl
import numpy as np

mpl.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
mpl.rcParams.update({"font.family": os.getenv("JP_FONT", "Yu Gothic"),
                     "axes.unicode_minus": False, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 11})
colors = ["#156288", "#bf4a26"]
names = ["③P 個別空調", "⑤P 全館空調"]
systems = ["03P", "05P"]
U = [.20, .24, .45, .59, .84]
C = [0, .30, .59, 1.19, 2.37, 4.74]
E = sorted({float(row["glass"]) for row in csv.DictReader((HERE / "ratings.csv").open(encoding="utf8"))})


def read(name):
    with (HERE / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save(fig, name):
    fig.savefig(HERE / name, dpi=160, facecolor="white")
    plt.close(fig)


T = np.full((2, 5, 5, 6), np.nan)
for r in read("annual.csv"):
    key = (systems.index(r["case"]), E.index(float(r["glass"])),
           U.index(float(r["ua"])), C.index(float(r["c_value"])))
    assert np.isnan(T[key])
    T[key] = float(r["total_kWh"])
    assert abs(T[key] - float(r["heat_kWh"]) - float(r["cool_kWh"])) < 1e-6
assert np.isfinite(T).sum() in [299, 300]
mpl.rcParams['contour.corner_mask'] = False

# Endpoint contrasts, averaging over all six C values.
fig, ax = plt.subplots(figsize=(11, 5.2), layout="constrained")
ax.axhline(0, color="#485866", lw=1)
for i in range(2):
    delta = (T[i, -1] - T[i, 0]).mean(axis=1)
    bars = ax.bar(np.arange(5) + (i - .5) * .38, delta, .36, color=colors[i], label=names[i])
    ax.bar_label(bars, fmt="%+.0f", padding=4, fontsize=10)
ax.set(xticks=range(5), xticklabels=[f"{u:.2f}" for u in U],
       xlabel="UA値  [W/(m²·K)]", ylabel="年間暖冷房負荷の変化  [kWh/年]", ylim=(min(-100, (T[:, -1]-T[:, 0]).mean(axis=2).min()*1.35), (T[:, -1]-T[:, 0]).mean(axis=2).max()*1.4))
ax.set_title("ガラス面の日射熱取得率を0.1217から0.6813に上げたときの変化　｜　C値6水準の平均", pad=14)
ax.legend(frameon=False, loc="upper center", ncol=2)
save(fig, "solar-effect.png")

fig, axes = plt.subplots(1, 2, figsize=(12, 4.9), layout="constrained", sharey=True)
for i, ax in enumerate(axes):
    for u, ua in enumerate(U):
        ax.plot(E, np.nanmean(T[i, :, u], axis=1), marker="o", label=f"UA {ua:.2f}",
                color=["#235591", "#058679", "#8866ab", "#ca7224", "#aa3631"][u])
    ax.set(title=names[i], xlabel="ガラス面の日射熱取得率", xticks=E,
           xticklabels=[f"{g:.4f}" for g in E])
    ax.grid(alpha=.2)
    ax.tick_params(labelsize=9)
axes[0].set_ylabel("年間暖冷房負荷 [kWh/年]")
axes[0].legend(frameon=False, ncol=2)
fig.suptitle("断熱仕様別の年間暖冷房負荷　｜　C値6水準の平均", fontsize=15)
save(fig, "solar-levels.png")

X, Y = np.meshgrid(C, U)
levels = np.arange(int(np.nanmin(T) // 500) * 500, int(np.nanmax(T) // 500 + 2) * 500, 500)
assert np.nanmin(T) >= levels.min() and np.nanmax(T) <= levels.max()
for j, eta in enumerate(E):
    fig, axes = plt.subplots(2, 2, figsize=(13, 10), layout="constrained")
    fig.suptitle(f"東京  ｜  G{j+1}　ガラス面の日射熱取得率 {eta:.4f}　年間暖冷房負荷と基準に対する差率", fontsize=17)
    for i in range(2):
        ax = axes[0, i]
        z = T[i, j]
        q = ax.contourf(X, Y, z, levels, cmap="YlGnBu")
        lines = ax.contour(X, Y, z, levels[::2], colors="white", linewidths=.8)
        ax.clabel(lines, fmt="%d", fontsize=9, colors="#112f40", inline=False)
        for txt in ax.texts:
            x, y = txt.get_position()
            txt.set_visible(.14 < x < 4.6 and .225 < y < .82)
            txt.set_bbox(dict(facecolor="white", edgecolor="none", alpha=.88, pad=.5))
        ax.set_title(names[i])
        good = np.isfinite(z)
        ax.scatter(X[~good], Y[~good], marker="x", color="#932040")
        ax.scatter(X[good], Y[good], color="#142f48", s=12, edgecolors="white", linewidths=.4)
        ax = axes[1, i]
        base = T[0, j] if i == 0 else T[0, j, 2, 2]
        pct = 100 * (T[1, j] / base - 1)
        ax.contourf(X, Y, pct, [-1e4, -5, 5, 1e4],
                    colors=["#93d5d1", "#ffdb76", "#f4c4be"])
        if np.nanmin(pct) < 0 < np.nanmax(pct):
            ax.contour(X, Y, pct, [0], colors="#112f40", linewidths=2)
        for x, y, value in zip(X.flat, Y.flat, pct.flat):
            if not np.isfinite(value):
                ax.scatter(x, y, marker="x", color="#932040")
                continue
            ax.text(x, y, f"{value:+.0f}", ha="center", va="center", fontsize=8,
                    bbox=dict(facecolor="#ffdb76" if abs(value) <= 5 else "white",
                              edgecolor="none", alpha=.88, pad=.5))
        ax.set_title(["⑤Pと同じUA・Cの③Pを基準とした差率 [%]",
                      "⑤Pと固定した③P（UA 0.45・C 0.59）との差率 [%]"][i])
    for ax in axes.flat:
        ax.set(xticks=C, yticks=U, xlabel="C値 [cm²/m²]", ylabel="UA値 [W/(m²·K)]",
               xlim=(-.18, 4.94), ylim=(.175, .88))
        ax.set_xticklabels(["0"] + [f"{c:.2f}" for c in C[1:]])
        ax.tick_params(labelsize=9)
    fig.colorbar(q, ax=axes[0], orientation="horizontal", aspect=55, shrink=.75,
                 ticks=levels[::2], label="年間暖冷房負荷 [kWh/年]")
    fig.supxlabel("差率の区分　青緑：−5%未満　　黄：±5%以内　　赤：＋5%超　　黒線：差率0%（該当時のみ）", fontsize=11)
    save(fig, f"G{j+1}.png")

series = read("reference.csv")
for week, title in [("cold", "最寒週  1月14日〜20日"), ("hot", "最暑週  7月31日〜8月6日")]:
    fig, axes = plt.subplots(4, 2, figsize=(12, 9), layout="constrained", sharex=True, sharey="col")
    fig.suptitle(title + "　｜　UA 0.45、ガラス面の日射熱取得率 0.2433、C 0.59", fontsize=16)
    for k, room in enumerate(["LD", "寝室", "2階ホール", "洗面所"]):
        for m, field in enumerate(["T_C", "RH_pct"]):
            ax = axes[k, m]
            for i, case in enumerate(systems):
                block = [r for r in series if (r["week"], r["room"], r["case"]) == (week, room, case)]
                assert [int(r["hour"]) for r in block] == list(range(168))
                ax.plot([float(r[field]) for r in block], color=colors[i], label=names[i], lw=1.4)
            ax.set(xticks=range(0, 169, 24), xlim=(0, 168), ylabel=room)
            ax.grid(alpha=.18)
            if not k:
                ax.set_title(["室温 [℃]", "相対湿度 [%]"][m])
            if k == 3:
                ax.set_xlabel("週初日0時からの経過時間 [h]")
    axes[0, 0].legend(ncol=2, fontsize=9, loc="lower left")
    save(fig, week + ".png")
