"""Auditoria independente da ADULT e agregação das repetições em blocos."""
import csv
import hashlib
import math
import io
import zipfile
import random
from collections import Counter, defaultdict
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'academico'
N = 32561
SIZES = (32561, 3256, 1628, 325, 162)
PAPER = (.018, .022, .027, .027, .048)
PAPER_SD = (.016, .020, .023, .014, .039)
T99 = 1.984216952
T_SMALL = {1:12.706, 2:4.303, 3:3.182, 4:2.776, 5:2.571,
           6:2.447, 7:2.365, 8:2.306, 9:2.262}


def read(path):
    archive_path = OUT/'dados_de_execucao.zip'
    raw_entry = path.parent.parent == OUT and path.parent.name in {"blocos","individual","versoes"}
    if not raw_entry or not archive_path.exists():
        with path.open(encoding='utf8', newline='') as file:
            return list(csv.DictReader(file))
    with zipfile.ZipFile(archive_path) as archive:
        with archive.open(path.relative_to(OUT).as_posix()) as raw:
            return list(csv.DictReader(io.TextIOWrapper(raw,encoding='utf8',newline='')))


def write(name, rows):
    dest = OUT / name
    temp = dest.with_suffix('.tmp')
    with temp.open('w', newline='', encoding='utf8') as file:
        writer = csv.DictWriter(file, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(dest)


def close(x, y):
    assert math.isclose(x, y, rel_tol=1e-12, abs_tol=1e-14), (x, y)


def interval(values):
    center = mean(values)
    error = stdev(values) / math.sqrt(len(values))
    t = T99 if len(values) == 100 else T_SMALL[len(values)-1]
    return center, error, center-t*error, center+t*error


def population():
    data_path = ROOT / 'data' / 'adults.csv'
    assert hashlib.sha256(data_path.read_bytes()).hexdigest() == '8dcd2d5b00b14200016663e121e0d6784109bb1a6d49eab280025dad5cb7c756'
    with data_path.open() as file:
        reader = csv.reader(file)
        names = next(reader)
        data = [tuple(map(int,row)) for row in reader]
    assert len(data)==N and len(names)==11 and names[-1]=='income'
    chosen = read(ROOT / 'results' / 'corpus_populacoes_3x.csv')[:50]
    definitions = {}
    truths = {}
    for row in chosen:
        pop = int(row['populacao'])
        base = tuple(names.index(c) for c in row['atributos'].split('|'))
        for kind, cols in [('principal',base),('com_renda',base+(10,))]:
            counts = Counter(map(itemgetter(*cols),data))
            definitions[kind,pop] = cols
            truths[kind,pop] = sum(v==1 for v in counts.values())/N
    assert len(set(definitions.values()))==100
    expected_hash = {(int(r['n_treino']),int(r['ensaio'])):r['sha256_linhas']
                     for r in read(OUT/'hashes_amostras.csv')}
    assert len(expected_hash)==500
    group_rows, summary_rows, contrasts = [], [], []
    for f,(n,reference,ref_sd) in enumerate(zip(SIZES,PAPER,PAPER_SD),1):
        groups, blockmeans = defaultdict(list), defaultdict(list)
        kinds = ('principal','com_renda') if n==325 else ('principal',)
        for trial in range(1,101):
            rows = read(OUT/'blocos'/f'f{f}_r{trial}.csv')
            assert len(rows)==50*len(kinds)
            assert {r['sha256_linhas'] for r in rows}=={expected_hash[n,trial]}
            block = {}
            for r in rows:
                key = r['analise'], int(r['populacao'])
                assert key not in block and key[0] in kinds
                assert int(r['n_treino'])==n and int(r['ensaio'])==trial
                assert int(r['semente_linhas'])==201900000+f*1000+trial
                assert int(r['semente_ajuste'])==int(r['semente_linhas'])+1000000
                assert int(r['semente_simulacao'])==10000000*f+10000*trial+key[1]
                assert tuple(int(c)-1 for c in r['colunas'].split('|'))==definitions[key]
                estimate = float(r['estimada'])
                assert 0<=estimate<=1
                close(estimate*N, round(estimate*N))
                close(float(r['observada']),truths[key])
                error = abs(estimate-truths[key])
                close(error,float(r['erro_absoluto']))
                block[key] = error
                groups[key].append((estimate,error))
            for kind in kinds:
                blockmeans[kind].append(mean(block[kind,p] for p in range(1,51)))
        for kind in kinds:
            maes = []
            for pop in range(1,51):
                key = kind,pop
                estimates,errors = zip(*groups[key])
                assert len(errors)==100
                center,mc,lo,hi = interval(errors)
                maes.append(center)
                group_rows.append(dict(analise=kind,populacao=pop,atributos='|'.join(names[c] for c in definitions[key]),
                                       n_treino=n,ensaios=len(errors),observada=truths[key],estimativa_media=mean(estimates),
                                       mae=center,ep_mc=mc,ic95_mc_inf=lo,ic95_mc_sup=hi))
            center,mc,lo,hi = interval(blockmeans[kind])
            close(center,mean(maes))
            summary_rows.append(dict(analise=kind,n_treino=n,populacoes=50,ensaios=100,mae=center,
                                     dp_populacoes=stdev(maes),ep_mc=mc,ic95_mc_inf=lo,ic95_mc_sup=hi,
                                     mae_artigo=reference if kind=='principal' else None,
                                     dp_artigo=ref_sd if kind=='principal' else None,
                                     diferenca= center-reference if kind=='principal' else None))
        if n==325:
            values = [b-a for a,b in zip(blockmeans['principal'],blockmeans['com_renda'])]
            center,mc,lo,hi = interval(values)
            contrasts.append(dict(n_treino=n,diferenca_mae_com_menos_sem=center,ep_mc=mc,
                                  ic95_mc_inf=lo,ic95_mc_sup=hi))
    write('populacoes.csv',group_rows)
    write('comparacao_tabela1.csv',summary_rows)
    write('sensibilidade_renda.csv',contrasts)


def auc(scores, labels):
    n1=sum(labels)
    n0=len(labels)-n1
    if min(n1,n0)==0:
        return None
    below=0
    concordant=0
    for _,ties in groupby(sorted(zip(scores,labels)),key=itemgetter(0)):
        y=[label for _,label in ties]
        pos=sum(y)
        neg=len(y)-pos
        concordant+=pos*(below+neg/2)
        below+=neg
    return concordant/(n1*n0)


def individual():
    metrics, summary = [], []
    splits = {int(r['populacao']):r for r in read(OUT/'particoes_individuais.csv')}
    with (ROOT/'data'/'adults.csv').open() as file:
        reader=csv.reader(file)
        next(reader)
        data=[tuple(map(int,r)) for r in reader]
    for pop in range(1,51):
        rows = read(OUT/'individual'/f'p{pop}.csv')
        assert len(rows)==1000 and {int(row['ordem_teste']) for row in rows}==set(range(1,1001))
        assert all(int(row['populacao'])==pop for row in rows)
        split = splits[pop]
        cols = tuple(int(v)-1 for v in split['colunas'].split('|'))
        train,test = ([int(v)-1 for v in split[k].split('|')] for k in ('indices_treino','indices_teste'))
        assert len(train)==325 and len(test)==1000 and len(set(train+test))==1325
        assert min(train+test)>=0 and max(train+test)<N
        counts = Counter(map(itemgetter(*cols),data))
        baseline = sum(n==1 for n in counts.values())/N
        seen = {c:{data[i][c] for i in train} for c in cols}
        for row in rows:
            record = data[test[int(row['ordem_teste'])-1]]
            assert int(row['frequencia_real'])==counts[itemgetter(*cols)(record)]
            assert int(row['inédito'])==any(record[c] not in seen[c] for c in cols)
            close(float(row['unicidade_populacao']),baseline)
            for name in ('risco','risco_ultimo_posto','acerto'):
                assert 0<=float(row[name])<=1
            if int(row['inédito'])==0:
                assert row['risco']==row['risco_ultimo_posto']
        for variant in ('principal','ultimo_posto','somente_vistos'):
            sample = [r for r in rows if variant!='somente_vistos' or int(r['inédito'])==0]
            key = 'risco_ultimo_posto' if variant=='ultimo_posto' else 'risco'
            scores = [float(r[key]) for r in sample]
            labels = [int(r['frequencia_real'])==1 for r in sample]
            assert all(0<=score<=1 for score in scores)
            brier = mean((s-y)**2 for s,y in zip(scores,labels))
            baseline = mean((float(r['unicidade_populacao'])-y)**2 for r,y in zip(sample,labels))
            values = dict(variante=variant,populacao=pop,n=len(labels),unicos=sum(labels),
                          ineditos=sum(int(r['inédito']) for r in sample),
                          auc=auc(scores,labels),brier=brier,brier_base=baseline)
            # O arquivo bruto conserva kappa da política primária.
            values['acerto_estimado'] = mean(float(r['acerto']) for r in sample) if variant!='ultimo_posto' else None
            values['acerto_empirico'] = mean(1/int(r['frequencia_real']) for r in sample)
            values['mae_acerto'] = (mean(abs(float(r['acerto'])-1/int(r['frequencia_real'])) for r in sample)
                                   if variant!='ultimo_posto' else None)
            for level in (90,95,99):
                flagged = [y for s,y in zip(scores,labels) if s>level/100]
                fp = len(flagged)-sum(flagged)
                values[f'positivos_{level}']=len(flagged)
                values[f'fp_{level}']=fp
                values[f'fdr_{level}']=fp/len(flagged) if flagged else None
            metrics.append(values)
    for variant in ('principal','ultimo_posto','somente_vistos'):
        rows = [r for r in metrics if r['variante']==variant]
        aucs=[r['auc'] for r in rows if r['auc'] is not None]
        value = dict(variante=variant,n=sum(r['n'] for r in rows),ineditos=sum(r['ineditos'] for r in rows),
                     populacoes_auc=len(aucs),auc_media=mean(aucs),auc_dp=stdev(aucs),
                     brier_medio=mean(r['brier'] for r in rows),brier_base_medio=mean(r['brier_base'] for r in rows))
        for metric in ('acerto_estimado','acerto_empirico','mae_acerto'):
            defined = [r[metric] for r in rows if r[metric] is not None]
            value[metric] = mean(defined) if defined else None
        for level in (90,95,99):
            positives=sum(r[f'positivos_{level}'] for r in rows)
            fp=sum(r[f'fp_{level}'] for r in rows)
            defined=[r[f'fdr_{level}'] for r in rows if r[f'fdr_{level}'] is not None]
            value.update({f'positivos_{level}':positives,f'fp_{level}':fp,
                          f'fdr_agrupada_{level}':fp/positives if positives else None,
                          f'fdr_media_{level}':mean(defined) if defined else None,
                          f'populacoes_fdr_{level}':len(defined)})
        summary.append(value)
    write('risco_por_populacao.csv',metrics)
    write('risco_resumo.csv',summary)



def bootstrap_individual():
    """Percentis de 5.000 reamostragens pareadas das combinações de atributos."""
    metrics = read(OUT/'risco_por_populacao.csv')
    grouped = {v: [r for r in metrics if r['variante']==v]
               for v in ('principal','ultimo_posto','somente_vistos')}
    rng = random.Random(7182019)
    draws = defaultdict(list)
    for _ in range(5000):
        indices = rng.choices(range(50), k=50)
        samples = {}
        for variant,rows in grouped.items():
            cluster = [rows[i] for i in indices]
            aucs = [float(r['auc']) for r in cluster if r['auc']]
            values = {'auc':sum(aucs)/len(aucs)} if aucs else {}
            values['brier_menos_base'] = sum(float(r['brier'])-float(r['brier_base']) for r in cluster)/50
            den = sum(int(r['positivos_95']) for r in cluster)
            if den:
                values['fdr_agrupada_95'] = sum(int(r['fp_95']) for r in cluster)/den
            for name,num in values.items():
                draws[variant,name].append(num)
            samples[variant] = values
        for name in samples['ultimo_posto'].keys() & samples['principal'].keys():
            draws['ultimo_menos_principal',name].append(samples['ultimo_posto'][name]-samples['principal'][name])
    results = []
    for (variant,name),samples in sorted(draws.items()):
        samples.sort()
        def percentile(p):
            k = (len(samples)-1)*p
            low = int(k)
            return samples[low]+(k-low)*(samples[math.ceil(k)]-samples[low])
        results.append(dict(variante=variant,metrica=name,reamostragens_validas=len(samples),
                            percentil_025=percentile(.025),percentil_975=percentile(.975)))
    write('incerteza_individual.csv',results)

def versions():
    pairs=defaultdict(dict)
    for label in ('atual','historico'):
        for trial in range(1,11):
            rows=read(OUT/'versoes'/f'{label}_r{trial}.csv')
            assert len(rows)==6
            for r in rows:
                key=int(r['recorte']),int(r['n_treino']),trial
                assert label not in pairs[key]
                pairs[key][label]=r
    summary=[]
    for rec in (1,2):
        for n in (N,325,162):
            history,modern=[],[]
            failures=Counter()
            for trial in range(1,11):
                a,b=(pairs[rec,n,trial][label] for label in ('atual','historico'))
                assert a['sha256_linhas']==b['sha256_linhas'] and a['semente']==b['semente']
                close(float(a['observada']),float(b['observada']))
                for label,r in [('atual',a),('historico',b)]:
                    failures[label]+=r['status']!='ok'
                if a['status']==b['status']=='ok':
                    modern.append(float(a['erro_absoluto']))
                    history.append(float(b['erro_absoluto']))
            diff=[a-b for a,b in zip(modern,history)]
            center,_,lo,hi=interval(diff) if len(diff)>1 else (mean(diff) if diff else None,None,None,None)
            summary.append(dict(recorte=rec,n_treino=n,pares_validos=len(diff),
                                falhas_moderno=failures['atual'],falhas_historico=failures['historico'],
                                mae_moderno=mean(modern) if modern else None,mae_historico=mean(history) if history else None,
                                delta_mae=center,ic95_delta_inf=lo,ic95_delta_sup=hi))
    write('comparacao_versoes.csv',summary)


def archive_raw():
    files = [OUT/'blocos'/f'f{f}_r{k}.csv' for f in range(1,6) for k in range(1,101)]
    files += [OUT/'individual'/f'p{p}.csv' for p in range(1,51)]
    files += [OUT/'versoes'/f'{v}_r{k}.csv' for v in ('historico','atual') for k in range(1,11)]
    dest = OUT/'dados_de_execucao.zip'
    if not all(p.is_file() for p in files):
        with zipfile.ZipFile(dest) as archive:
            assert archive.testzip() is None
            assert set(archive.namelist()) == {p.relative_to(OUT).as_posix() for p in files}
        return
    temp = dest.with_suffix('.tmp')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            # Data fixa para identidade binária em novas execuções.
            entry = zipfile.ZipInfo(path.relative_to(OUT).as_posix(), date_time=(1980,1,1,0,0,0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry,path.read_bytes())
    with zipfile.ZipFile(temp) as archive:
        assert archive.testzip() is None
    temp.replace(dest)


if __name__=='__main__':
    archive_raw()
    population()
    individual()
    bootstrap_individual()
    versions()
    print('Validados ensaios populacionais, previsões individuais e pares históricos.')
