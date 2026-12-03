"""Executa 50 processos Julia independentes e preserva resultados completos."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--julia", default="julia")
    parser.add_argument("--processos", type=int, default=3)
    args = parser.parse_args()
    def run(pop):
        output = ROOT / "results" / "academico" / "individual" / f"p{pop}.csv"
        if output.is_file():
            return
        subprocess.run([args.julia, "--startup-file=no", "--project=.", "estudo/individual.jl", str(pop)],
                       cwd=ROOT, check=True)
    with ThreadPoolExecutor(max_workers=args.processos) as pool:
        list(pool.map(run, range(1, 51)))

if __name__ == "__main__":
    main()
