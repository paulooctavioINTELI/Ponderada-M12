include("reproduzir.jl")

# A Tabela 1 disponibiliza os agregados. Recriamos o sorteio, com semente própria.
function experiment_corpus(repetitions)
    1 <= repetitions <= 100 || error("Escolha de 1 a 100 ensaios por condição.")
    BLAS.set_num_threads(1)
    x = read_adult()
    eligible = filter(m -> count_ones(m) >= 2, 1:(2^length(ATTRIBUTES)-1))
    masks = shuffle(Xoshiro(2019), eligible)[1:50]
    summary = []
    population_rows = []
    trial_rows = []
    reference = [0.018, 0.022, 0.027, 0.027, 0.048]
    reference_sd = [0.016, 0.020, 0.023, 0.014, 0.039]
    populations = map(masks) do mask
        cols = findall(j -> !iszero(mask & (1 << (j-1))), eachindex(ATTRIBUTES))
        data = x[:, cols]
        (data=data, names=join(ATTRIBUTES[cols], "|"), truth=uniqueness(data))
    end
    for (f, ntrain) in enumerate(TRAIN_SIZES)
        estimates = zeros(repetitions, length(masks))
        Threads.@threads :dynamic for i in eachindex(estimates)
            trial, pop = Tuple(CartesianIndices(estimates)[i])
            seed = 1_000_000 * masks[pop] + 1000 * f + trial
            estimates[i] = estimate_population(populations[pop].data, ntrain, seed)
        end
        maes = Float64[]
        for (pop, population) in enumerate(populations)
            errors = abs.(estimates[:,pop] .- population.truth)
            for trial in 1:repetitions
                seed = 1_000_000 * masks[pop] + 1000 * f + trial
                push!(trial_rows, (pop,ntrain,trial,seed,estimates[trial,pop],errors[trial]))
            end
            push!(maes, mean(errors))
            push!(population_rows, (pop,population.names,ntrain,population.truth,mean(estimates[:,pop]),last(maes)))
        end
        push!(summary, (ntrain,length(masks),repetitions,mean(maes),std(maes),reference[f],reference_sd[f]))
        println("Corpus ADULT, ", ntrain, " registros de treino. MAE = ", mean(maes))
        flush(stdout)
    end
    suffix = "_$(repetitions)x.csv"
    csvfile("corpus_ensaios" * suffix, ["populacao","n_treino","ensaio","semente","estimada","erro_absoluto"], trial_rows)
    csvfile("corpus_populacoes" * suffix, ["populacao","atributos","n_treino","observada","estimativa_media","mae"], population_rows)
    csvfile("corpus_resumo" * suffix, ["n_treino","populacoes","ensaios_por_populacao","mae","dp_entre_populacoes","mae_artigo","dp_artigo"], summary)
end

if abspath(PROGRAM_FILE) == @__FILE__
    experiment_corpus(isempty(ARGS) ? 3 : parse(Int, only(ARGS)))
end
