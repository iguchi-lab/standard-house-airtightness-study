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
    for ax in fig.axes:
        assert ax.get_ylabel(), f"{name}: missing vertical axis label"
    fig.savefig(HERE / name, dpi=160, facecolor="white")
    plt.close(fig)


eta_ac = {(float(r["ua"]), float(r["glass"])): float(r["eta_ac"]) for r in read("ratings.csv")}
assert len(eta_ac) == len(U) * len(E)


def eta_range(g):
    values = [eta_ac[u, g] for u in U]
    return f"{min(values):.3f}〜{max(values):.3f}"


T = np.full((2, 5, 5, 6), np.nan)
for r in read("annual.csv"):
    key = (systems.index(r["case"]), E.index(float(r["glass"])),
           U.index(float(r["ua"])), C.index(float(r["c_value"])))
    assert abs(eta_ac[U[key[2]], E[key[1]]] - float(r["eta_ac"])) < 1e-10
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
ax.set(xticks=range(5), xticklabels=[f"{u:.2f}\n{eta_ac[u, E[0]]:.3f} → {eta_ac[u, E[-1]]:.3f}" for u in U],
       xlabel="上段　UA [W/(m²·K)]　　　下段　住宅のηAC [%]（G1 → G5）", ylabel="年間暖冷房負荷の変化  [kWh/年]", ylim=(min(-100, (T[:, -1]-T[:, 0]).mean(axis=2).min()*1.35), (T[:, -1]-T[:, 0]).mean(axis=2).max()*1.4))
ax.set_title("ガラス面の日射熱取得率 g を0.1217から0.6813に変更　｜　C値6水準の平均", pad=14)
ax.legend(frameon=False, loc="upper center", ncol=2)
save(fig, "solar-effect.png")

fig, axes = plt.subplots(1, 2, figsize=(12, 4.9), layout="constrained", sharey=True)
for i, ax in enumerate(axes):
    for u, ua in enumerate(U):
        ax.plot(E, np.nanmean(T[i, :, u], axis=1), marker="o", label=f"UA {ua:.2f}",
                color=["#235591", "#058679", "#8866ab", "#ca7224", "#aa3631"][u])
    ax.set(title=names[i], xlabel="上段　ガラスの g　　　下段　住宅のηAC [%]（UA 5水準の範囲）", xticks=E,
           xticklabels=[f"{g:.4f}\n{eta_range(g)}" for g in E], xlim=(.058, .752))
    ax.grid(alpha=.2)
    ax.tick_params(labelsize=9)
for ax in axes:
    ax.tick_params(labelleft=True)
    ax.set_ylabel("年間暖冷房負荷 [kWh/年]")
axes[0].legend(frameon=False, ncol=2)
fig.suptitle("断熱仕様別の年間暖冷房負荷　｜　C値6水準の平均", fontsize=15)
save(fig, "solar-levels.png")

# Compare like-for-like glazing against two individual HVAC references.
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

records = read("annual.csv")
lookup = {(r["case"], float(r["ua"]), float(r["glass"]), float(r["c_value"])): r for r in records}
assert len(lookup) == len(records) == 300
refs = {4: .84, 5: .59}
fields = ["total_kWh", "aircon_kWh"]
contour_rows = []
for grade, u0 in refs.items():
    for g in E:
        base = lookup["03P", u0, g, 1.19]
        for u in U:
            for c in C:
                r = lookup["05P", u, g, c]
                q, e = [float(r[k]) for k in fields]
                q0, e0 = [float(base[k]) for k in fields]
                contour_rows.append(dict(grade=grade, reference=base["case_id"], ua_ref=u0, C_ref=1.19,
                    etaAC_ref=base["eta_ac"], case_id=r["case_id"], ua=u, C=c, glass_id=r["glass_id"],
                    glass=g, etaAC_pct=r["eta_ac"], Q_ref=q0, Q=q, E_ref=e0, E=e,
                    Q_delta_pct=100*(q/q0-1), E_delta_pct=100*(e/e0-1),
                    Q_band=abs(q/q0-1)<=.05, E_band=abs(e/e0-1)<=.05,
                    Q_ok=q<=q0, E_ok=e<=e0, both_ok=q<=q0 and e<=e0, power_status=r["power_status"]))
