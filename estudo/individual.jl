include("blocos.jl")

# Um processo por população isola o estado interno da integração Fortran.
function test_population(pop)
    BLAS.set_num_threads(1)
    x = read_adult()[:,COLS[pop]]
    perm = randperm(Xoshiro(6100000 + pop), N)
    train, test = perm[1:325], perm[326:1325]
    @assert isempty(intersect(train, test)) && length(unique(test)) == 1000
    Random.seed!(6200000 + pop)
    model = fit_mle(GaussianCopula, x[train,:]; exact_marginal=false)
    maps = [training_codes(x[train,j], model.marginals[j]) for j in axes(x,2)]
    counts = frequency_map(Tuple.(eachrow(x)))
    baseline = uniqueness(x)
    cache = Dict{Tuple,Tuple{Float64,Float64}}()
    function predict(codes)
        get!(cache, Tuple(codes)) do
            if any(C.pdf(model.marginals[j], codes[j]) == 0 for j in eachindex(codes))
                return (1.0, 1.0)
            end
            p = mean(CorrectMatch.Individual.smooth_weight(model, codes))
            @assert isfinite(p) && 0 <= p <= 1
            return exp((N-1)*log1p(-p)), iszero(p) ? 1.0 : -expm1(N*log1p(-p))/(N*p)
        end
    end
    rows = Tuple[]
    Random.seed!(6300000 + pop)
    for (k, id) in enumerate(test)
        row = x[id,:]
        next = [get(maps[j][1], row[j], maps[j][2]) for j in eachindex(row)]
        last = [get(maps[j][1], row[j], maps[j][2]-1) for j in eachindex(row)]
        u, correct = predict(next)
        alt, _ = predict(last)
        count = counts[Tuple(row)]
        push!(rows, (pop,k,count,Int(next != last),u,alt,correct,baseline))
    end
    mkpath(joinpath(STUDY, "individual"))
    csvfile(joinpath("academico","individual","p$(pop).csv"),
            ["populacao","ordem_teste","frequencia_real","inédito","risco","risco_ultimo_posto","acerto","unicidade_populacao"], rows)
end

if abspath(PROGRAM_FILE) == @__FILE__
    test_population(parse(Int, only(ARGS)))
end
