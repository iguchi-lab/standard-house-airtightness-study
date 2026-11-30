"""Show the range of case ② values over all six C levels on cases ① and ⑤."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import StrMethodFormatter
import numpy as np

from plot_annual_contours import (
    ROOT, C, CASES, METRICS, INK, MUTED, bilinear, panel, read_data, save,
)

REF_C = 0.59
TARGET = ("①", "⑤")
GRADES = (4, 5, 6, 7)
COLORS = ("#b62c55", "#6c4298", "#0878a2", "#247d65")
ROOT_OUT = ROOT / "comparison/baseline-02/bands"

def grade_value(value, digits=0):
    return f"{value:,.{digits}f}"

def status(values, z):
    return "なし" if max(values) < z.min() or min(values) > z.max() else (
        "6水準すべて" if all(z.min() <= v <= z.max() for v in values) else "一部の水準"
    )

def overlap_count(values, z):
    return int(np.count_nonzero((values >= z.min()) & (values <= z.max())))

def title_block(fig, text, sub):
    fig.text(.078,.94,text,fontsize=22,weight="bold")
    fig.text(.078,.886,sub,fontsize=10.8,color=MUTED)

def contours(metric, label, step, d, baseline):
    fig = plt.figure(figsize=(13.1,7.4))
    title_block(fig, label, "②の等級別の負荷・電力量の幅を、①・⑤のC値–UA値平面に投影")
    grid=fig.add_gridspec(2,4,left=.083,right=.976,top=.758,bottom=.144,wspace=.32,hspace=.46)
    ref_idx=C.tolist().index(REF_C)
    for i,case in enumerate(TARGET):
        ua,data=d[case]
        z=data[metric]
        xx=np.unique(np.r_[C,np.linspace(C[0],C[-1],291)])
        yy=np.unique(np.r_[ua,np.linspace(ua[0],ua[-1],161)])
        dense=bilinear(C,ua,z,xx,yy)
        levels=np.arange(0,(np.ceil(z.max()/step)+1)*step,step)
        for j,(grade,values,color) in enumerate(zip(GRADES,baseline,COLORS)):
            ax=fig.add_subplot(grid[i,j])
            cf=panel(ax,ua,z,levels)
            cf.set_visible(False)
            ax.set_facecolor("#edf1f4")
            ax.set_ylim(ua[0],ua[-1])
            ax.set_yticks(ua)
            ax.set_xticks([0,1.19,2.37,4.74],["0","1.19","2.37","4.74"])
            if j:
                ax.set_ylabel("")
                ax.tick_params(labelleft=False)
            if i==0:
                ax.set_xlabel("")
                ax.tick_params(labelbottom=False)
            lo,hi=values.min(),values.max()
            ax.set_title(f"② 等級{grade}  |  {grade_value(lo)}–{grade_value(hi)}",
                         fontsize=9.5,loc="left",pad=7,color=INK)
            n=overlap_count(values,z)
            if n:
                clipped=(max(lo,z.min()),min(hi,z.max()))
                if clipped[0]<clipped[1]:
                    ax.contourf(xx,yy,dense,levels=clipped,colors=[color],alpha=.6,zorder=4)
                for limit in (lo,hi):
                    if z.min()<limit<z.max():
                        ax.contour(xx,yy,dense,levels=[limit],colors=[color],linewidths=.9,zorder=6)
                ref=values[ref_idx]
                interior=sorted({v for v in values if lo < v < hi and z.min() < v < z.max() and v != ref})
                if interior:
                    ax.contour(xx,yy,dense,levels=interior,colors=[color],linewidths=.55,alpha=.55,zorder=5)
                if z.min()<ref<z.max():
                    line=ax.contour(xx,yy,dense,levels=[ref],colors=[color],linestyles="--",linewidths=1.5,zorder=7)
                    line.set_path_effects([patheffects.withStroke(linewidth=2.8,foreground="white")])
            else:
                ax.text(.50,.55,"帯なし",transform=ax.transAxes,ha="center",va="center",
                        zorder=15,bbox=dict(boxstyle="round,pad=.26",facecolor="white",edgecolor="#d3dde5"))
            ax.text(.965,.93,f"{n}/6 水準が一致可能",transform=ax.transAxes,ha="right",va="top",fontsize=8,
                    zorder=15,bbox=dict(boxstyle="round,pad=.22",facecolor="white",edgecolor="none",alpha=.94))
        y= .828 if i==0 else .460
        fig.text(.083,y,f"{case} {CASES[case][0]} ／ {CASES[case][1]}  |  計算範囲 {grade_value(z.min())}–{grade_value(z.max())} kWh/年",
                 fontsize=10.5,weight="bold")
    fig.legend(handles=[Patch(facecolor="#8261a0",alpha=.60,label="②の6水準の最小〜最大値に入る領域"),
                        Line2D([0],[0],color="#513576",ls="--",label="②のC＝0.59と一致"),
                        Line2D([0],[0],marker="o",color="none",mec="white",mfc=INK,label="①・⑤の計算点")],
               loc="lower left",bbox_to_anchor=(.073,.028),frameon=False,ncol=3,fontsize=9)
    save(fig,ROOT_OUT/f"{metric}.png")

def bars(metric,label,d,baseline):
    fig,ax=plt.subplots(figsize=(10.85,4.88))
    fig.subplots_adjust(left=.18,right=.94,bottom=.275,top=.80)
    title_block(fig,label,"②の基準値の帯と①・⑤の計算範囲は重ならないため、C値–UA値平面上の帯はなし")
    ref_idx=C.tolist().index(REF_C)
    for i,(grade,values,color) in enumerate(zip(GRADES,baseline,COLORS)):
        ax.hlines(i,values.min(),values.max(),color=color,lw=9,alpha=.62)
        ax.scatter(values,i+np.zeros(len(values)),s=20,c=color,edgecolor="white",linewidth=.45,zorder=4)
        ax.scatter(values[ref_idx],i,marker="D",s=42,c=color,edgecolor="white",linewidth=.9,zorder=5)
    for i,case in enumerate(TARGET,start=4):
        z=d[case][1][metric].ravel()
        ax.hlines(i,z.min(),z.max(),color="#536778",lw=9,alpha=.66)
        ax.scatter(z,i+np.zeros(len(z)),s=11,c="#31475b",alpha=.72,zorder=3)
    ax.set_yticks(range(6),[f"② 等級{g}" for g in GRADES]+["① 全館・基礎","⑤ 全館・全熱交換"])
    ax.set_ylim(5.52,-.52)
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("kWh/年")
    ax.set_xlim(left=0)
    assert ax.get_xlim()[0] == 0
    ax.set_axisbelow(True)
    ax.grid(axis="x",color="#cbd4de",alpha=.7)
    for s in ("top","right","left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y",length=0)
    fig.legend(handles=[Line2D([0],[0],marker="o",color="#526579",lw=0,label="計算値"),
                        Line2D([0],[0],marker="D",color="#526579",lw=0,label="②のC＝0.59"),
                        Line2D([0],[0],color="#526579",lw=5,alpha=.65,label="計算値の最小〜最大")],
               loc="lower left",bbox_to_anchor=(.17,.035),frameon=False,ncol=3,fontsize=9)
    save(fig,ROOT_OUT/f"{metric}.png")

def main():
    plt.rcParams.update({"font.family":"Noto Sans CJK JP","font.size":10,
                         "text.color":INK,"axes.labelcolor":INK,"axes.titlecolor":INK,
                         "xtick.color":MUTED,"ytick.color":MUTED,"axes.unicode_minus":False})
    ROOT_OUT.mkdir(exist_ok=True)
    datasets=read_data()
    baseline_ua,data=datasets["②"]
    assert list(C)==[0,.3,.59,1.19,2.37,4.74]
    rows=[]
    for metric,(label,_,step) in METRICS.items():
        base=data[metric][::-1]
        counts=np.array([[overlap_count(v,datasets[s][1][metric]) for v in base] for s in TARGET])
        if np.any(counts):
            contours(metric,label,step,datasets,base)
        else:
            assert all(v.max()<datasets[s][1][metric].min() for v in base for s in TARGET)
            bars(metric,label,datasets,base)
        print(metric,counts.tolist())
        for grade,v in zip(GRADES,base):
            stats=[]
            for s in TARGET:
                z=datasets[s][1][metric]
                stats.extend([status(v,z),overlap_count(v,z),z.min(),z.max()])
            rows.append([metric,label,grade,baseline_ua[7-grade],*v,v.min(),v.max(),*stats])
    with (ROOT_OUT/"benchmark_ranges.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["指標ID","指標","②の等級","②のUA値 [W/(m²·K)]",
                    *[f"② C={c:.2f} [kWh/年]" for c in C],"②最小 [kWh/年]","②最大 [kWh/年]",
                    *[s+t for s in TARGET for t in ("の判定","の一致可能水準数","の最小 [kWh/年]","の最大 [kWh/年]")]])
        w.writerows(rows)

if __name__=="__main__":
    main()
