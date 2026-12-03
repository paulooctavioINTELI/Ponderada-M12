"""Lê o arquivo fixo do IBGE em fluxo, aplica o recorte e registra sua proveniência."""
import bisect
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT/'.runtime/pnad'
OUT = ROOT/'results/pnad'
BASE = 'https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/'
FILES = [
    ('PNADC_042023_20250815.zip', '2023/PNADC_042023_20250815.zip','635f03508b616e57a3e96fba920442487937b142e09ab9a34ae369d519aecad0'),
    ('dicionario.zip','Documentacao/Dicionario_e_input_20221031.zip','691ce2acd94e805741c71ea699888ad628a5fb5cbf1037fdf9626eba6b99cadc'),
]
FIELDS = ['V2009','VD3005','VD4011','V2007','V2010','UF','VD4009','VD4010','V4039','VD4016']
NAMES = ['idade','anos_estudo','grupo_ocupacao','sexo','cor_raca','uf','posicao','atividade','horas','faixa_renda']
UF = {11,12,13,14,15,16,17,21,22,23,24,25,26,27,28,29,31,32,33,35,41,42,43,50,51,52,53}
DOMAINS = [range(18,131),range(17),range(1,12),{1,2},{1,2,3,4,5,9},UF,range(1,11),range(1,13),range(1,121)]

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()

def main():
    CACHE.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    for name,relative,want in FILES:
        dest=CACHE/name
        if not dest.exists():
            temp=dest.with_suffix('.part')
            urllib.request.urlretrieve(BASE+relative,temp)
            if digest(temp)!=want: raise ValueError(f'Hash incorreto: {name}')
            temp.replace(dest)
        assert digest(dest)==want, name
    with zipfile.ZipFile(CACHE/'dicionario.zip') as z:
        layout=z.read('input_PNADC_trimestral.txt').decode('cp1252')
    pos={name:slice(int(start)-1,int(start)-1+int(width)) for start,name,width in
         re.findall(r'^@(\d+)\s+(\w+)\s+\$?(\d+)\.',layout,re.M)}
    mainvars=[pos[v] for v in FIELDS]
    keys=[pos[v] for v in ['UPA','V1008','V1014','V2003']]
    seen=set()
    flow=Counter()
    missing=Counter()
    temp=CACHE/'analitica.tmp'
    with zipfile.ZipFile(CACHE/FILES[0][0]) as z, z.open('PNADC_042023.txt') as data, temp.open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(NAMES)
        for line in data:
            assert line[:5]==b'20234'
            flow['arquivo']+=1
            if int(line[pos['V2009']])<18: continue
            flow['adultos']+=1
            if line[pos['VD4002']]!=b'1': continue
            flow['adultos_ocupados']+=1
            key=tuple(line[k] for k in keys)
            assert all(v.strip() for v in key) and key not in seen
            seen.add(key)
            values=[int(line[s]) if line[s].strip() else -1 for s in mainvars]
            for var,val,domain in zip(FIELDS,values,DOMAINS):
                assert val==-1 or val in domain,(var,val)
            for var,val in zip(FIELDS,values):
                if val==-1: missing[var]+=1
            if values[-1]>=0:
                values[-1]=bisect.bisect_left([0,1000,2000,3000,5000,10000],values[-1])
            writer.writerow(values)
    analytical=CACHE/'analitica.csv'
    temp.replace(analytical)
    metadata=dict(fontes=[dict(url=BASE+u,sha256=h) for _,u,h in FILES],fluxo=flow,brancos=missing,
                  campos=dict(zip(NAMES,FIELDS)),sha256_analitica=digest(analytical))
    (OUT/'proveniencia.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
    print(dict(flow),dict(missing),digest(analytical))
if __name__=='__main__': main()
