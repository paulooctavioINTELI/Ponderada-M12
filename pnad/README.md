# Replicação brasileira de Rocher, Hendrickx e de Montjoye

**PNAD Contínua, 4º trimestre de 2023.** Com 2.023 registros de treino (1% do recorte), o CorrectMatch estimou a proporção de registros únicos com erro absoluto médio de **3,08 pontos percentuais** nas 50 combinações de atributos estudadas. Para ordenar perfis individuais por probabilidade de unicidade, a AUC média foi **0,899**, calculada nas 48 combinações com as duas classes no teste.

## Desenho e população de referência

Dos 473.206 registros do arquivo oficial, 360.607 tinham 18 anos ou mais. Desses, 202.311 estavam ocupados na semana de referência. A chave de pessoa foi verificada em todo o recorte, com as 27 UFs representadas. Cada registro recebeu peso um. A contagem exata no arquivo constitui a referência observável para validar as estimativas. Inferências para a população brasileira exigiriam tratar o desenho amostral do IBGE e a frequência de perfis entre pessoas que ficaram fora da pesquisa. [Microdados do trimestre](https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_042023_20250815.zip) · [Planejamento amostral do IBGE](https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Notas_metodologicas/notas_metodologicas.pdf#page=21)

Repetimos o desenho local aplicado à ADULT em uma nova base. A primeira combinação reuniu idade, anos de estudo e grupo ocupacional. Sorteamos outras 49 entre os subconjuntos de dois a nove atributos. As variáveis adicionais foram sexo, cor ou raça, UF, posição na ocupação, grupamento de atividade e horas habituais no trabalho principal. Em cada condição, 100 blocos de ajuste e simulação produziram 100 estimativas por combinação, cada uma para um arquivo sintético de 202.311 linhas. Nas duas condições com renda, o tratamento acrescentou a faixa de rendimento habitual à mesma combinação com as mesmas linhas de treino. [Protocolo local anterior à medição](PROTOCOLO.md) · [Atributos de cada combinação](../results/pnad/desenho.csv) · [Artigo original](https://doi.org/10.1038/s41467-019-10933-3)

## Unicidade no arquivo

Um registro é único quando a combinação selecionada de atributos ocorre uma única vez nas 202.311 linhas. Para cada bloco medimos a diferença absoluta entre as proporções sintética e observada e tiramos a média das 50 combinações. A tabela expressa o erro e sua dispersão em pontos percentuais. O intervalo de 95% mede a incerteza de Monte Carlo nas repetições desse desenho. A coluna ADULT traz a replicação local sob a fração ou o tamanho de treino indicado.

| Treino | Registros PNAD | MAE PNAD | IC 95% de Monte Carlo | DP entre combinações | MAE ADULT |
|---|---:|---:|---:|---:|---:|
| 100% | 202.311 | 2,84 | 2,84 a 2,85 | 3,30 | 3,07 |
| 10% | 20.231 | 2,64 | 2,63 a 2,65 | 3,30 | 3,35 |
| 5% | 10.115 | 2,65 | 2,64 a 2,67 | 3,30 | 3,24 |
| 1% | 2.023 | 3,08 | 3,04 a 3,12 | 3,35 | 2,67 |
| 0,5% | 1.011 | 3,26 | 3,20 a 3,32 | 3,21 | 2,69 |
| 325 registros | 325 | 3,61 | 3,50 a 3,71 | 2,73 | 2,67 |

Ao igualar a fração de 1%, o modelo dispõe de 2.023 registros na PNAD e 325 na ADULT. Ao igualar o treino em 325 pessoas, essas frações passam a 0,161% e 0,998%, respectivamente. Os arquivos também diferem em cobertura, número de categorias e composição das projeções. Esses contrastes descrevem a transferência do método entre os dois arquivos. [Estimativas por combinação](../results/pnad/por_projecao.csv) · [Resultados da ADULT](../results/academico/comparacao_tabela1.csv)

![Erro de estimação e concordância entre frações de unicidade observadas e estimadas](../results/pnad/resultado.png)

No painel esquerdo, as barras representam os intervalos de Monte Carlo de 95%. No direito, cada ponto é uma combinação e a coordenada vertical é a média das 100 simulações.

A escolha das colunas mudou substancialmente a unicidade observada. Em 2 das 50 combinações, todos os registros tinham pelo menos um perfil idêntico. Na combinação com maior unicidade (projeção 41), 177.078 registros (87,53%) eram únicos. As combinações estudadas constituem um subconjunto das combinações possíveis.

**Trio idade, escolaridade e ocupação.** Na PNAD, 1.324 dos 202.311 registros são únicos (0,65%). Com 325 registros de treino, a estimativa média foi 2,97% e o MAE foi 2,31 p.p. Na ADULT, a contagem observada foi 6,68% e a estimativa média para 325 registros foi 10,92%. As idades estão em anos completos. A PNAD usa 17 categorias de anos de estudo e 11 grupos ocupacionais, com codificações próprias. [Resultados do trio na ADULT](../results/unicidade.csv)

## Sensibilidade à inclusão da renda

As 4.438 rendas em branco foram mantidas numa categoria própria. A diferença abaixo é o MAE da projeção com renda menos o MAE da mesma projeção sem renda. Um valor positivo indica maior erro ao acrescentar a renda. [Contrastes pareados](../results/pnad/efeito_renda.csv)

| Registros de treino | Diferença de MAE (p.p.) | IC 95% de Monte Carlo (p.p.) |
|---:|---:|---:|
| 2.023 | 2,13 | 2,10 a 2,15 |
| 325 | 2,43 | 2,35 a 2,50 |

## Previsões individuais fora do treino

Para cada combinação, reservamos 1.000 registros e usamos o mesmo teste para dois treinos aninhados. Isso gera 50.000 avaliações por tamanho de treino. Uma pessoa pode contribuir em mais de uma combinação. A AUC mede ordenação entre registros únicos e repetidos. O Brier mede o erro quadrático das probabilidades e valores menores são melhores. A referência constante usa a fração única observada no arquivo para aquela combinação.

| Treino | AUC média (intervalo exploratório de 95%) | Combinações com AUC | Brier | Brier constante | Acerto médio estimado | Acerto médio observado¹ |
|---:|---:|---:|---:|---:|---:|---:|
| 325 | 0,882 (0,858 a 0,905) | 48/50 | 0,092 | 0,077 | 32,16% | 22,86% |
| 2.023 | 0,899 (0,876 a 0,921) | 48/50 | 0,073 | 0,077 | 29,50% | 22,86% |

¹ Média de 1/f, em que f é a frequência exata do perfil e todos os registros compatíveis têm a mesma chance de serem escolhidos. O experimento mede unicidade e probabilidade de acerto sob essa regra. A avaliação foi feita somente com as frequências do arquivo público.

Entre os perfis cujo escore de unicidade excedeu o limiar, a taxa de falsas descobertas (FDR) é a proporção que apareceu mais de uma vez no arquivo. O denominador varia com o limiar. Os intervalos exploratórios de AUC e FDR reamostram as 50 combinações de atributos 5.000 vezes.

| Treino | Limiar estrito | Perfis sinalizados | Repetidos entre os sinalizados | FDR | Intervalo exploratório de 95% | Combinações com sinalizações |
|---:|---:|---:|---:|---:|---:|---:|
| 325 | > 90% | 7.695 | 2.038 | 26,48% | 20,55 a 35,68% | 36/50 |
| 325 | > 95% | 6.215 | 1.297 | 20,87% | 16,18 a 28,97% | 36/50 |
| 325 | > 99% | 3.814 | 470 | 12,32% | 8,91 a 18,44% | 31/50 |
| 2.023 | > 90% | 6.463 | 1.262 | 19,53% | 15,44 a 26,22% | 36/50 |
| 2.023 | > 95% | 5.169 | 771 | 14,92% | 11,31 a 20,84% | 33/50 |
| 2.023 | > 99% | 3.041 | 256 | 8,42% | 5,53 a 12,49% | 27/50 |

Com 325 registros de treino, a ADULT apresentou AUC média de 0,926 e FDR de 20,74% acima do limiar de 95%. A análise brasileira também avaliou os perfis contendo categorias inéditas no treino, atribuindo-lhes o primeiro posto após os observados, o último posto observado, ou restringindo o cálculo aos perfis com todas as categorias observadas. As três variantes estão disponíveis, com a contagem de casos elegíveis. [Risco e sensibilidades na PNAD](../results/pnad/risco.csv) · [Risco na ADULT](../results/academico/risco_resumo.csv)

## Material de replicação

O pacote inclui resultados de 30.000 estimativas populacionais primárias, 10.000 estimativas com renda e 100.000 avaliações individuais pareadas. A auditoria reconstruiu as 600 amostras de treino populacionais e os 50 particionamentos individuais, verificou a ausência de sobreposição entre treino e teste e conferiu as frequências reais por uma segunda implementação. Os hashes identificam os dados de entrada, o código e os resultados. [Instruções de execução e detalhes do ajuste](EXECUCAO.md) · [Ensaios em ZIP](../results/pnad/ensaios.zip) · [Proveniência dos dados](../results/pnad/proveniencia.json) · [Hashes de integridade](SHA256SUMS)
