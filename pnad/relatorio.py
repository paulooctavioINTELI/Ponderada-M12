"""Monta o relatório a partir das tabelas auditadas."""
import csv
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root/'results/pnad'
def rows(p):
    with p.open() as file:
        return list(csv.DictReader(file))
def dec(x,d=2):
    return f'{float(x):.{d}f}'.replace('.',',')
def pp(x):
    return dec(100*float(x))
def inteiro(x):
    return f'{int(x):,}'.replace(',','.')
def intervalo(r,a,b,scale=100,d=2):
    return f'{dec(scale*float(r[a]),d)} a {dec(scale*float(r[b]),d)}'

pop = [r for r in rows(out/'populacao.csv') if r['renda']=='0']
all_proj = [r for r in rows(out/'por_projecao.csv') if r['renda']=='0' and r['n']=='2023']
maximum = max(all_proj,key=lambda r:int(r['unicos_reais']))
no_unique = sum(int(r['unicos_reais'])==0 for r in all_proj)
trios = {r['n']:r for r in rows(out/'por_projecao.csv') if r['renda']=='0' and r['projecao']=='1'}
renda = rows(out/'efeito_renda.csv')
risco = [r for r in rows(out/'risco.csv') if r['variante']=='principal']
adult = {r['n_treino']:r for r in rows(root/'results/academico/comparacao_tabela1.csv') if r['analise']=='principal'}
adult_trio = next(r for r in rows(root/'results/unicidade.csv') if r['n_treino']=='325')
adult_risco = next(r for r in rows(root/'results/academico/risco_resumo.csv') if r['variante']=='principal')
test1 = next(r for r in risco if r['n']=='2023')
pop1 = next(r for r in pop if r['n']=='2023')
text = [f"""# Replicação brasileira de Rocher, Hendrickx e de Montjoye

**PNAD Contínua, 4º trimestre de 2023.** Com 2.023 registros de treino (1% do recorte), o CorrectMatch estimou a proporção de registros únicos com erro absoluto médio de **{pp(pop1['mae'])} pontos percentuais** nas 50 combinações de atributos estudadas. Para ordenar perfis individuais por probabilidade de unicidade, a AUC média foi **{dec(test1['auc'],3)}**, calculada nas {test1['projecoes_auc']} combinações com as duas classes no teste.

## Desenho e população de referência

Dos 473.206 registros do arquivo oficial, 360.607 tinham 18 anos ou mais. Desses, 202.311 estavam ocupados na semana de referência. A chave de pessoa foi verificada em todo o recorte, com as 27 UFs representadas. Cada registro recebeu peso um. A contagem exata no arquivo constitui a referência observável para validar as estimativas. Inferências para a população brasileira exigiriam tratar o desenho amostral do IBGE e a frequência de perfis entre pessoas que ficaram fora da pesquisa. [Microdados do trimestre](https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_042023_20250815.zip) · [Planejamento amostral do IBGE](https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Notas_metodologicas/notas_metodologicas.pdf#page=21)

Repetimos o desenho local aplicado à ADULT em uma nova base. A primeira combinação reuniu idade, anos de estudo e grupo ocupacional. Sorteamos outras 49 entre os subconjuntos de dois a nove atributos. As variáveis adicionais foram sexo, cor ou raça, UF, posição na ocupação, grupamento de atividade e horas habituais no trabalho principal. Em cada condição, 100 blocos de ajuste e simulação produziram 100 estimativas por combinação, cada uma para um arquivo sintético de 202.311 linhas. Nas duas condições com renda, o tratamento acrescentou a faixa de rendimento habitual à mesma combinação com as mesmas linhas de treino. [Protocolo local anterior à medição](PROTOCOLO.md) · [Atributos de cada combinação](../results/pnad/desenho.csv) · [Artigo original](https://doi.org/10.1038/s41467-019-10933-3)

## Unicidade no arquivo

Um registro é único quando a combinação selecionada de atributos ocorre uma única vez nas 202.311 linhas. Para cada bloco medimos a diferença absoluta entre as proporções sintética e observada e tiramos a média das 50 combinações. A tabela expressa o erro e sua dispersão em pontos percentuais. O intervalo de 95% mede a incerteza de Monte Carlo nas repetições desse desenho. A coluna ADULT traz a replicação local sob a fração ou o tamanho de treino indicado.

| Treino | Registros PNAD | MAE PNAD | IC 95% de Monte Carlo | DP entre combinações | MAE ADULT |
|---|---:|---:|---:|---:|---:|"""]
for r,label,n_a in zip(pop,['100%','10%','5%','1%','0,5%','325 registros'],['32561','3256','1628','325','162','325']):
    text.append(f"| {label} | {inteiro(r['n'])} | {pp(r['mae'])} | {intervalo(r,'ic95_inf','ic95_sup')} | {pp(r['dp_projecoes'])} | {pp(adult[n_a]['mae'])} |")
