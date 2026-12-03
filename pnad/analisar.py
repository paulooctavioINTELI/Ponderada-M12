"""Audita os resultados a partir dos microdados e dos ensaios em disco ou ZIP."""
import argparse
import csv
import hashlib
import io
import sys
import zipfile
from collections import Counter
from operator import itemgetter
from pathlib import Path
from statistics import mean, stdev

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "estudo"))
from analisar import auc, interval

OUT = ROOT / "results/pnad"
N = 202311
SIZES = [N, N//10, N//20, N//100, N//200, 325]

def read(path):
    path = OUT/path
    if path.is_file():
        with path.open() as f:
            return list(csv.DictReader(f))
    with zipfile.ZipFile(OUT/'ensaios.zip') as z:
        with z.open(path.relative_to(OUT).as_posix()) as raw:
            return list(csv.DictReader(io.TextIOWrapper(raw)))

def write(name, rows):
    dst = OUT/name
    temp = dst.with_suffix('.tmp')
    with temp.open('w',newline='') as f:
        w = csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    temp.replace(dst)

def population(truth, names, projections):
    summary, details, paired = [], [], []
    for f,n in enumerate(SIZES,1):
        kinds = 2 if n in (N//100,325) else 1
        counts = np.full((kinds,100,50),-1,dtype=int)
        for trial in range(1,101):
            rows = read(f'blocos/f{f}_r{trial}.csv')
            assert len(rows)==50*kinds
            assert len({r['sha256_linhas'] for r in rows})==1
            for row in rows:
                t,p = int(row['renda']),int(row['projecao'])-1
                assert 0<=t<kinds and 0<=p<50 and counts[t,trial-1,p]==-1
                assert int(row['n'])==n and int(row['ensaio'])==trial
                assert int(row['semente_linhas'])==20230000+1000*f+trial
                seed = int(row['semente_simulacao'])
                assert 1<=seed-(30000000+f*1000000+trial*1000)<=50*kinds
                cols = set(int(c)-1 for c in row['grupo_simulado'].split('|'))
                assert set(projections[p]).issubset(cols) and (t==0 or 9 in cols)
                counts[t,trial-1,p] = int(row['unicos_sinteticos'])
        assert np.all((counts>=0)&(counts<=N))
        errors = np.abs(counts-truth[:kinds,None,:])/N
        for t in range(kinds):
            maes = errors[t].mean(axis=0)
            m,se,lo,hi = interval(errors[t].mean(axis=1).tolist())
            summary.append(dict(n=n,renda=t,projecoes=50,ensaios=100,mae=m,dp_projecoes=stdev(maes),
                                ep_mc=se,ic95_inf=lo,ic95_sup=hi))
            for p,cols in enumerate(projections):
                m,se,lo,hi = interval(errors[t,:,p].tolist())
                details.append(dict(n=n,renda=t,projecao=p+1,atributos='|'.join(names[j] for j in cols+([9] if t else [])),
                                    unicos_reais=truth[t,p],observada=truth[t,p]/N,
                                    estimada=counts[t,:,p].mean()/N,mae=m,ep_mc=se,ic95_inf=lo,ic95_sup=hi))
        if kinds==2:
            dif = (errors[1]-errors[0]).mean(axis=1)
            m,se,lo,hi = interval(dif.tolist())
            paired.append(dict(n=n,diferenca_mae=m,ep_mc=se,ic95_inf=lo,ic95_sup=hi))
    write('populacao.csv',summary)
    write('por_projecao.csv',details)
    write('efeito_renda.csv',paired)

def individual_metrics(rows,n,p,variant):
    if variant=='somente_vistos':
        rows = [r for r in rows if int(r['inedita'])==0]
    freq = np.array([int(r['frequencia']) for r in rows])
    y = freq==1
    score = np.array([float(r['ultimo' if variant=='ultimo_posto' else 'risco']) for r in rows])
    match = np.array([float(r['acerto']) for r in rows])
    baseline = float(rows[0]['base'])
    ranking = auc(score.tolist(),y.tolist())
    result = dict(n=n,projecao=p,variante=variant,testados=len(rows),unicos=int(y.sum()),
                  ineditos=sum(int(r['inedita']) for r in rows),auc=ranking,brier=np.mean((score-y)**2),
                  brier_base=np.mean((baseline-y)**2),acerto_estimado=match.mean() if variant!='ultimo_posto' else None,
                  acerto_empirico=(1/freq).mean())
    for limit in (90,95,99):
        positive = score>limit/100
        result[f'positivos_{limit}'] = int(positive.sum())
        result[f'fp_{limit}'] = int((positive&~y).sum())
    return result

def individual_summary(details):
    out = []
    for n in (325,N//100):
        for variant in ('principal','ultimo_posto','somente_vistos'):
            group = [r for r in details if r['n']==n and r['variante']==variant]
            idx = np.random.default_rng(20231204).integers(0,len(group),(5000,len(group)))
            def values(key):
                return np.array([r[key] if r[key] is not None else np.nan for r in group])
            a = values('auc')
            low,high = np.nanquantile(np.nanmean(a[idx],axis=1),[.025,.975])
            row = dict(n=n,variante=variant,testados=int(values('testados').sum()),ineditos=int(values('ineditos').sum()),
                       projecoes_auc=int(np.isfinite(a).sum()),auc=np.nanmean(a),auc_inf=low,auc_sup=high,
                       brier=values('brier').mean(),brier_base=values('brier_base').mean(),
                       acerto_estimado=values('acerto_estimado').mean() if variant!='ultimo_posto' else None,
                       acerto_empirico=values('acerto_empirico').mean())
            for k in (90,95,99):
                pos,fp = values(f'positivos_{k}'),values(f'fp_{k}')
                numer,denom = fp[idx].sum(axis=1),pos[idx].sum(axis=1)
                lo,hi = np.nanquantile(np.divide(numer,denom,out=np.full(len(idx),np.nan),where=denom>0),[.025,.975])
                row.update({f'positivos_{k}':int(pos.sum()),f'fp_{k}':int(fp.sum()),f'projecoes_fdr_{k}':int((pos>0).sum()),
                            f'fdr_{k}':fp.sum()/pos.sum(),f'fdr_inf_{k}':lo,f'fdr_sup_{k}':hi})
            out.append(row)
    write('risco.csv',out)

def analyze(stage):
    file = ROOT/'.runtime/pnad/analitica.csv'
    assert hashlib.sha256(file.read_bytes()).hexdigest()=='3c533c2184c9dd81876acb2ae811f2200c91e1aabd26c2d744ea3a17e6ebda4a'
    with file.open() as f:
        reader = csv.reader(f)
        names = next(reader)
        data = [tuple(map(int,r)) for r in reader]
    assert len(data)==N
    design = read('desenho.csv')
    projections = [[int(c)-1 for c in r['colunas'].split('|')] for r in design]
    assert [int(r['projecao']) for r in design]==list(range(1,51))
    assert projections[0]==[0,1,2] and len(set(map(tuple,projections)))==50
    truth = np.zeros((2,50),dtype=int)
    details = []
    for p,cols in enumerate(projections):
        pick = itemgetter(*cols)
        counts = Counter(map(pick,data))
        truth[0,p] = sum(c==1 for c in counts.values())
        if stage!='individual':
            inc = Counter(map(itemgetter(*cols,9),data))
            truth[1,p] = sum(c==1 for c in inc.values())
        if stage=='populacao':
            continue
        rows = read(f'individual/p{p+1}.csv')
        assert len(rows)==2000 and all(int(r['projecao'])==p+1 for r in rows)
        paired = []
        for n in (325,N//100):
            sub = [r for r in rows if int(r['n'])==n]
            ids = [int(r['linha_analitica'])-1 for r in sub]
            assert list(range(1,1001))==[int(r['ordem']) for r in sub] and len(set(ids))==1000
            assert all(0<=i<N for i in ids)
            paired.append(ids)
            for r,i in zip(sub,ids):
                assert int(r['frequencia'])==counts[pick(data[i])]
                assert np.isclose(float(r['base']),truth[0,p]/N,rtol=0,atol=1e-14)
                assert all(0<=float(r[k])<=1 for k in ['risco','ultimo','acerto'])
                if not int(r['inedita']):
                    assert r['risco']==r['ultimo']
            for variant in ('principal','ultimo_posto','somente_vistos'):
                details.append(individual_metrics(sub,n,p+1,variant))
        assert paired[0]==paired[1]
    if stage!='individual':
        population(truth,names,projections)
    if stage!='populacao':
        write('risco_por_projecao.csv',details)
        individual_summary(details)

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--etapa',choices=['tudo','populacao','individual'],default='tudo')
    analyze(parser.parse_args().etapa)
