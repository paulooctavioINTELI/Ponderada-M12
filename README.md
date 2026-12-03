# Reprodução do estudo de unicidade de Rocher et al. na ADULT

Com **325 registros de treino (1%)**, o erro absoluto médio da estimativa de unicidade foi **2,67 pontos percentuais**, frente a **2,70** publicados. Com **162 registros (0,5%)**, obtivemos **2,69 pontos**, frente a **4,80**. A proximidade observada em 1% não se estendeu a toda a curva da Tabela 1. Foram executadas 100 repetições para cada uma das 50 combinações de atributos e das cinco frações de treino, totalizando **25.000 estimativas populacionais**. [Artigo, Tabela 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6650473/#Tab1) · [Resultados numéricos](results/academico/comparacao_tabela1.csv)

## Pergunta e protocolo

Estimamos a fração de registros cuja combinação de atributos ocorre exatamente uma vez na população de referência. Para cada ensaio, ajustamos uma cópula gaussiana a uma amostra sem reposição, geramos uma população de 32.561 registros e comparamos a unicidade gerada com a contagem exata na ADULT. O arquivo de entrada é idêntico, byte a byte, ao distribuído pelos autores nos repositórios Julia e Python. O CSV original, o manifesto do ambiente e os resultados por ensaio acompanham o projeto. [Dados usados](data/adults.csv) · [Origem no repositório dos autores](https://github.com/imperial-aisp/CorrectMatch.jl/blob/2ec2dad/examples/adult.csv.gz)

A rodada acadêmica mantém as 50 combinações do piloto. As combinações e sementes usadas para produzir os agregados do artigo não foram localizadas. O nosso sorteio dentre os dez atributos descritos no suplemento produziu projeções de dois a oito atributos e unicidades observadas entre 0,09% e 68,38%. Em cada repetição usamos as mesmas linhas nas 50 projeções e compartilhamos o ajuste das marginais e das correlações bivariadas comuns. A correção da matriz de correlação e a geração da população sintética são feitas por projeção. Os 100 blocos são independentes dentro de cada fração. [Protocolo e decisões metodológicas](estudo/PROTOCOLO.md) · [Métodos suplementares dos autores](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41467-019-10933-3/MediaObjects/41467_2019_10933_MOESM1_ESM.pdf)

## Unicidade populacional

Todos os valores de erro na tabela estão em pontos percentuais. O intervalo de Monte Carlo quantifica a precisão do MAE local para as 50 combinações fixadas. A coluna de desvio-padrão mostra quanto o MAE varia **entre combinações**. Uma diferença positiva indica maior erro local.

| Treino | Registros | MAE local | IC Monte Carlo de 95% | DP entre combinações | MAE publicado | Diferença |
|---|---:|---:|---:|---:|---:|---:|
| 100% | 32.561 | 3,07 | 3,06–3,09 | 2,55 | 1,80 | +1,27 |
| 10% | 3.256 | 3,35 | 3,30–3,40 | 2,63 | 2,20 | +1,15 |
| 5% | 1.628 | 3,24 | 3,18–3,31 | 2,54 | 2,70 | +0,54 |
| 1% | 325 | 2,67 | 2,54–2,80 | 2,09 | 2,70 | −0,03 |
| 0,5% | 162 | 2,69 | 2,55–2,84 | 2,10 | 4,80 | −2,11 |

A diferença de 2,11 pontos no menor treino é grande frente à variação de Monte Carlo local. Ela permanece compatível com diferenças de composição entre os conjuntos de atributos, de implementação ou de protocolo. Os dados públicos fornecem estatísticas agregadas, o que impede parear a nossa combinação individual à dos autores para testar equivalência. [MAEs por população](results/academico/populacoes.csv)

![Comparação de erro e unicidade da ADULT](results/academico/comparacao_adult.png)

## Sensibilidade à renda e à implementação

Os dez atributos do suplemento juntos produzem **24.802 registros únicos (76,17%)**. Nenhum subconjunto deles pode ter unicidade maior, pois remover atributos apenas junta perfis. O CSV com a coluna de renda tem **25.850 únicos (79,39%)**, valor que arredonda para o máximo de 79,4% da Tabela 1. Isso identifica uma discrepância verificável, mas a coincidência numérica por si só não determina a lista de colunas de 2019. [Contagens exatas](results/contagens.csv)

Na análise pareada de 1% de treino, acrescentamos renda a cada uma das 50 combinações com os mesmos sorteios de linhas e 100 repetições. O MAE passou de **2,67 para 3,41 pontos percentuais**. A diferença média foi **+0,74 ponto**, com IC de Monte Carlo de 95% de **+0,71 a +0,77**. É o efeito de acrescentar renda a esses recortes da ADULT sob o modelo escolhido. [Contraste pareado](results/academico/sensibilidade_renda.csv)

Executamos também **60 pares** com o código público de novembro de 2019 e o pacote atual, em dois recortes, três frações e dez amostras por condição. Todos produziram uma estimativa nos dois ambientes. A diferença entre os MAEs médios (atual menos histórico) variou de **−0,54 a +0,11 ponto percentual** entre as seis condições. Os seis intervalos pareados incluíram zero. Com dez pares por condição e sem margem de equivalência definida, esses resultados não estabelecem equivalência entre versões. A comparação inclui diferenças de Julia, dependências, compilação e arquitetura. [Resultados históricos pareados](results/academico/comparacao_versoes.csv) · [Detalhes do ambiente histórico](estudo/EXECUCAO.md)

## Risco individual

Com 325 registros de treino e 1.000 registros fora do treino por combinação, a **AUC média foi 0,926** (DP 0,054; intervalo exploratório de bootstrap 0,911–0,942). Em 48 das 50 populações, o teste continha tanto perfis únicos como repetidos, permitindo calcular a AUC. A Tabela Suplementar 1 informa **0,91 ± 0,05** para a ADULT. As 50.000 avaliações correspondem a observações em diferentes projeções das mesmas pessoas. [Resultados por população](results/academico/risco_por_populacao.csv) · [Suplemento, Tabela S1](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41467-019-10933-3/MediaObjects/41467_2019_10933_MOESM1_ESM.pdf)

O Brier médio foi **0,1038** para o modelo e **0,1226** para a previsão constante igual à unicidade conhecida da população. A diferença de **−0,0189** teve intervalo exploratório de **−0,0298 a −0,0085**. A cópula ordenou os riscos e reduziu o erro quadrático médio em relação à referência constante. Já no extremo superior, **1.439 das 6.938** previsões de unicidade acima de 95% correspondiam a registros repetidos. Essa FDR agrupada de **20,74%** ficou acima dos **12,37%** publicados para a ADULT. A média simples das FDRs locais foi **31,00%** nas 46 populações com ao menos um positivo predito. Os pesos da agregação e a composição dos testes importam para essa comparação.

| Limiar do escore | Positivos preditos | Falsos positivos | FDR local agrupada | FDR publicada |
|---|---:|---:|---:|---:|
| >90% | 8.747 | 2.244 | 25,65% | 15,62% |
| >95% | 6.938 | 1.439 | 20,74% | 12,37% |
| >99% | 4.038 | 464 | 11,49% | 7,62% |

**Categorias inéditas.** Em 2.676 das 50.000 avaliações, pelo menos um atributo tinha um valor ausente do treino daquela população. Ao atribuir a esse valor o último posto observado, a AUC média passou de 0,9264 para 0,9259 e a FDR agrupada acima de 95% passou de 20,74% para 20,64%. Restringir o teste às 47.324 avaliações apenas com valores já vistos produziu AUC média de 0,9204 (47 populações elegíveis) e FDR de 23,55%. Essa última comparação também altera as pessoas avaliadas. [Análises de sensibilidade](results/academico/risco_resumo.csv) · [Intervalos de bootstrap](results/academico/incerteza_individual.csv)

**Probabilidade de acerto.** Para uma escolha aleatória entre registros de mesmo perfil, o acerto empírico é 1 dividido pela frequência desse perfil na população. Nas avaliações primárias, a média estimada foi **36,89%**, frente a **27,14%** pelas frequências reais. Uma AUC alta para a classificação de unicidade pode coexistir com superestimação dessa probabilidade de acerto.

![Discriminação e falsas descobertas na ADULT](results/academico/risco_individual.png)

## Alcance da reprodução

Conseguimos repetir a baixa ordem de grandeza do erro com 1% de treino e a boa discriminação individual na ADULT. A evolução do erro na menor amostra e o percentual de falsos positivos entre as previsões de alto risco divergiram dos valores publicados. A incerteza de Monte Carlo caracteriza a precisão da simulação nas combinações locais. Permanecem desconhecidos os recortes exatos da publicação, o ambiente original do manuscrito e a regra histórica para categorias inéditas no teste. Esta etapa avalia a ADULT; os resultados dos demais corpora e do censo de Massachusetts requerem experimentos próprios.

## Materiais para reanálise

- [Protocolo](estudo/PROTOCOLO.md) e [guia de execução](estudo/EXECUCAO.md), com as escolhas feitas após o piloto, versões, parâmetros e limitações.
- [Resultados brutos em ZIP](results/academico/dados_de_execucao.zip), [partições individuais](results/academico/particoes_individuais.csv), [hashes das amostras](results/academico/hashes_amostras.csv) e [verificação SHA-256 dos arquivos](estudo/SHA256SUMS).
- [Código de análise independente](estudo/analisar.py). Na raiz do projeto, `python3 estudo/analisar.py` refaz os resumos a partir do ZIP, com Python padrão. Para os ajustes e as figuras, os comandos completos estão no guia.
- [Relatório do piloto](estudo/PILOTO.md). Seus resultados permanecem disponíveis para identificar o que mudou na rodada acadêmica.

**Referências.** Rocher L., Hendrickx J. M. e de Montjoye Y.-A. (2019). *Estimating the success of re-identifications in incomplete datasets using generative models*. Nature Communications 10, 3069. Becker B. e Kohavi R. (1996). *Adult*. UCI Machine Learning Repository. Usamos a versão processada disponibilizada pelos autores do estudo. [Artigo](https://doi.org/10.1038/s41467-019-10933-3) · [Dados de origem e licença](https://doi.org/10.24432/C5XW20) · [CorrectMatch.jl](https://github.com/imperial-aisp/CorrectMatch.jl) · [pycorrectmatch](https://github.com/imperial-aisp/pycorrectmatch)
