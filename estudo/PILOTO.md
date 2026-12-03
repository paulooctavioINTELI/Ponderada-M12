# Piloto anterior à rodada de 100 repetições

Este estudo piloto implementa o método dos autores para estimar, a partir de uma amostra incompleta, a fração de registros únicos numa população conhecida. A população de referência é o arquivo ADULT de 32.561 registros distribuído pelos autores. Um registro é único quando a sua combinação de atributos ocorre exatamente uma vez na população. O tamanho da população de referência permanece em 32.561 mesmo quando o treino usa apenas 162 pessoas. [Artigo de 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6650473/)

## Dados e verificação

O CSV incluído em `data/adults.csv` é idêntico, byte a byte, à descompressão de `adult.csv.gz` da primeira versão pública do CorrectMatch.jl de 2019. O programa confere o SHA-256 (`8dcd2d5b00b14200016663e121e0d6784109bb1a6d49eab280025dad5cb7c756`), o cabeçalho e as dimensões. Preservamos todas as linhas, inclusive duplicatas e os códigos de categorias usados pelos autores. [Arquivo no repositório Python](https://github.com/imperial-aisp/pycorrectmatch/blob/2d7fe088b6c4178592b496e6982455b5d5acf228/demo/adults.csv) · [Arquivo Julia em 2019](https://github.com/imperial-aisp/CorrectMatch.jl/blob/2ec2dad/examples/adult.csv.gz) · [Origem na UCI](https://archive.ics.uci.edu/dataset/2/adult)

| Atributos usados para definir um registro | Registros únicos | Unicidade |
|---|---:|---:|
| Dez atributos descritos no suplemento | 24.802 | 76,17% |
| CSV completo, incluindo renda (`income`) | 25.850 | 79,39% |
| Idade, escolaridade numérica e ocupação | 2.174 | 6,68% |

O suplemento especifica `age`, `workclass`, `education-num`, `marital-status`, `occupation`, `relationship`, `race`, `sex`, `hours-per-week` e `native-country`. A Tabela 1 informa 0,794 como máximo observado na ADULT. Esse máximo é maior que a unicidade dos dez atributos juntos. Retirar atributos só pode juntar perfis, de modo que nenhuma combinação desses dez alcança o máximo publicado neste CSV. Incluir a coluna de renda produz o mesmo máximo após arredondamento. Isso permite verificar a discrepância, mas a coincidência numérica é insuficiente para determinar quais colunas os autores usaram em cada ensaio. [Suplemento, p. 1 e algoritmos 2 e 3](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41467-019-10933-3/MediaObjects/41467_2019_10933_MOESM1_ESM.pdf)

## Desenho experimental

1. **Exemplo original.** Ajustamos uma cópula gaussiana com o CSV completo e com uma amostra aleatória de 325 linhas. De cada modelo geramos 32.561 registros e medimos sua unicidade. Também repetimos o exemplo com os dez atributos do suplemento, usando as mesmas sementes e linhas de treino. Cada valor em `exemplo_original.csv` corresponde a um ajuste. [Script publicado em 2019](https://github.com/imperial-aisp/CorrectMatch.jl/blob/2ec2dad/examples/uniqueness.jl)
2. **Unicidade nas 50 populações.** Cada população é uma projeção das mesmas pessoas em um conjunto de colunas. Sorteamos 50 subconjuntos distintos, uniformemente entre as 1.013 combinações de dois a dez atributos, com a semente 2019. As listas das 50 combinações efetivamente usadas em 2019 e as sementes dos autores não foram localizadas nos materiais consultados. Reutilizamos cada combinação nas cinco frações. Em cada ensaio sorteamos linhas sem reposição, ajustamos o modelo e geramos uma população do tamanho original. Usamos as marginais empíricas no treino integral e a seleção de marginais da biblioteca nas amostras, seguindo o script de 2019. O projeto fixa Julia 1.10.10 e CorrectMatch.jl 1.3.2. Essa versão posterior mantém a interface de matrizes e corrige o ajuste de correlações próximo aos limites. [CorrectMatch.jl usado nesta reprodução](https://github.com/imperial-aisp/CorrectMatch.jl/tree/008c0c9454bb84853e103470ff22f48328c517f7)
3. **Repetibilidade de um recorte.** Para idade, escolaridade numérica e ocupação, executamos os 100 ensaios por fração descritos no artigo. Esse recorte também aparece no notebook dos autores. O erro de cada ensaio é a diferença absoluta entre a fração estimada de registros únicos e a fração observada. Primeiro calculamos o MAE de cada população, depois a média e o desvio-padrão entre populações, como na Tabela 1. [Notebook dos autores](https://github.com/imperial-aisp/pycorrectmatch/blob/2d7fe088b6c4178592b496e6982455b5d5acf228/demo/demonstration-notebook.ipynb)
4. **Risco individual.** No mesmo recorte de três atributos, ajustamos o modelo a 325 registros e avaliamos 1.000 outros registros, sorteados sem reposição com a semente 20191001. O rótulo de unicidade vem da contagem na população inteira. AUC mede a ordenação dos riscos. O escore de Brier mede o erro quadrático das probabilidades e FDR mede a proporção de falsos positivos entre os casos com risco de unicidade acima de 95%. Para o acerto de uma correspondência aleatória entre registros iguais, usamos as equações 23 e 27 do artigo e comparamos a média estimada com a média empírica de 1 dividido pela frequência do perfil.

O modelo ordena as categorias por frequência. Para avaliar indivíduos, calculamos essa ordem apenas no treino. Adotamos o código original crescente para desempatar e o primeiro posto após os observados para uma categoria ausente do treino. Essa convenção local afetou 45 dos 1.000 registros de teste. O arquivo de resultados identifica quantos passaram pelo limiar da FDR.

## Comparação com a Tabela 1

Erro absoluto médio em pontos percentuais. O desvio-padrão mede a dispersão dos MAEs entre as 50 populações.

| Fração de treino | Reprodução, média ± DP | Artigo, média ± DP |
|---|---:|---:|
| 100% | 3,11 ± 2,63 | 1,80 ± 1,60 |
| 10% | 3,39 ± 2,67 | 2,20 ± 2,00 |
| 5% | 3,25 ± 2,57 | 2,70 ± 2,30 |
| 1% | 2,81 ± 2,38 | 2,70 ± 1,40 |
| 0,5% | 2,76 ± 2,67 | 4,80 ± 3,90 |

A diferença entre os MAEs foi de 0,11 ponto percentual com 1% de treino e de 2,04 pontos com 0,5%. A rodada inicial tem três ensaios por condição e combinações de atributos sorteadas localmente. As diferenças entre as duas séries podem refletir tanto essas escolhas quanto a versão da implementação.

Essa comparação é descritiva. O desvio-padrão da tabela mede a variação do erro entre combinações de atributos. A incerteza de Monte Carlo de cada MAE depende das repetições dentro de cada combinação. Aumentar de três para 100 ensaios melhora a precisão dessa estimativa, mas a seleção de colunas e a equivalência com a implementação de 2019 continuam em aberto. A proximidade de duas médias em uma fração de treino, isoladamente, não demonstra a reprodução quantitativa da Tabela 1.

![Unicidade e erro absoluto médio na ADULT](../results/adult_3x.png)

## Resultados do recorte de três atributos

Com 1% de treino, a média das 100 estimativas foi **10,92%** de registros únicos, frente a **6,68%** observados. O MAE foi **4,24 pontos percentuais**. A estimativa excedeu a observação até com treino integral, quando a média foi 8,64%. Esse padrão ajuda a distinguir o erro do modelo da variabilidade entre amostras.

No teste individual, 72 dos 1.000 registros eram únicos. A AUC foi **0,901** e o Brier foi **0,0714**, acima do valor **0,0668** obtido atribuindo a todos a unicidade populacional conhecida. Assim, o modelo ordenou bem os casos por risco, mas a previsão constante teve menor erro quadrático nesse teste. Dos 15 casos com probabilidade de unicidade acima de 95%, cinco tinham duplicatas na população (FDR de 33,3%). A probabilidade média estimada de acertar uma correspondência foi 25,74%, frente a 17,77% calculados pelas frequências observadas. Esses resultados individuais cobrem um recorte. A Tabela Suplementar 1 agrega 50 populações ADULT.

## Execução

Em uma máquina com Julia 1.10.10 no PATH, execute os comandos na raiz deste projeto. O primeiro instala as versões do manifesto. O Python é opcional e serve apenas para gerar a figura.

```sh
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. --threads=4 reproduzir.jl
julia --project=. --threads=4 corpus.jl 3
```

Nesta máquina, o executável está em `.runtime/julia-1.10.10/bin/julia`. Para usar as dependências já instaladas no projeto, execute `export JULIA_DEPOT_PATH="$PWD/.runtime/depot"` e use o caminho do executável no lugar de `julia`.

A rodada inicial sobre o conjunto de 50 populações usa três ensaios por população e fração, totalizando 750 ajustes. Para executar os 100 por condição da Tabela 1, use `julia --project=. --threads=4 corpus.jl 100`. Os resultados recebem o sufixo `100x`. Cada ensaio tem uma semente própria. Os primeiros três de cada condição usam as mesmas sementes em ambas as configurações.

Para gerar a figura novamente, instale `matplotlib==3.10.8` e execute `python grafico.py 3` (ou `python grafico.py 100` para os resultados da rodada estendida).

## Arquivos de resultados

| Arquivo em `results/` | Conteúdo |
|---|---|
| `contagens.csv` e `exemplo_original.csv` | Contagem exata por conjunto de atributos e execução do exemplo completo e subamostrado |
| `corpus_resumo_3x.csv` | MAE local e publicado para cada fração, com desvio-padrão entre as 50 populações |
| `corpus_populacoes_3x.csv` e `corpus_ensaios_3x.csv` | Atributos, valor observado e MAE por população, estimativa, semente e erro por ensaio |
| `unicidade.csv` e `ensaios.csv` | Resumo e 500 ensaios no recorte de três atributos |
| `individual.csv` | AUC, Brier, FDR e acerto médio no teste individual |
| `adult_3x.png` | Comparação visual da reprodução inicial com a Tabela 1 |
