# SPDX-License-Identifier: GPL-3.0-or-later
# raw_parameters e subset_model adaptam o ajuste em src/GaussianCopula.jl de
# CorrectMatch.jl (Rocher, Hendrickx e de Montjoye), copyright 2019 UCLouvain
# e Imperial College London. A licença acompanha este arquivo em LICENSE-CorrectMatch.
include("../reproduzir.jl")
const C = CorrectMatch.Copula
const STUDY = joinpath(RESULTS, "academico")
const BLOCKS = joinpath(STUDY, "blocos")
const DESIGN = shuffle(Xoshiro(2019), filter(m -> count_ones(m) >= 2, 1:1023))[1:50]
const COLS = [findall(j -> !iszero(mask & (1 << (j-1))), 1:10) for mask in DESIGN]
const TREATMENTS = ["principal", "com_renda"]

function block_sample(n, seed)
    perm = randperm(Xoshiro(seed), N)
    idx = n == N ? collect(1:N) : perm[1:n]
    return idx, bytes2hex(sha256(join(idx, ",")))
end

function raw_parameters(train)
    marginals = C._extract_marginals(train, false)
    mi = C.mutual_information(train; normalize=false, adjusted=true)
    d = size(train, 2)
    corr = Matrix{Float64}(I, d, d)
    for i in 1:d, j in (i+1):d
        if mi[i,j] >= 1e-5
            objective(t) = C.obj_using_samples(t, 10000, marginals[[i,j]], mi[i,j])
            corr[i,j] = corr[j,i] = C.find_zero(objective, (-eps(), 1+eps()), C.Bisection())
        end
    end
    return marginals, corr
end

# Mesma projeção usada em CorrectMatch 1.3.2, aplicada à submatriz bruta.
function subset_model(marginals, corr, cols)
    d, v = eigen(corr[cols,cols])
    a = v * Diagonal(max.(d, 1e-10)) * v'
    return GaussianCopula(C.PDMat((a+a')/2), marginals[cols])
end

function verify_decomposition(x)
    cols = [1,3,5,8]
    train = x[1:325, cols]
    Random.seed!(777)
    direct = fit_mle(GaussianCopula, train; exact_marginal=false)
    Random.seed!(777)
    m, r = raw_parameters(train)
    split = subset_model(m, r, collect(1:length(cols)))
    @assert isequal(direct.marginals, split.marginals)
    @assert isapprox(direct.Σ.mat, split.Σ.mat; atol=1e-12, rtol=0)
    Random.seed!(778)
    reference = rand(direct, N)
    Random.seed!(778)
    @assert reference == rand(split, N)
end

function run_block(x, truths, f, trial)
    name = joinpath("academico", "blocos", "f$(f)_r$(trial).csv")
    path = joinpath(RESULTS, name)
    n = TRAIN_SIZES[f]
    treatments = n == 325 ? (1:2) : (1:1)
    columns = n == 325 ? 11 : 10
    isfile(path) && return
    seed = 201900000 + 1000*f + trial
    idx, checksum = block_sample(n, seed)
    Random.seed!(seed + 1000000)
    marginals, raw = raw_parameters(x[idx,1:columns])
    rows = Tuple[]
    for t in treatments, (pop, primary) in enumerate(COLS)
        cols = t == 1 ? primary : [primary; 11]
        model = subset_model(marginals, raw, cols)
        simseed = 10000000*f + 10000*trial + pop
        Random.seed!(simseed)
        estimate = uniqueness(rand(model, N))
        truth = truths[t,pop]
        push!(rows, (TREATMENTS[t], pop, join(cols,"|"), n, trial, seed, checksum, seed+1000000,
                     simseed, truth, estimate, abs(estimate-truth)))
    end
    csvfile(name, ["analise","populacao","colunas","n_treino","ensaio","semente_linhas","sha256_linhas",
                   "semente_ajuste","semente_simulacao","observada","estimada","erro_absoluto"], rows)
end

function batch()
    BLAS.set_num_threads(1)
    mkpath(BLOCKS)
    x = read_adult()
    verify_decomposition(x)
    truths = [uniqueness(x[:, t == 1 ? cols : [cols;11]]) for t in 1:2, cols in COLS]
    jobs = [(f,k) for k in 1:100 for f in eachindex(TRAIN_SIZES)]
    Threads.@threads :dynamic for i in eachindex(jobs)
        run_block(x, truths, jobs[i]...)
    end
end
if abspath(PROGRAM_FILE) == @__FILE__
    batch()
end