text.append(f"""
Ao igualar a fração de 1%, o modelo dispõe de 2.023 registros na PNAD e 325 na ADULT. Ao igualar o treino em 325 pessoas, essas frações passam a 0,161% e 0,998%, respectivamente. Os arquivos também diferem em cobertura, número de categorias e composição das projeções. Esses contrastes descrevem a transferência do método entre os dois arquivos. [Estimativas por combinação](../results/pnad/por_projecao.csv) · [Resultados da ADULT](../results/academico/comparacao_tabela1.csv)

![Erro de estimação e concordância entre frações de unicidade observadas e estimadas](../results/pnad/resultado.png)

No painel esquerdo, as barras representam os intervalos de Monte Carlo de 95%. No direito, cada ponto é uma combinação e a coordenada vertical é a média das 100 simulações.

A escolha das colunas mudou substancialmente a unicidade observada. Em {no_unique} das 50 combinações, todos os registros tinham pelo menos um perfil idêntico. Na combinação com maior unicidade (projeção {maximum['projecao']}), {inteiro(maximum['unicos_reais'])} registros ({pp(maximum['observada'])}%) eram únicos. As combinações estudadas constituem um subconjunto das combinações possíveis.

**Trio idade, escolaridade e ocupação.** Na PNAD, 1.324 dos 202.311 registros são únicos ({pp(trios['325']['observada'])}%). Com 325 registros de treino, a estimativa média foi {pp(trios['325']['estimada'])}% e o MAE foi {pp(trios['325']['mae'])} p.p. Na ADULT, a contagem observada foi {pp(adult_trio['observada'])}% e a estimativa média para 325 registros foi {pp(adult_trio['estimativa_media'])}%. As idades estão em anos completos. A PNAD usa 17 categorias de anos de estudo e 11 grupos ocupacionais, com codificações próprias. [Resultados do trio na ADULT](../results/unicidade.csv)

## Sensibilidade à inclusão da renda

As 4.438 rendas em branco foram mantidas numa categoria própria. A diferença abaixo é o MAE da projeção com renda menos o MAE da mesma projeção sem renda. Um valor positivo indica maior erro ao acrescentar a renda. [Contrastes pareados](../results/pnad/efeito_renda.csv)

| Registros de treino | Diferença de MAE (p.p.) | IC 95% de Monte Carlo (p.p.) |
|---:|---:|---:|""")
for r in renda:
    text.append(f"| {inteiro(r['n'])} | {pp(r['diferenca_mae'])} | {intervalo(r,'ic95_inf','ic95_sup')} |")
text.append("""
## Previsões individuais fora do treino

Para cada combinação, reservamos 1.000 registros e usamos o mesmo teste para dois treinos aninhados. Isso gera 50.000 avaliações por tamanho de treino. Uma pessoa pode contribuir em mais de uma combinação. A AUC mede ordenação entre registros únicos e repetidos. O Brier mede o erro quadrático das probabilidades e valores menores são melhores. A referência constante usa a fração única observada no arquivo para aquela combinação.

| Treino | AUC média (intervalo exploratório de 95%) | Combinações com AUC | Brier | Brier constante | Acerto médio estimado | Acerto médio observado¹ |
|---:|---:|---:|---:|---:|---:|---:|""")
for r in risco:
    text.append(f"| {inteiro(r['n'])} | {dec(r['auc'],3)} ({intervalo(r,'auc_inf','auc_sup',1,3)}) | {r['projecoes_auc']}/50 | {dec(r['brier'],3)} | {dec(r['brier_base'],3)} | {pp(r['acerto_estimado'])}% | {pp(r['acerto_empirico'])}% |")
text.append("""
¹ Média de 1/f, em que f é a frequência exata do perfil e todos os registros compatíveis têm a mesma chance de serem escolhidos. O experimento mede unicidade e probabilidade de acerto sob essa regra. A avaliação foi feita somente com as frequências do arquivo público.

Entre os perfis cujo escore de unicidade excedeu o limiar, a taxa de falsas descobertas (FDR) é a proporção que apareceu mais de uma vez no arquivo. O denominador varia com o limiar. Os intervalos exploratórios de AUC e FDR reamostram as 50 combinações de atributos 5.000 vezes.

| Treino | Limiar estrito | Perfis sinalizados | Repetidos entre os sinalizados | FDR | Intervalo exploratório de 95% | Combinações com sinalizações |
|---:|---:|---:|---:|---:|---:|---:|""")
for r in risco:
    for k in (90,95,99):
        text.append(f"| {inteiro(r['n'])} | > {k}% | {inteiro(r[f'positivos_{k}'])} | {inteiro(r[f'fp_{k}'])} | {pp(r[f'fdr_{k}'])}% | {intervalo(r,f'fdr_inf_{k}',f'fdr_sup_{k}')}% | {r[f'projecoes_fdr_{k}']}/50 |")
text.append(f"""
Com 325 registros de treino, a ADULT apresentou AUC média de {dec(adult_risco['auc_media'],3)} e FDR de {pp(adult_risco['fdr_agrupada_95'])}% acima do limiar de 95%. A análise brasileira também avaliou os perfis contendo categorias inéditas no treino, atribuindo-lhes o primeiro posto após os observados, o último posto observado, ou restringindo o cálculo aos perfis com todas as categorias observadas. As três variantes estão disponíveis, com a contagem de casos elegíveis. [Risco e sensibilidades na PNAD](../results/pnad/risco.csv) · [Risco na ADULT](../results/academico/risco_resumo.csv)

## Material de replicação

O pacote inclui resultados de 30.000 estimativas populacionais primárias, 10.000 estimativas com renda e 100.000 avaliações individuais pareadas. A auditoria reconstruiu as 600 amostras de treino populacionais e os 50 particionamentos individuais, verificou a ausência de sobreposição entre treino e teste e conferiu as frequências reais por uma segunda implementação. Os hashes identificam os dados de entrada, o código e os resultados. [Instruções de execução e detalhes do ajuste](EXECUCAO.md) · [Ensaios em ZIP](../results/pnad/ensaios.zip) · [Proveniência dos dados](../results/pnad/proveniencia.json) · [Hashes de integridade](SHA256SUMS)
""")
(root/'pnad/README.md').write_text('\n'.join(text))
