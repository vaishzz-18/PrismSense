"""Plot recorded measurements only. Install requirements-plots.txt."""
from pathlib import Path
import csv,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'results/figures'
out.mkdir(parents=True,exist_ok=True)
b=json.loads((ROOT/'results/benchmark.json').read_text(encoding='utf-8-sig'))
modes=['baseline','hybrid']
acc=[]
for mode in modes:
    with (ROOT/f'results/synthetic_heldout_{mode}.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=[r for r in csv.DictReader(f) if r['primary_match'] in ('True','False')]
    acc.append(100*sum(r['primary_match']=='True' for r in rows)/len(rows))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'})
colors=['#52768a','#16617a']
fig,ax=plt.subplots(figsize=(6.5,4.1),layout='constrained')
bars=ax.bar(modes,acc,color=colors,width=.55)
ax.set(ylim=(0,105),ylabel='Primary colour match (%)',title='Held-out synthetic images (n = 10)')
ax.bar_label(bars,fmt='%.0f%%',padding=4)
ax.set_axisbelow(True); ax.grid(axis='y',alpha=.2)
fig.savefig(out/'primary-accuracy.png',dpi=220); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4.2),layout='constrained')
for i,mode in enumerate(modes):
    vals=[b[mode][k]*1000 for k in ('mean','median','p95')]
    bars=ax.bar([j+(i-.5)*.34 for j in range(3)],vals,width=.32,color=colors[i],label=mode)
    ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=9)
ax.set_xticks(range(3),['Mean','Median','P95'])
ax.set(ylabel='Latency (ms)',title='CPU pipeline latency (40 synthetic images)')
ax.set_ylim(0,max(b[m]['p95']*1000 for m in modes)*1.25)
ax.legend(); ax.set_axisbelow(True); ax.grid(axis='y',alpha=.2)
fig.savefig(out/'latency.png',dpi=220); plt.close(fig)
print('Figures saved to',out)

