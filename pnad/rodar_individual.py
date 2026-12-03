import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--julia", default="julia")
parser.add_argument("--processos", type=int, default=3)
parser.add_argument("--projecoes", nargs="+", type=int, choices=range(1,51), metavar="ID")
args = parser.parse_args()
def execute(i):
    if not (root/"results/pnad/individual"/f"p{i}.csv").exists():
        subprocess.run([args.julia, "--startup-file=no", "--project=.", "pnad/individual.jl", str(i)], cwd=root, check=True)
with ThreadPoolExecutor(max_workers=args.processos) as pool:
    list(pool.map(execute, args.projecoes or range(1, 51)))
