# Execução e verificação

Execute na raiz do projeto com Julia 1.10.10, o Manifest.toml fornecido e Python 3 com NumPy e Matplotlib. Para preparar os dados e calcular as métricas, o dicionário SAS é suficiente. A preparação verifica os hashes dos dois arquivos ZIP e dos resultados constam também o fluxo de elegibilidade e os campos utilizados.

```sh
julia --project=. -e 'using Pkg; Pkg.instantiate()'
python3 pnad/preparar.py
julia --startup-file=no --project=. pnad/verificar_quantis.jl
julia --startup-file=no --project=. -t 6 pnad/populacao.jl
python3 pnad/rodar_individual.py --julia julia --processos 3
julia --startup-file=no --project=. pnad/particoes.jl
python3 pnad/analisar.py
python3 pnad/figura.py
python3 pnad/arquivar.py
python3 pnad/relatorio.py
```

A execução local usou o binário `.runtime/julia-1.10.10/bin/julia`, o depósito `.runtime/depot` e o Python de `.runtime/grafico` (3.12.14, NumPy 2.5.5 e Matplotlib 3.10.8) para a análise e a figura. A fonte dos dados, os hashes e o desenho fixado estão em [proveniência](../results/pnad/proveniencia.json) e [protocolo](PROTOCOLO.md). Para verificar a integridade dos arquivos entregues, executar `shasum -a 256 -c pnad/SHA256SUMS` na raiz do projeto.

Os dados brutos somam cerca de 200 MiB comprimidos, lidos sem extrair o arquivo de texto de 1,65 GB.

Para recalcular somente tabelas e figura, preparar os dados e executar `pnad/analisar.py` e `pnad/figura.py` com [ensaios.zip](../results/pnad/ensaios.zip) em `results/pnad`. O leitor usa o ZIP quando faltam os arquivos avulsos. Para repetir a verificação independente das partições a partir do ZIP, descompactá-lo em `results/pnad` e executar `pnad/particoes.jl`. Este verificador regenera os índices de treino e de teste em Julia e confere cada ocorrência de categoria inédita. O verificador em Python recalcula as frequências por tuplas diretamente dos microdados, confronta as 100.000 linhas de teste e avalia a integridade das 40.000 contagens sintéticas. Os lotes populacionais e individuais são gravados atomicamente e podem ser retomados. Para refazer as simulações do zero, usar uma nova cópia do projeto sem os diretórios de lotes descompactados.

## Detalhes numéricos

O ajuste usa CorrectMatch.jl 1.3.2, marginais selecionadas por BIC em todas as frações e informação mútua ajustada. Cada par usa amostras de 10.000 linhas no ajuste de correlação. A biblioteca calcula separadamente a projeção semidefinida positiva para cada conjunto de colunas. No cálculo de unicidade, conjuntos com covariâncias compatíveis compartilham uma população sintética dentro do bloco. O código verifica que a submatriz simulada coincide, até tolerância absoluta de 10⁻¹⁰, com a obtida pelo ajuste do subconjunto. Isso preserva a distribuição de cada projeção. O intervalo de Monte Carlo usa o bloco inteiro como unidade, conservando a dependência. A geração usa a transformação de quantis da própria biblioteca. Nos intervalos em que os dois extremos têm quantil idêntico, reutiliza-se o valor. O teste de equivalência compara o ajuste e 20.000 registros simulados do trio com a implementação de referência usando as mesmas sementes. Um segundo teste compara 23.071 probabilidades, incluindo fronteiras e caudas, para cada uma das quatro famílias de marginais.

A etapa individual usa a rotina oficial de integração, com 100 avaliações por combinação distinta de postos e com memória de resultados idênticos. Cada projeção roda em um processo próprio para isolar o estado interno da biblioteca Fortran. As categorias são ordenadas por frequência decrescente no treino com desempate pelo código original. Um perfil de frequência f tem acerto empírico 1/f sob escolha uniforme entre registros compatíveis. A referência de Brier usa a fração única conhecida no arquivo completo, uma referência descritiva com informação da população. Repetir a integração com outra plataforma ou biblioteca numérica pode produzir pequenas diferenças.

No arquivo de ensaios, os identificadores de projeção referem-se a [desenho.csv](../results/pnad/desenho.csv). O campo `linha_analitica` é o índice de linha do recorte, contado a partir de um e usado para auditoria do particionamento. Os resumos em `risco.csv` calculam a média da AUC, do Brier e do acerto dando o mesmo peso a cada projeção elegível. A FDR agrupa numeradores e denominadores. Os intervalos exploratórios de AUC e FDR resultam de 5.000 reamostragens das projeções com reposição. O trio foi fixado por desenho e as demais projeções compartilham atributos e pessoas, o que limita a generalização desses intervalos.
