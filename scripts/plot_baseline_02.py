"""Overlay fixed-C case ② benchmarks on the annual contours for cases ① and ⑤."""
import csv

import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.lines import Line2D
import numpy as np

from plot_annual_contours import (
    ROOT, C, CASES, METRICS, INK, MUTED, bilinear, colorbar, panel, read_data, save,
)

REF_C = 0.59
TARGET_CASES = ("①", "⑤")
GRADE_STYLES = (
    ("#c2194b", "-"),
    ("#24202d", (0, (5, 2))),
    ("#0060aa", (0, (3, 1.5, 1, 1.5))),
    ("#a64a00", (0, (1, 1.55))),
)

def main():
    plt.rcParams.update({"font.family":"Noto Sans CJK JP","font.size":10,
                         "text.color":INK,"axes.labelcolor":INK,"axes.titlecolor":INK,
                         "xtick.color":MUTED,"ytick.color":MUTED,"axes.unicode_minus":False})
    data = read_data()
    dest = ROOT / "comparison/baseline-02"
    dest.mkdir(exist_ok=True)
    baseline_ua, source = data["②"]
    c_idx = C.tolist().index(REF_C)
    audit = []
    for key, (title, _, step) in METRICS.items():
        bench = source[key][::-1, c_idx]
        limits = np.arange(0, (np.ceil(max(data[s][1][key].max() for s in data) / step) + 1) * step, step)
        fig = plt.figure(figsize=(12.5,5.25), dpi=143)
        grid = fig.add_gridspec(1,3,left=.080,right=.974,bottom=.305,top=.765,
                               width_ratios=[1,1,.94],wspace=.40)
        fig.text(.080,.939,title,fontsize=22,weight="bold")
        fig.text(.080,.882,f"② 個別空調・床断熱（C＝{REF_C:.2f} cm²/m²）を基準に、①・⑤と比較",fontsize=11,color=MUTED)
        matches = {}
        ranges = {}
        for i,s in enumerate(TARGET_CASES):
            ax = fig.add_subplot(grid[0,i])
            ua, values = data[s]
            z = values[key]
            cf = panel(ax,ua,z,limits)
            ax.set_ylim(ua[0], ua[-1])
            ax.set_yticks(ua)
            ax.set_title(f"{s} {CASES[s][0]} ／ {CASES[s][1]}",loc="left",pad=12,fontsize=12)
            xx = np.unique(np.r_[C, np.linspace(C[0], C[-1], 301)])
            yy = np.unique(np.r_[ua, np.linspace(ua[0], ua[-1], 201)])
            dense = bilinear(C, ua, z, xx, yy)
            matches[s] = []
            ranges[s] = (z.min(),z.max())
            for grade,(value,(color,style)) in enumerate(zip(bench,GRADE_STYLES),start=4):
                status = "一致線あり" if z.min() < value < z.max() else (
                    "基準より高い" if value < z.min() else "基準より低い" if value > z.max() else "計算範囲の境界で一致"
                )
                matches[s].append(status)
                audit.append([key,title,grade,baseline_ua[7-grade],REF_C,float(value),s,float(z.min()),float(z.max()),status])
                if status in ("一致線あり","計算範囲の境界で一致"):
                    lines=ax.contour(xx,yy,dense,levels=[value],colors=[color],linestyles=[style],
                                     linewidths=2.05,zorder=9)
                    lines.set_path_effects([patheffects.withStroke(linewidth=4.2,foreground="white")])
                    assert any(len(segment)>1 for segment in lines.allsegs[0]),(s,key,grade)
            if not any(t in ("一致線あり","計算範囲の境界で一致") for t in matches[s]):
                ax.text(.49,.61,"一致線なし",transform=ax.transAxes,ha="center",va="center",zorder=15,
                        fontsize=10,bbox=dict(boxstyle="round,pad=.36",facecolor="white",edgecolor="#d3dde5",alpha=.96))
        colorbar(fig,cf,fig.add_axes([.08,.168,.574,.027]),limits,horizontal=True)
        tab = fig.add_subplot(grid[0,2])
        tab.set_axis_off()
        tab.set_xlim(0,1)
        tab.set_ylim(0,1)
        tab.text(0,1.075,"②の基準値",fontsize=12,weight="bold",va="center")
        for x,t,al in ((0.14,"等級","left"),(.63,"kWh/年","right"),(.77,"①","center"),(.93,"⑤","center")):
            tab.text(x,.91,t,ha=al,fontsize=9.5,color=MUTED)
        tab.hlines(.867,0,1,color="#abb9c3",linewidth=.8)
        for i,(value,(color,style)) in enumerate(zip(bench,GRADE_STYLES)):
            y=.77-i*.143
            tab.add_line(Line2D([.0,.107],[y,y],color=color,linestyle=style,linewidth=2.2))
            tab.text(.14,y,f"等級{i+4}",va="center",fontsize=10)
            tab.text(.63,y,f"{value:,.0f}",ha="right",va="center",fontsize=10)
            for s,x in [("①",.77),("⑤",.93)]:
                tab.text(x,y,"あり" if matches[s][i] != "基準より高い" and matches[s][i] != "基準より低い" else "なし",
                         ha="center",va="center",fontsize=9)
        tab.hlines(.27,0,1,color="#abb9c3",linewidth=.8)
        tab.text(0,.205,"①・⑤の計算範囲（kWh/年）",fontsize=9,color=MUTED,va="center")
        for i,s in enumerate(TARGET_CASES):
            lo,hi = ranges[s]
            tab.text(0,.118-i*.095,f"{s}  {lo:,.0f} ～ {hi:,.0f}",fontsize=9.4,va="center")
        fig.text(.08,.058,"太線＝②と同じ値になる条件　｜　● 計算点　｜　計算点間のみ双線形補間",fontsize=9.5,color=MUTED)
        save(fig,dest/f"{key}.png")
    with (dest/"benchmark.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(["指標ID","指標","②の断熱等級","②のUA値 [W/(m²·K)]","②のC値 [cm²/m²]",
                         "②の基準値 [kWh/年]","比較方式","比較方式の最小値 [kWh/年]","比較方式の最大値 [kWh/年]","判定"])
        writer.writerows(audit)

if __name__ == "__main__":
    main()
