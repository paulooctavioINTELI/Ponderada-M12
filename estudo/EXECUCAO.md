# Reexecução e auditoria

## Recalcular os resultados a partir dos ensaios

Na raiz do projeto, `python3 estudo/analisar.py` lê os dados originais e o arquivo `results/academico/dados_de_execucao.zip`, confere as contagens e recalcula todos os resumos. O Python usa apenas a biblioteca padrão. Se os 570 CSVs de trabalho estiverem presentes, o programa primeiro recria o ZIP. Para gerar a figura, usar `python3 estudo/figura.py` com Matplotlib 3.10.8.

O ZIP contém 500 blocos populacionais (`blocos/f{fração}_r{ensaio}.csv`), 50 testes individuais (`individual/p{população}.csv`) e dez arquivos por ambiente histórico e atual (`versoes/`). Cada bloco contém os atributos por índice de coluna, as sementes, o hash da lista ordenada de linhas de treino, a fração observada e a estimativa. Os testes contêm escores e frequências suficientes para recalcular AUC, Brier e FDR. A coluna `ordem_teste` é a ordem no teste de cada população. A auditoria cruza cada registro com os índices de `particoes_individuais.csv` e com o CSV original. Confere o rótulo, a presença das categorias no treino, a disjunção das partições e as frequências. Os 500 hashes de amostragem populacional são recalculados separadamente em `hashes_amostras.csv`.

## Reexecutar o experimento

Usar uma cópia limpa do projeto para uma execução independente. Os CSVs de trabalho completos funcionam como pontos de retomada em caso de interrupção. O ZIP entregue pode permanecer no diretório de resultados durante uma nova simulação. O piloto mantém suas saídas em `results/`; a nova rodada escreve em `results/academico/`.

Com Julia 1.10.10 no PATH, executar na raiz:

```sh
julia --startup-file=no --project=. -e 'using Pkg; Pkg.instantiate()'
julia --startup-file=no --project=. estudo/particoes.jl
julia --startup-file=no --project=. estudo/verificar.jl
julia --startup-file=no --project=. --threads=8 estudo/blocos.jl
python3 estudo/rodar_individual.py --julia julia --processos 3
julia --startup-file=no --project=. estudo/versoes.jl atual
```

Nesta máquina, pode-se definir `export JULIA_DEPOT_PATH="$PWD/.runtime/depot"` e usar `.runtime/julia-1.10.10/bin/julia` como executável em todos os comandos acima. O BLAS usa uma thread por ajuste. Cada teste individual roda em um processo Julia separado, com semente própria e sem compartilhar o estado interno da rotina Fortran entre populações. O arquivo `Manifest.toml` fixa a árvore de dependências moderna.

### Ambiente histórico

No macOS com suporte a executáveis Intel (Rosetta em Apple Silicon), executar `sh estudo/historico_macos.sh`. O script prepara Julia 1.5.4 x86_64 e CorrectMatch 1.0.1, commit `50b731272a44f2aba876d1145bdcf6e7cc73eed0` de 05/11/2019. O manifesto desse commit tem SHA-256 `11f037766f11e15b6002c23840caf9a8eb5c425dd86326f50760a70df6481a90`. As versões Julia e a arquitetura diferem entre os ambientes. [Repositório histórico](https://github.com/imperial-aisp/CorrectMatch.jl/tree/50b731272a44f2aba876d1145bdcf6e7cc73eed0)

O endereço do binário nativo de OpenSpecFun usado em 2019 retornou HTTP 404. Mantivemos SpecialFunctions 0.7.2 e OpenSpecFun 0.5.3, registrando uma compilação oficial alternativa para libgfortran5 com SHA-256 `3ce91ef1c169fbc3eff30b3f7c410c0a384067942c16cc97cd86d649029551ba`. O script verifica os arquivos baixados antes de usá-los. O contraste histórico avalia unicidade populacional e dispensa a integração multivariada Fortran da versão de 2019. [Manifesto do binário substituto](https://github.com/JuliaBinaryWrappers/OpenSpecFun_jll.jl/blob/OpenSpecFun-v0.5.3%2B3/Artifacts.toml)

Depois de gerar os dois ambientes, executar `python3 estudo/analisar.py`. Para conferir a identidade dos arquivos da entrega, usar `shasum -a 256 -c estudo/SHA256SUMS` na raiz do projeto.

## Diferenças metodológicas que afetam a leitura

A simulação principal sorteia um conjunto de linhas por repetição e fração, compartilhado pelas combinações de atributos. As combinações compartilham o ajuste das marginais e correlações presentes em ambas. O algoritmo extrai a **submatriz antes da projeção espectral** e gera uma população sintética própria para cada combinação. Extrair a submatriz depois de corrigir uma única matriz global resultaria em outro modelo. A verificação automatizada compara marginais, matrizes e populações sintéticas inteiras com a chamada pública `fit_mle` sob a mesma sequência de operações. Também confere probabilidades gaussianas conhecidas para retângulos e quadrantes.

O MAE de cada população é a média de 100 diferenças absolutas. O erro-padrão de Monte Carlo da média das 50 populações é o desvio-padrão das 100 médias de bloco dividido por dez. Esse cálculo preserva as dependências introduzidas pelo compartilhamento de linhas e parâmetros. O desvio-padrão entre populações, apresentado no artigo, responde a uma pergunta diferente.

A categoria inédita é representada pelo primeiro posto após o suporte observado na política principal e pelo último posto observado na alternativa. Uma categoria fora do suporte de uma marginal categórica tem massa zero sob esse modelo e recebe previsão de unicidade um. A exclusão de registros com categorias inéditas muda a composição do teste. A integração usa as configurações da biblioteca. Os testes analíticos verificam casos conhecidos e não constituem uma avaliação do erro numérico de cada integral.

A avaliação individual relata a AUC média entre populações com ambas as classes. Para FDR, fornece tanto a razão entre os totais de falsos positivos e positivos preditos como a média das FDRs das populações com denominador positivo. São apresentados os denominadores para permitir comparação mesmo quando a agregação original é ambígua. A unidade do bootstrap é a população projetada com todo o seu teste. O erro de Monte Carlo da análise populacional e os intervalos exploratórios da análise individual têm interpretações distintas.

## Ambiente verificado nesta execução

| Componente | Rodada acadêmica | Contraste histórico |
|---|---|---|
| Sistema observado | macOS 15.6.1, Apple Silicon | Mesmo equipamento, processo Intel |
| Julia | 1.10.10, arm64 | 1.5.4, x86_64 |
| CorrectMatch.jl | 1.3.2, árvore `ae13373e921528ab54ff48e698d9b79b56f4cea6` | 1.0.1, commit `50b731272a44f2aba876d1145bdcf6e7cc73eed0` |
| Álgebra linear | OpenBLAS ILP64, uma thread por ajuste | OpenBLAS64, uma thread por ajuste |

O arquivo de ajuste de cópulas da versão histórica executada tem o mesmo objeto Git `7378e1242e816d3592ee213779d5a739e51ca970` que o commit citado. A mudança de 05/11/2019 em relação ao lançamento público inicial simetriza a matriz após a projeção espectral. A data de publicação do artigo (23/07/2019) antecede ambos os commits públicos. O protocolo da rodada foi definido depois do piloto, com acesso aos resultados publicados. Os detalhes da comparação histórica e do bootstrap individual foram especificados durante a execução dos blocos, antes da consolidação dos respectivos contrastes. O documento possui registro local, sem pré-registro externo.