# C=0 is a simulated limit shown on contours only, outside the design counts.
comparisons = [r for r in contour_rows if r["C"] > 0]
assert len(contour_rows) == 300 and len(comparisons) == 250
with (HERE/"proposal.csv").open("w", newline="", encoding="utf8") as file:
    writer = csv.DictWriter(file, fieldnames=comparisons[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(comparisons)


def sample(grade, j):
    return [r for r in comparisons if r["grade"]==grade and r["glass"]==E[j]]


navy, teal, red = "#17334a", "#00796d", "#a43b24"
fills = ["#99d4c1", "#d6f0e8", "#fff1ad", "#f8dbbf", "#f4b09b", "#e78876"]
breaks = [-100, -20, -5, 5, 25, 75, 1000]
legend = [Patch(facecolor=color, label=label) for color, label in zip(fills,
          ["−20%未満", "−20〜−5%", "±5%の帯", "＋5〜25%", "＋25〜75%", "＋75%以上"])]
legend += [Line2D([], [], color=navy, lw=2, label="増減ゼロ"),
           Line2D([], [], color=navy, marker="o", lw=0, label="増加なし"),
           Line2D([], [], color=navy, marker="o", mfc="white", lw=0, label="増加"),
           Line2D([], [], color=navy, marker="x", lw=0, label="電力外挿")]
X, Y = np.meshgrid(C, U)
for j, g in enumerate(E):
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.subplots_adjust(left=.123, right=.977, bottom=.145, top=.852, hspace=.39, wspace=.345)
    fig.text(.05, .954, f"G{j+1}　g＝{g:.4f}　｜　全館空調の年間負荷と空調消費電力量の差率",
             fontsize=18, color=navy, weight="bold")
    fig.text(.05, .915, "各行の基準は個別空調（C＝1.19、同じ g）。縦軸は全館空調の UA ／ ηAC（%）。C＝0 は漏気ゼロの参考点。", color=navy)
    for i, (grade, u0) in enumerate(refs.items()):
        rows = [r for r in contour_rows if r["grade"] == grade and r["glass"] == g]
        assert [(r["C"], r["ua"]) for r in rows] == list(zip(X.flat, Y.flat))
        for col, field in enumerate(["Q","E"]):
            ax = axes[i,col]
            z = np.array([r[field+"_delta_pct"] for r in rows]).reshape(X.shape)
            ax.contourf(X,Y,z,levels=breaks,colors=fills)
            lev = [t for t in [-30,-20,-10,-5,5,10,20,40,60,80,100,150,200,250,300,400] if z.min()<t<z.max()]
            if lev:
                lines = ax.contour(X,Y,z,levels=lev,colors=navy,linewidths=.6,alpha=.65)
                labels = ax.clabel(lines,fmt="%+d",fontsize=8,inline=False)
                for label in labels:
                    cx, uy = label.get_position()
                    if not (.16 < cx < 4.55 and .22 < uy < .82) or (min(abs(cx-x) for x in C)<.18 and min(abs(uy-y) for y in U)<.025):
                        label.set_visible(False)
                    else:
                        label.set_bbox(dict(fc="white",ec="none",alpha=.75,pad=.3))
            if z.min()<0<z.max():
                ax.contour(X,Y,z,levels=[0],colors=navy,linewidths=2.4)
            for x,y,v,r in zip(X.flat,Y.flat,z.flat,rows):
                if col and r["power_status"]!="valid":
                    ax.scatter(x,y,color=navy,marker="x",s=38,clip_on=False,zorder=5)
                else:
                    ax.scatter(x,y,facecolor=navy if v<=0 else "white",edgecolor=navy,s=28,clip_on=False,zorder=5)
            title = ["負荷 Q", "電力量 E"][col]
            count = sum(r[field+"_ok"] for r in rows if r["C"] > 0)
            ax.set_title(f"等級{grade}比　{title}　｜　基準 {rows[0][field+'_ref']:,.0f} kWh/年　｜　増加なし {count}/25（C＞0）",
                         fontsize=11, color=navy, pad=11, weight="bold")
            ax.set(xticks=C,xticklabels=[f"{c:.2f}" if c else "0" for c in C],yticks=U,
                   yticklabels=[f"{u:.2f} / {eta_ac[u,g]:.3f}" for u in U],
                   ylabel="全館空調の UA [W/(m²·K)] ／ ηAC [%]",
                   xlabel="全館空調の C 値 [cm²/m²]", xlim=(0,4.74),ylim=(.20,.84))
            ax.tick_params(labelsize=9)
            ax.grid(color="white",alpha=.4)
            ax.set_axisbelow(True)
    fig.legend(handles=legend,loc="lower center",bbox_to_anchor=(.5,.008),ncol=5,frameon=False,fontsize=10)
    save(fig,f"G{j+1}.png")

# Show both deltas simultaneously; the bottom-left quadrant is the target.
fig, axes = plt.subplots(1,2,figsize=(13,6),sharex=True,sharey=True)
fig.subplots_adjust(left=.09,bottom=.21,top=.80,right=.98,wspace=.21)
fig.suptitle("全館空調で年間負荷と電力量を同時に抑えられるか",fontsize=18,weight="bold",color=navy,y=.97)
palette = ["#20609b","#008274","#8958a5","#ce691c","#a82b45"]
for ax, grade in zip(axes,refs):
    for j,g in enumerate(E):
        for warn in (False,True):
            d=[r for r in sample(grade,j) if (r["power_status"]!="valid")==warn]
            ax.scatter([r["Q_delta_pct"] for r in d],[r["E_delta_pct"] for r in d],
                       color=palette[j],s=34,marker="x" if warn else "o",alpha=.8,
                       label=None if warn else f"G{j+1}")
    ax.set_title(f"等級{grade}相当の個別空調比（UA {refs[grade]:.2f}・C 1.19）",color=navy)
    ax.axhline(0,color=navy); ax.axvline(0,color=navy)
    ax.set(xlim=(-55, max(r["Q_delta_pct"] for r in comparisons)+10),
           ylim=(-55,max(r["E_delta_pct"] for r in comparisons)+12),xlabel="年間暖冷房負荷の差率 [%]")
    ax.fill_between([-55,0],-55,0,color="#b8e7d9")
    ax.text(-27,-27,"同時達成\n0件",ha="center",va="center",color=navy,fontsize=10)
    ax.grid(alpha=.2)
    best=min((r for r in comparisons if r["grade"]==grade),key=lambda r:r["E_delta_pct"])
    ax.annotate(f"最小 ＋{best['E_delta_pct']:.1f}%",(best["Q_delta_pct"],best["E_delta_pct"]),
                xytext=(58,-38),bbox=dict(fc="white",ec="none",pad=1.5),textcoords="offset points",arrowprops={"arrowstyle":"->"},fontsize=10)
for ax in axes:
    ax.tick_params(labelleft=True)
    ax.set_ylabel("年間空調消費電力量の差率 [%]")
handles=axes[0].get_legend_handles_labels()[0]
fig.legend(handles=handles+[legend[-1]],loc="lower center",ncol=6,frameon=False)
save(fig,"grade-tradeoff.png")

fig, axes = plt.subplots(1,2,figsize=(12,4.7),layout="constrained")
fig.suptitle("年間負荷を増やさない全館空調の条件数　｜　各セルは C 値 5 水準のうちの該当数",fontsize=15)
for ax,grade in zip(axes,refs):
    mat=np.array([[sum(r["Q_ok"] for r in sample(grade,j) if r["ua"]==u)
                  for j in range(5)] for u in U[::-1]])
    ax.imshow(mat,vmin=0,vmax=5,cmap="BuGn",aspect="auto")
    for (i,j),v in np.ndenumerate(mat):
        ax.text(j,i,str(v),ha="center",va="center",color="white" if v>=4 else navy,fontsize=14)
    ax.set(title=f"等級{grade}相当の個別空調比　計 {mat.sum()} / 125",
           xticks=range(5),xticklabels=[f"G{j+1}\n{g:.4f}" for j,g in enumerate(E)],
           yticks=range(5),yticklabels=[f"{u:.2f}" for u in U[::-1]],ylabel="全館空調の UA [W/(m²·K)]",xlabel="ガラス水準と g")
save(fig,"match-count.png")

series = read("reference.csv")
for week, title in [("cold", "最寒週  1月14日〜20日"), ("hot", "最暑週  7月31日〜8月6日")]:
    fig, axes = plt.subplots(4, 3, figsize=(16, 11), layout="constrained", sharex=True, sharey="col")
    fig.suptitle(title + f"　｜　UA 0.45、ガラス g＝{E[1]:.4f}、住宅のηAC＝{eta_ac[.45, E[1]]:.3f}%、C 0.59", fontsize=14)
    for k, room in enumerate(["LD", "寝室", "2階ホール", "洗面所"]):
        for m, field in enumerate(["T_C", "RH_pct", "x_g_per_kg"]):
            ax = axes[k, m]
            for i, case in enumerate(systems):
                block = [r for r in series if (r["week"], r["room"], r["case"]) == (week, room, case)]
                assert [int(r["hour"]) for r in block] == list(range(168))
                ax.plot([float(r[field]) for r in block], color=colors[i], label=names[i], lw=1.4)
            ax.set(xticks=range(0, 169, 24), xlim=(0, 168), ylabel=["室温 [℃]", "相対湿度 [%]", "重量絶対湿度 [g/kg(DA)]"][m])
            ax.grid(alpha=.18)
            ax.yaxis.label.set_size(10)
            ax.set_title(room, fontsize=11, loc="left")
            if k == 3:
                ax.set_xlabel("週初日0時からの経過時間 [h]")
    axes[0, 0].legend(ncol=2, fontsize=9, loc="lower left")
    save(fig, week + ".png")

# Additional views of the complete factorial design.

annual = read("annual.csv")
weeks = read("weeks.csv")
assert len(annual) == 300 and len(weeks) == 7800
cube = np.full((2, 5, 5, 6, 4), np.nan)
for r in annual:
    key = (systems.index(r["case"]), E.index(float(r["glass"])),
           U.index(float(r["ua"])), C.index(float(r["c_value"])))
    cube[key] = [float(r[k + "_kWh"]) for k in ("heat", "cool", "total", "aircon")]
assert np.isfinite(cube).all()
H, K, Q, P = np.moveaxis(cube, -1, 0)
ua = [f"{u:.2f}" for u in U]
glass_ids = [f"G{i}" for i in range(1, 6)]
glass = [f"{key}\n{g:.4f}" for key, g in zip(glass_ids, E)]
palette = ["#1b6486", "#009887", "#8065a7", "#da8212", "#bb4141"]
heat, cool = "#d65a38", "#277eac"
ink = "#18334a"
mpl.rcParams.update({"axes.labelcolor": ink, "text.color": ink, "axes.edgecolor": "#b7c7cf",
                     "axes.titleweight": "bold", "axes.titlepad": 9, "legend.frameon": False,
                     "xtick.color": ink, "ytick.color": ink, "font.size": 12})


def panels(title, n=2, height=4.8, **kw):
    fig, ax = plt.subplots(1, n, figsize=(12, height), layout="constrained", **kw)
    fig.suptitle(title, fontsize=17, weight="bold")
    for a in np.atleast_1d(ax):
        a.grid(axis="y", color="#dbe5eb", lw=.8)
        a.set_axisbelow(True)
        a.tick_params(length=0, pad=6)
    return fig, ax


def cells(a, z, fmt, cmap, lo, hi, x, y, show_eta=False):
    a.grid(False)
    im = a.imshow(z, aspect="auto", cmap=cmap, vmin=lo, vmax=hi)
    a.set_xticks(range(len(x)), x)
    a.set_yticks(range(len(y)), y)
    for (i, j), v in np.ndenumerate(z):
        rgb = im.cmap(im.norm(v))[:3]
        color = ink if np.dot(rgb, [.299, .587, .114]) > .58 else "white"
        label = format(v, fmt)
        if show_eta:
            label += f"\n{eta_ac[float(y[i]), E[j]]:.3f}%"
        a.text(j, i, label, va="center", ha="center", fontsize=10 if show_eta else 11, color=color)
    return im


fig, axes = panels("ガラス面の日射熱取得率と住宅全体の評価値　[%]", height=4.3)
for a, field, title in zip(axes, ["eta_ac", "eta_ah"], ["冷房期 ηAC", "暖房期 ηAH"]):
    z = np.empty((5, 5))
    for r in read("ratings.csv"):
        z[U.index(float(r["ua"])), E.index(float(r["glass"]))] = float(r[field])
    cells(a, z[::-1], ".3f", "YlGnBu", 0, 3.6, glass, ua[::-1])
    a.set(title=title, ylabel="UA [W/(m²·K)]", xlabel="ガラス水準と日射熱取得率 g")
save(fig, "envelope.png")

fig, axes = panels("断熱水準別の年間暖冷房負荷　｜　各棒は30条件の平均", sharey=True)
for i, a in enumerate(axes):
    h, k = [v[i].mean(axis=(0, 2)) for v in (H, K)]
    a.bar(ua, h, width=.66, color=heat, label="暖房")
    a.bar(ua, k, bottom=h, width=.66, color=cool, label="冷房")
    for j, (x, y) in enumerate(zip(h, k)):
        a.text(j, x+y+150, f"{x+y:,.0f}", ha="center", fontsize=11)
    a.set(title=names[i], xlabel="UA [W/(m²·K)]", ylim=(0, 11000))
for ax in axes:
    ax.tick_params(labelleft=True)
    ax.set_ylabel("暖冷房負荷 [kWh/年]")
axes[0].legend(ncol=2, loc="upper left")
save(fig, "load-split.png")

fig, a = panels("年間暖冷房負荷と空調消費電力量　｜　全300条件", 1, 5.2)
for i in range(2):
    a.scatter(Q[i], P[i], color=colors[i], s=27, alpha=.72, label=names[i])
ext = [r for r in annual if r["power_status"] == "extrapolated"]
a.scatter([float(r["total_kWh"]) for r in ext], [float(r["aircon_kWh"]) for r in ext],
          s=100, facecolor="none", edgecolor=ink, lw=1.2, label="電力外挿を含む⑤P")
a.set(xlabel="年間暖冷房負荷 [kWh/年]", ylabel="年間空調消費電力量 [kWh/年]")
a.legend(loc="upper left")
save(fig, "power-load.png")

fig, axes = panels("同一外皮での方式間の差　｜　⑤P − ③P、各UAにつき30組", height=4.6)
for a, v, title in zip(axes, [Q, P], ["暖冷房負荷", "空調消費電力量（外挿を含む）"]):
    z = (v[1]-v[0]).transpose(1, 0, 2).reshape(5, -1)
    for j, vals in enumerate(z):
        a.scatter(j+np.linspace(-.18, .18, len(vals)), np.sort(vals), s=15, alpha=.68, color=palette[j])
        a.plot([j-.27, j+.27], [np.median(vals)]*2, color=ink, lw=2.6)
    a.axhline(0, color=ink, lw=1)
    a.set(xticks=range(5), xticklabels=ua, xlabel="UA [W/(m²·K)]", title=title, ylabel="差 [kWh/年]")
save(fig, "paired.png")

fig, axes = panels("C値と年間暖冷房負荷　｜　ガラス5水準の平均", height=5, sharey=True)
for i, a in enumerate(axes):
    for j, v in enumerate(Q[i].mean(0)):
        a.plot(C, v, "o-", color=palette[j], label="UA "+ua[j], ms=5)
    a.set(title=names[i], xlabel="C値 [cm²/m²]", xticks=C)
    a.set_xticklabels(["0", "0.30", "0.59", "1.19", "2.37", "4.74"], rotation=42, fontsize=10)
for ax in axes:
    ax.tick_params(labelleft=True)
    ax.set_ylabel("暖冷房負荷 [kWh/年]")
axes[0].legend(ncol=2, loc="upper left")
save(fig, "leakage.png")

fig, axes = panels("気密化に伴う年間暖冷房負荷の減少量　｜　C 4.74 の負荷 − C 0 の負荷", height=5.6)
z = Q[:, :, :, -1] - Q[:, :, :, 0]
for i, a in enumerate(axes):
    cells(a, z[i].T[::-1], ",.0f", "YlGnBu", min(z.min(), 0), z.max(), glass, ua[::-1], show_eta=True)
    a.set(title=names[i]+"　上段は減少量 [kWh/年]、下段はηAC", xlabel="ガラス水準と日射熱取得率 g", ylabel="UA [W/(m²·K)]")
save(fig, "airtight-effect.png")

fig, axes = panels("日射取得の拡大で暖房と冷房はどう変わるか　｜　G5 − G1", sharey=True)
for i, a in enumerate(axes):
    for m, v in enumerate([H, K, Q]):
        dz = (v[i, -1]-v[i, 0]).mean(axis=-1)
        if m < 2:
            a.bar(ua, dz, color=[heat, cool][m], width=.56, label=["暖房", "冷房"][m])
        else:
            a.plot(ua, dz, "D-", lw=2, ms=6, color=ink, label="暖冷房計")
    a.axhline(0, color=ink, lw=.8)
    a.set(title=names[i], xlabel="UA [W/(m²·K)]", ylim=(-4000, 4600))
axes[0].legend(ncol=3, loc="upper center", fontsize=10)
for ax in axes:
    ax.tick_params(labelleft=True)
    ax.set_ylabel("負荷変化 [kWh/年]")
save(fig, "solar-split.png")

rooms = list(dict.fromkeys(r["room"] for r in weeks))
assert len(rooms) == 13
periods = ["最寒週", "最暑週"]


def room_values(period, metric):
    z = np.array([[[float(r[metric]) for r in weeks if
                    (r["period"], r["case"], r["room"]) == (period, case, room)]
                   for room in rooms] for case in systems])
    assert z.shape == (2, 13, 150)
    return z


for w, period in enumerate(periods):
    fig, axes = panels(period + "の13室　｜　週平均値の条件間分布（各方式150条件）",
                       n=3, height=6, sharey=True)
    fig.set_size_inches(15, 6)
    for j, (a, metric) in enumerate(zip(axes, ["T_mean", "RH_mean", "x_g_per_kg"])):
        a.set_ylabel("室名")
        a.tick_params(labelleft=True)
        a.set_yticks(range(13), rooms)
        a.set_ylim(12.7, -1.55)
        a.set_xlabel(["週平均室温 [℃]", "週平均相対湿度 [%]", "週平均重量絶対湿度 [g/kg(DA)]"][j])
        a.grid(axis="x", alpha=.24)
        for i, z in enumerate(room_values(period, metric)):
            low, med, high = np.percentile(z, [10, 50, 90], axis=1)
            y = np.arange(13) + (i-.5)*.35
            a.hlines(y, low, high, colors=colors[i], lw=2.3)
            a.scatter(med, y, s=34, color=colors[i], label=names[i], zorder=3)
        if j == 0:
            a.legend(loc="upper center", ncol=2, fontsize=10)
        else:
            a.text(.5, .96, "点は中央値、線は第10〜90百分位", transform=a.transAxes,
                   ha="center", fontsize=10)
    save(fig, ["winter-rooms.png", "summer-rooms.png"][w])

fig, axes = panels("温度・湿度の閾値を外れた時間　｜　各室の平均時間 [h/週]", height=6.3)
for a, period, cols, labels in zip(axes, periods,
        [["T_lt18_h", "RH_lt40_h"], ["T_gt28_h", "RH_gt60_h"]],
        [["18℃未満", "40%未満"], ["28℃超", "60%超"]]):
    z = np.column_stack([room_values(period, k).mean(2).T for k in cols])
    ticks = [s+"\n"+l for l in labels for s in ["③P", "⑤P"]]
    cells(a, z, ".0f", "YlGnBu", 0, 168, ticks, rooms)
    a.set(title=period, ylabel="室名")
save(fig, "thresholds.png")

fig, axes = panels("LDと他室の室温差　｜　毎時の絶対差を週内・全条件で平均", height=5.8, sharey=True)
for a, period in zip(axes, periods):
    z = room_values(period, "abs_T_gap_LD").mean(2)[:, 1:]
    a.set_ylabel("比較対象室")
    a.tick_params(labelleft=True)
    a.set_yticks(range(12), rooms[1:])
    a.set_ylim(11.7, -1.6)
    a.set(title=period, xlabel="LDとの温度差 [℃]", xlim=(0, 8))
    a.hlines(range(12), z[0], z[1], lw=3, color="#b5c4cf")
    for i in range(2):
        a.scatter(z[i], range(12), color=colors[i], s=52, label=names[i], zorder=3)
    a.legend(loc="upper center", ncol=2, fontsize=10)
    assert z.max() < 8
save(fig, "room-gap.png")

fig, axes = panels("最暑週の寝室　｜　週平均室温と湿度の関係", height=4.7)
for j, (a, field) in enumerate(zip(axes, ["RH_mean", "x_g_per_kg"])):
    for i in range(2):
        x = room_values("最暑週", "T_mean")[i, rooms.index("寝室")]
        y = room_values("最暑週", field)[i, rooms.index("寝室")]
        a.scatter(x, y, color=colors[i], alpha=.65, s=23, label=names[i])
    a.set(xlabel="週平均室温 [℃]", ylabel=["相対湿度 [%]", "重量絶対湿度 [g/kg(DA)]"][j])
axes[0].legend(loc="best", fontsize=10)
save(fig, "moisture.png")

fig, axes = panels("補足検証　｜　電力モデルの適用範囲と連成計算の収束", height=4.7)
a, b = axes
events = read("warnings.csv")
ordered = sorted(ext, key=lambda r: float(r["max_out_of_range_T_C"]))
for i, hour in enumerate(["00:00", "01:00"]):
    by_id = {r["case_id"]: float(r["hall_C"]) for r in events if r["hour"].endswith(hour)}
    a.scatter(range(1, 11), [by_id.get(r["case_id"], np.nan) for r in ordered],
              label="5月30日 "+hour, color=colors[i], s=52)
a.axhline(35, color=ink, ls="--")
a.set(title="冷房時の吸込温度　全13時間", ylabel="2階ホールの室温 [℃]",
      xlabel="最高吸込温度の低い順（対象10条件）", xticks=range(1, 11), ylim=(34.5, 41))
a.legend(loc="upper left", fontsize=10)
trace = read("fan_convergence.csv")
b.plot([int(r["inner_iteration"]) for r in trace], [float(r["signed_change_K"]) for r in trace],
       lw=2.2, color=colors[0], label="修正前のAC出口")
b.axhline(.001, color=ink, ls="--", label="収束基準 0.001 K")
b.scatter([84], [.000885], color=colors[1], s=60, zorder=4, label="検証版の第84反復")
b.axvline(73, color=colors[1], lw=1, ls=":")
b.set(title="暖房時の温度変化　2月11日7時", xlabel="内側反復回数", ylabel="温度変化 [K]（対数軸）",
      yscale="log", ylim=(.00055, .35))
b.legend(fontsize=10, loc="upper right")
save(fig, "checks.png")


def plot_layers():
    mpl.rcParams["font.size"] = 11
    from matplotlib.patches import Patch

    rows = read("layers.csv")
    palette = {"せっこうボード": "#9babba", "中空層": "#e1ebf0", "グラスウール": "#eeb75d",
               "合板": "#a16e4c", "押出法": "#68bfb9", "通気層": "#c9deee", "木片セメント板": "#415976"}
    fig, axes = plt.subplots(2, 1, figsize=(11, 7.8))
    fig.subplots_adjust(left=.14, right=.97, top=.85, bottom=.085, hspace=.46)
    fig.legend(handles=[Patch(color=c, label="XPS" if k == "押出法" else k)
                        for k, c in palette.items()], loc="upper center", ncol=7, frameon=False,
               columnspacing=1.1, handlelength=1.2, fontsize=10)
    for ax, part, end in zip(axes, ["外壁", "天井"], ["外気", "小屋裏"]):
        for y, ua in enumerate(U):
            pos = 0
            for r in rows:
                if r["part"] != part or r["section"] != "1" or float(r["ua"]) != ua:
                    continue
                width = float(r["mm"])
                color = next(c for k, c in palette.items() if k in r["material"])
                ax.barh(y, width, left=pos, height=.68, color=color, edgecolor="white")
                if width >= 40:
                    ax.text(pos + width / 2, y, f"{width:g}", ha="center", va="center", color="#132b39")
                pos += width
            ax.text(pos + 5, y, f"{pos:g} mm", va="center", color="#415976", fontsize=10)
        ax.set(ylabel="UA [W/(m²·K)]", yticks=range(5), yticklabels=[f"{u:.2f}" for u in U], xlim=(0, 465))
        ax.set_title(f"{part}の一般部　｜　室内側 → {end}側", loc="left", pad=10, weight="bold")
        ax.set_xlabel("室内側からの距離 [mm]")
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#e0e7ed")
        ax.tick_params(length=0, pad=6)
    save(fig, "layers.png")


plot_layers()

# Comparison used in Table 6-2, at G2 in both seasons.
comparison_ids = ["03P_g4_eta10_x2", "03P_g5_eta10_x2", "05P_extra_eta10_x0.5"]
climate = {(r["case_id"], r["period"], r["room"]): r for r in weeks}
fig, axes = plt.subplots(2, 3, figsize=(15, 10), sharey=True, layout="constrained")
fig.suptitle("G2　個別空調の2基準と全館空調の最小電力量条件　｜　13室の週平均", fontsize=16)
for w, period in enumerate(periods):
    for j, metric in enumerate(["T_mean", "RH_mean", "x_g_per_kg"]):
        ax = axes[w, j]
        for i, cid in enumerate(comparison_ids):
            values = [float(climate[cid, period, room][metric]) for room in rooms]
            ax.scatter(values, np.arange(13)+(i-1)*.22, marker=["o","s","D"][i],
                       color=["#185c91","#00927d","#c54a20"][i], s=32,
                       label=["③P 等級4", "③P 等級5", "⑤P UA 0.20"][i])
        ax.tick_params(labelleft=True)
        ax.set(ylabel="室名", yticks=range(13), yticklabels=rooms, ylim=(12.6,-1.7),
               title=period, xlabel=["週平均室温 [℃]", "週平均相対湿度 [%]", "週平均重量絶対湿度 [g/kg(DA)]"][j])
        ax.grid(color="#dce5e9", lw=.7)
        ax.set_axisbelow(True)
        ax.legend(ncol=3, loc="upper center", frameon=False, fontsize=9,
                  handletextpad=.1, columnspacing=.7)
save(fig, "grade-climate.png")
