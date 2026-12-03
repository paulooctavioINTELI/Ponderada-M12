# Unicidade de perfis na PNAD Contínua

Quantos registros da PNAD Contínua aparecem uma única vez quando se combinam idade, anos de estudo e grupo ocupacional? Entre os **202.311 adultos ocupados** analisados no 4º trimestre de 2023, a contagem direta encontrou **1.324 registros únicos (0,65%)**. Ao receber uma amostra de 1% desse arquivo, o modelo CorrectMatch estimou **1,33%**, em média, para o mesmo trio de atributos. [Resultados por combinação](results/pnad/por_projecao.csv)

A replicação brasileira avalia até que ponto o método de Rocher, Hendrickx e de Montjoye consegue estimar a unicidade de um arquivo a partir de uma amostra dele. Testamos **50 combinações de atributos**. Com 1% de treino, o **erro absoluto médio foi de 3,08 pontos percentuais**. A referência para validar cada previsão foi a contagem exata nos microdados públicos do IBGE. [Relatório brasileiro](pnad/README.md) · [Artigo original](https://doi.org/10.1038/s41467-019-10933-3)

## Dados brasileiros e desenho do experimento

O arquivo trimestral contém 473.206 pessoas. Selecionamos quem tinha pelo menos 18 anos e estava ocupado na semana de referência, incluindo as 27 unidades da Federação. Cada pessoa do recorte contribuiu uma vez, com peso um. Assim, os percentuais descrevem a unicidade **dentro desse arquivo**. Estender a análise à população brasileira exigiria considerar o plano amostral e as pessoas fora da pesquisa. [Microdados do IBGE](https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_042023_20250815.zip) · [Variáveis e critérios de inclusão](pnad/PROTOCOLO.md)

Fixamos o trio idade, anos de estudo e grupo ocupacional e sorteamos outras 49 combinações, que também podiam incluir sexo, cor ou raça, UF, posição na ocupação, atividade econômica e horas habituais de trabalho. Em cada condição, repetimos o ajuste 100 vezes, gerando arquivos sintéticos do mesmo tamanho que o recorte do IBGE. Mantivemos os perfis repetidos na contagem porque sua frequência determina a unicidade. [Combinações utilizadas](results/pnad/desenho.csv) · [Proveniência dos dados](results/pnad/proveniencia.json)

## O que o modelo estimou na PNAD

| Parcela usada no treino | Registros de treino | Erro absoluto médio (p.p.) | Intervalo de Monte Carlo de 95% (p.p.) |
|---|---:|---:|---:|
| 100% | 202.311 | 2,84 | 2,84 a 2,85 |
| 10% | 20.231 | 2,64 | 2,63 a 2,65 |
| 5% | 10.115 | 2,65 | 2,64 a 2,67 |
| 1% | 2.023 | 3,08 | 3,04 a 3,12 |
| 0,5% | 1.011 | 3,26 | 3,20 a 3,32 |
| Treino fixo de 325 registros | 325 | 3,61 | 3,50 a 3,71 |

O erro é a diferença absoluta entre as proporções de registros únicos no arquivo sintético e no arquivo observado, em pontos percentuais. Os intervalos medem a variação das simulações para as 50 combinações escolhidas. Ao acrescentar **a faixa de renda do trabalho principal** às mesmas combinações, o erro com 1% de treino passou de **3,08 para 5,21 p.p.**, um aumento de **2,13 p.p.** [Tabela populacional](results/pnad/populacao.csv) · [Comparação pareada com renda](results/pnad/efeito_renda.csv)

![Erro por tamanho do treino e comparação da unicidade observada e estimada nas 50 combinações de atributos da PNAD](results/pnad/resultado.png)

No painel direito, cada ponto representa uma combinação de atributos. Acima da diagonal, o modelo superestimou a fração de registros únicos. A própria fração observada variou de **zero**, em duas combinações, a **87,53%**, na combinação de oito atributos com maior unicidade. [Contagens por combinação](results/pnad/por_projecao.csv)

### O que significa uma previsão individual acima de 95%?

Com 1% de treino, **5.169 avaliações** receberam probabilidade de unicidade acima de 95%. Ao conferir esses perfis no arquivo completo, **771 apareceram mais de uma vez (14,92%)**. O modelo distinguiu perfis únicos de repetidos com AUC média de **0,899** nas 48 combinações em que o teste continha os dois grupos. Reservamos 1.000 registros fora do treino por combinação, e uma mesma pessoa pôde ser avaliada sob diferentes conjuntos de atributos. [Resultados individuais e demais limiares](results/pnad/risco.csv)

## Como reproduzir a análise brasileira

O guia descreve dois caminhos. Para conferir os números e refazer a figura a partir dos ensaios arquivados, execute os comandos abaixo na raiz do projeto, com Python 3, NumPy e Matplotlib. Para repetir também o ajuste do CorrectMatch, o guia inclui a versão de Julia, o ambiente e a sequência completa. [Guia de execução](pnad/EXECUCAO.md) · [Ensaios arquivados](results/pnad/ensaios.zip)

```sh
python3 pnad/preparar.py
python3 pnad/analisar.py
python3 pnad/figura.py
```

## Comparação com a reprodução na ADULT

Antes de aplicar o método à PNAD, reproduzimos o experimento com a versão da ADULT distribuída pelos autores. Com 1% de treino, o erro médio foi **2,67 p.p. na ADULT** e **3,08 p.p. na PNAD**. Essa fração corresponde a 325 e 2.023 registros, respectivamente. Fixando o treino em **325 registros** nas duas bases, o erro na PNAD foi **3,61 pontos percentuais**. As diferenças de população, categorias e combinações de atributos limitam a comparação a esses dois arquivos. [Relatório completo da ADULT](estudo/README.md) · [Comparação com a Tabela 1 do artigo](results/academico/comparacao_tabela1.csv)
