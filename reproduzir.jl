using CorrectMatch
using DelimitedFiles
using LinearAlgebra
using Random
using SHA
using Statistics

const ROOT = @__DIR__
const DATA = joinpath(ROOT, "data", "adults.csv")
const SHA_ADULT = "8dcd2d5b00b14200016663e121e0d6784109bb1a6d49eab280025dad5cb7c756"
const ATTRIBUTES = split("age workclass education-num marital-status occupation relationship race sex hours-per-week native-country")
const POPULATION = ["age", "education-num", "occupation"]  # recorte do notebook Python dos autores
const N = 32561
const TRIALS = 100
const TRAIN_SIZES = [32561, 3256, 1628, 325, 162]
const RESULTS = joinpath(ROOT, "results")

function read_adult()
    bytes2hex(open(sha256, DATA)) == SHA_ADULT || error("O SHA-256 do arquivo ADULT difere do original.")
    x, header = readdlm(DATA, ',', Int; header=true)
    @assert vec(header) == [ATTRIBUTES; "income"] && size(x) == (N, 11)
    return x
end

function csvfile(name, header, rows)
    mkpath(RESULTS)
    path = joinpath(RESULTS, name)
    mktemp(RESULTS) do tmp, io
        println(io, join(header, ','))
        for row in rows
            println(io, join(row, ','))
        end
        close(io)
        mv(tmp, path; force=true)
    end
end

function estimate_population(data, ntrain, seed)
    Random.seed!(seed)
    train = ntrain == N ? data : data[randperm(N)[1:ntrain], :]
    model = fit_mle(GaussianCopula, train; exact_marginal=(ntrain == N))
    return uniqueness(rand(model, N))
end

function original_example(x)
    rows = []
    for (name, data) in [("csv_com_income", x), ("suplemento", x[:,1:10])]
        truth = uniqueness(data)
        for ntrain in (N, 325)
            seed = 2026000 + ntrain
            estimate = estimate_population(data, ntrain, seed)
            push!(rows, (name, ntrain, seed, truth, estimate, abs(truth - estimate)))
        end
    end
    csvfile("exemplo_original.csv", ["recorte","n_treino","semente","observada","estimada","erro_absoluto"], rows)
end

function population_experiment(x)
    truth = uniqueness(x)
    trials = []
    summary = []
    for (fraction_id, ntrain) in enumerate(TRAIN_SIZES)
        estimates = Vector{Float64}(undef, TRIALS)
        seeds = [2019000 + 1000 * fraction_id + i for i in 1:TRIALS]
        Threads.@threads for i in 1:TRIALS
            estimates[i] = estimate_population(x, ntrain, seeds[i])
        end
        errors = abs.(estimates .- truth)
        append!(trials, [(ntrain, i, seeds[i], truth, estimates[i], errors[i]) for i in 1:TRIALS])
        push!(summary, (ntrain, TRIALS, truth, mean(estimates), std(estimates), mean(errors)))
        println("Treino com ", ntrain, " registros concluído. MAE = ", mean(errors))
        flush(stdout)
    end
    csvfile("ensaios.csv", ["n_treino","ensaio","semente","observada","estimada","erro_absoluto"], trials)
    csvfile("unicidade.csv", ["n_treino","ensaios","observada","estimativa_media","dp_estimativas","mae"], summary)
end

function frequency_map(values)
    counts = Dict{eltype(values),Int}()
    for v in values
        counts[v] = get(counts, v, 0) + 1
    end
    return counts
end

# As marginais da biblioteca ordenam as categorias por frequência decrescente.
function training_codes(column, marginal)
    counts = frequency_map(column)
    ordered = sort!(collect(keys(counts)); by=v -> (-counts[v], v))
    firstcode = Int(minimum(marginal))
    codes = Dict(v => firstcode + i - 1 for (i,v) in enumerate(ordered))
    return codes, firstcode + length(ordered)
end

function individual_experiment(x)
    Random.seed!(20191001)
    perm = randperm(N)
    train = x[perm[1:325], :]
    test = x[perm[326:1325], :]
    model = fit_mle(GaussianCopula, train; exact_marginal=false)
    maps = [training_codes(train[:,j], model.marginals[j]) for j in axes(train,2)]
    counts = frequency_map(Tuple.(eachrow(x)))
    truth = [counts[Tuple(row)] == 1 for row in eachrow(test)]
    scores = Float64[]
    match_scores = Float64[]
    unseen = 0
    for row in eachrow(test)
        # Convenção local para categorias ausentes no treino: primeiro posto além dos observados.
        codes = [get(maps[j][1], row[j], maps[j][2]) for j in eachindex(row)]
        unseen += any(!haskey(maps[j][1], row[j]) for j in eachindex(row))
        # As equações 23 e 27 usam a mesma estimativa da massa da célula.
        p = mean(CorrectMatch.Individual.smooth_weight(model, codes))
        @assert isfinite(p) && 0 <= p <= 1
        push!(scores, exp((N - 1) * log1p(-p)))
        push!(match_scores, iszero(p) ? 1.0 : -expm1(N * log1p(-p)) / (N * p))
    end
    @assert all(s -> isfinite(s) && 0 <= s <= 1, scores)
    positives, negatives = scores[truth], scores[.!truth]
    auc = mean((p > n) + 0.5 * (p == n) for p in positives for n in negatives)
    high = scores .> 0.95
    fp = count(high .& .!truth)
    fdr = any(high) ? fp / count(high) : missing
    brier = mean((scores .- truth).^2)
    empirical_match = mean(1 / counts[Tuple(row)] for row in eachrow(test))
    baseline_brier = mean((uniqueness(x) .- truth).^2)
    header = [
        "n_treino", "n_teste", "unicos_teste", "com_categoria_ausente",
        "auc", "brier", "brier_base_populacional", "acima_095",
        "falsos_positivos", "fdr_095", "acerto_estimado_medio", "acerto_empirico_medio",
    ]
    row = (size(train, 1), length(scores), sum(truth), unseen, auc, brier,
           baseline_brier, count(high), fp, fdr, mean(match_scores), empirical_match)
    csvfile("individual.csv", header, [row])
end

function main()
    BLAS.set_num_threads(1)
    x = read_adult()
    subset = x[:, [findfirst(==(name), ATTRIBUTES)::Int for name in POPULATION]]
    mkpath(RESULTS)
    empirical = [(label, size(data,2), N, round(Int, N * uniqueness(data)), uniqueness(data))
                 for (label,data) in [("suplemento", x[:,1:10]), ("csv_com_income", x), ("recorte", subset)]]
    csvfile("contagens.csv", ["recorte","atributos","registros","unicos","unicidade"], empirical)
    original_example(x)
    individual_experiment(subset)
    population_experiment(subset)
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
