"""Gera a figura da comparação quantitativa após analisar.py."""
import csv
import io
import zipfile

import numpy as np
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

OUT = Path(__file__).resolve().parents[1] / "results" / "academico"


def select(name, **conditions):
    with (OUT / name).open() as file:
        return [r for r in csv.DictReader(file) if all(r[k]==v for k,v in conditions.items())]


def main():
    summary = select("comparacao_tabela1.csv", analise="principal")
    populations = select("populacoes.csv", analise="principal", n_treino="325")
    fig, (a,b) = plt.subplots(1,2,figsize=(10.8,4.8))
    fig.subplots_adjust(left=.075,right=.985,bottom=.23,top=.74,wspace=.31)
    fig.text(.075,.91,"Estimação da unicidade populacional na ADULT",size=17,weight="bold",color="#183849")
    fig.text(.075,.83,"50 combinações de atributos   ·   100 repetições por fração   ·   população de 32.561 registros",
             size=10,color="#49616e")
    for ax in (a,b):
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y",color="#dce3e5",linewidth=.65)
        ax.set_axisbelow(True)
    a.set_title("Erro absoluto médio",loc="left",size=12)
    mae = [100*float(r["mae"]) for r in summary]
    lo = [v-100*float(r["ic95_mc_inf"]) for v,r in zip(mae,summary)]
    hi = [100*float(r["ic95_mc_sup"])-v for v,r in zip(mae,summary)]
    a.errorbar(range(5),mae,yerr=[lo,hi],fmt="o-",color="#087d70",capsize=4,label="Reprodução · IC Monte Carlo de 95%")
    a.plot(range(5),[100*float(r["mae_artigo"]) for r in summary],"s--",color="#9f5628",label="Artigo · Tabela 1")
    a.set(xticks=range(5),xticklabels=["100%","10%","5%","1%","0,5%"],xlabel="Fração disponível para treino",
          ylabel="Erro em pontos percentuais",ylim=(0,None))
    a.legend(loc="lower left",frameon=False,fontsize=8)
    b.set_title("Unicidade com 1% de treino",loc="left",size=12)
    obs=[float(r["observada"]) for r in populations]
    est=[float(r["estimativa_media"]) for r in populations]
    ceiling=max(obs+est)+.04
    b.plot([0,ceiling],[0,ceiling],"--",color="#839299",linewidth=1,label="Igualdade")
    b.scatter(obs,est,s=26,color="#087d70",alpha=.75,edgecolors="white",linewidths=.4)
    b.set(xlabel="Observada na população",ylabel="Média estimada",xlim=(-.02,ceiling),ylim=(-.02,ceiling))
    b.xaxis.set_major_formatter(PercentFormatter(1,0))
    b.yaxis.set_major_formatter(PercentFormatter(1,0))
    b.legend(frameon=False,loc="upper left",fontsize=8)
    fig.text(.075,.04,"As barras quantificam a variação da simulação local para as 50 combinações fixadas.",size=9,color="#455f6b")
    fig.savefig(OUT/"comparacao_adult.png",dpi=180)
    plt.close(fig)

def plot_individual():
    grid = np.linspace(0,1,201)
    curves = []
    fig,(left,right) = plt.subplots(1,2,figsize=(10.8,4.8))
    fig.subplots_adjust(left=.075,right=.97,bottom=.23,top=.74,wspace=.36)
    fig.text(.075,.91,"Risco individual de unicidade na ADULT",size=17,weight="bold",color="#183849")
    fig.text(.075,.83,"325 registros de treino e 1.000 registros de teste por combinação",size=10,color="#49616e")
    with zipfile.ZipFile(OUT/"dados_de_execucao.zip") as archive:
        for pop in range(1,51):
            with archive.open(f"individual/p{pop}.csv") as member:
                rows=list(csv.DictReader(io.TextIOWrapper(member)))
            scores=np.array([float(r["risco"]) for r in rows])
            truth=np.array([int(r["frequencia_real"])==1 for r in rows])
            if truth.all() or not truth.any():
                continue
            order=np.argsort(-scores,kind="stable")
            last=np.r_[np.diff(scores[order])!=0,True]
            fpr=np.r_[0,np.cumsum(~truth[order])[last]/sum(~truth)]
            tpr=np.r_[0,np.cumsum(truth[order])[last]/sum(truth)]
            curves.append(np.interp(grid,fpr,tpr))
            left.plot(fpr,tpr,color="#73aaa4",alpha=.20,linewidth=.8)
    left.plot([0,1],[0,1],"--",color="#839299",linewidth=1)
    left.plot(grid,np.mean(curves,axis=0),color="#087d70",label=f"Média de {len(curves)} curvas",linewidth=2)
    left.set(xlim=(0,1),ylim=(0,1.015),xlabel="Taxa de falsos positivos",ylabel="Taxa de verdadeiros positivos")
    left.set_title("Discriminação · política principal",loc="left",fontsize=12)
    left.legend(frameon=False,loc="lower right",fontsize=8)
    variants=[("principal","Primeiro posto inédito","#087d70","o"),
              ("ultimo_posto","Último posto observado","#9f5628","s"),
              ("somente_vistos","Apenas categorias vistas","#55677a","^")]
    for variant,label,color,marker in variants:
        row,=select("risco_resumo.csv",variante=variant)
        right.plot(range(3),[float(row[f"fdr_agrupada_{v}"]) for v in (90,95,99)],
                   marker=marker,color=color,label=label)
    right.set_xticks(range(3),["90%","95%","99%"])
    right.set(xlabel="Limiar do risco previsto",ylabel="Proporção de falsos entre os positivos",ylim=(0,None))
    right.yaxis.set_major_formatter(PercentFormatter(1))
    right.set_title("Falsas descobertas agrupadas",loc="left",fontsize=12)
    right.legend(frameon=False,fontsize=8)
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y",color="#dce3e5",linewidth=.65)
        ax.set_axisbelow(True)
    fig.text(.075,.04,"A restrição a categorias vistas altera a composição do teste. Cada curva clara representa uma combinação.",
             size=9,color="#455f6b")
    fig.savefig(OUT/"risco_individual.png",dpi=180)
    plt.close(fig)

if __name__=="__main__":
    main()
    plot_individual()
