"""Regenerate the published annual line charts with zero-based y axes."""
import matplotlib.pyplot as plt
import numpy as np

from plot_annual_contours import C, CASES, ROOT, read_data, save

DIRS = {
    '①': ('reports','annual_load_by_c_value.png','electricity_by_c.png'),
    '②': ('individual-ac','annual_load_lines.png','annual_electricity_lines.png'),
    '③': ('individual-ac-foundation','annual_load_lines.png','annual_electricity_lines.png'),
}
GROUPS = (
    [('暖房顕熱負荷','heating'),('冷房負荷（顕熱＋潜熱）','cooling'),('暖冷房合計負荷','total')],
    [('空調消費電力量','electricity')],
)

def main():
    plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':10})
    data=read_data()
    for case,(d,load,power) in DIRS.items():
        _, measures=data[case]
        for group, filename in zip(GROUPS,(load,power)):
            maximum=14000 if len(group)==3 else 4000
            assert all(z[metric].max() <= maximum for _,z in data.values() for _,metric in group)
            fig,axes=plt.subplots(1,len(group),figsize=(11.4 if len(group)==3 else 7.2,4.1),squeeze=False)
            fig.subplots_adjust(left=.083 if len(group)>1 else .14,right=.975,bottom=.28,top=.76,wspace=.33)
            fig.suptitle(f'{case} {CASES[case][0]} ／ {CASES[case][1]}',fontsize=16,weight='bold',y=.96)
            for ax,(title,metric) in zip(axes[0],group):
                for grade,v,color,marker in zip(range(4,8),measures[metric][::-1],['#8b2450','#94501f','#00668e','#287759'],['o','s','^','D']):
                    ax.plot(C,v,color=color,marker=marker,markersize=4,lw=1.6,label=f'等級{grade}')
                ax.set(xlim=(0,4.74),ylim=(0,maximum),xlabel='C値 [cm²/m²]',ylabel='kWh/年',title=title)
                ax.set_xticks([0,.59,1.19,2.37,4.74])
                ax.set_yticks(np.arange(0,maximum+1,2000 if maximum==14000 else 1000))
                ax.grid(axis='y',alpha=.30)
                ax.spines[['top','right']].set_visible(False)
                assert ax.get_ylim()[0]==0
            fig.legend(*axes[0,0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.5,.045))
            save(fig,ROOT/d/filename)

if __name__=='__main__':
    main()
