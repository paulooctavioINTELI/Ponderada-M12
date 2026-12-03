"""Visualização das estimativas agregadas e das contagens diretamente observadas."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[1]
out = root/'results/pnad'
def read(name):
    with (out/name).open() as f:
        return list(csv.DictReader(f))
pop = [r for r in read('populacao.csv') if r['renda']=='0'][::-1]
sub = [r for r in read('por_projecao.csv') if r['n']=='2023' and r['renda']=='0']
fig, (ax,bx) = plt.subplots(1,2,figsize=(10.4,4.2),constrained_layout=True)
x = np.arange(len(pop))
est = np.array([float(r['mae'])*100 for r in pop])
bounds = np.array([[float(r[k])*100 for r in pop] for k in ('ic95_inf','ic95_sup')])
ax.errorbar(x,est,yerr=(est-bounds[0],bounds[1]-est),fmt='o',color='#035c70',capsize=4)
ax.set(xticks=x,xticklabels=['325','1.011','2.023','10.115','20.231','202.311'],xlabel='Registros de treino',ylabel='Erro absoluto médio (p.p.)',title='Erro em 50 projeções')
ax.set_ylim(bottom=0)
ax.grid(axis='y',alpha=.22)
bx.plot([0,100],[0,100],'--',color='#52606d',lw=1,label='Concordância exata')
bx.scatter([float(r['observada'])*100 for r in sub],[float(r['estimada'])*100 for r in sub],color='#035c70',alpha=.7,s=22,label='Projeção')
bx.set(xlabel='Unicidade observada (%)',ylabel='Unicidade estimada (%)',title='Treino com 1% do arquivo',xlim=(-2,102),ylim=(-2,102),aspect='equal')
bx.legend(frameon=False,fontsize=8)
for panel in (ax,bx):
    panel.spines[['top','right']].set_visible(False)
fig.savefig(out/'resultado.png',dpi=180)
