"""Gera a comparação da ADULT a partir dos CSVs de corpus.jl."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

RESULTS = Path(__file__).resolve().parent / "results"


def read_csv(name):
    with (RESULTS / name).open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def plot(repetitions):
    summary = read_csv(f"corpus_resumo_{repetitions}x.csv")
    populations = read_csv(f"corpus_populacoes_{repetitions}x.csv")
    sample = [row for row in populations if row["n_treino"] == "325"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.7))
    fig.subplots_adjust(left=.09, right=.98, bottom=.19, top=.73, wspace=.36)
    fig.text(.07, .94, "Quão bem a amostra estima a unicidade na ADULT?",
             fontsize=17, fontweight="bold", color="#18374b")
    fig.text(.07, .865, f"ADULT   ·   32.561 registros   ·   50 combinações de atributos   ·   {repetitions} ensaios locais por condição",
             fontsize=10, color="#405661")
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#dce3e5", linewidth=.7)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=5)
    left.set_title("Unicidade com 1% de treino", loc="left", fontsize=12)
    left.plot([0, 1], [0, 1], color="#758997", linestyle="--", linewidth=1,
              label="Estimativa igual à observação")
    left.scatter([float(r["observada"]) for r in sample],
                 [float(r["estimativa_media"]) for r in sample],
                 s=30, alpha=.72, color="#087f79", edgecolors="white", linewidths=.4)
    limit = min(1, max(max(float(r[k]) for k in ("observada", "estimativa_media")) for r in sample) + .05)
    left.set(xlim=(-.02, limit), ylim=(-.02, limit), xlabel="Unicidade observada", ylabel="Unicidade estimada")
    left.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    left.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    left.legend(frameon=False, loc="upper left", fontsize=8)
    right.set_title("Erro absoluto médio nas 50 combinações", loc="left", fontsize=12)
    for key, label, color, style in [
        ("mae", "Reprodução", "#087f79", "o-"),
        ("mae_artigo", "Artigo · Tabela 1", "#a5561d", "s--"),
    ]:
        right.plot([100 * float(r[key]) for r in summary], style, label=label, color=color, linewidth=1.8)
    right.set_xticks(range(5), ["100%", "10%", "5%", "1%", "0,5%"])
    right.set(xlabel="Fração usada no treino", ylabel="Erro em pontos percentuais", ylim=(0, None))
    right.legend(frameon=False, fontsize=9)
    fig.savefig(RESULTS / f"adult_{repetitions}x.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ensaios", nargs="?", type=int, default=3)
    plot(parser.parse_args().ensaios)
