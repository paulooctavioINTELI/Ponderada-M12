include("comum.jl")

function individual(data,pop)
    cols = PROJECTIONS[pop]
    keys = profile_keys(data,cols)
    counts = frequency_map(keys)
    baseline = count(==(1),values(counts))/PN
    splitseed = 450000+pop
    order = randperm(Xoshiro(splitseed),PN)
    test = order[1:1000]
    rows = Tuple[]
    for n in (325,PN÷100)
        train = order[1001:1000+n]
        @assert isdisjoint(test,train)
        fitseed = 23000000+10000*pop+n
        Random.seed!(fitseed)
        sample = data[train,cols]
        model = fit_mle(GaussianCopula,sample; exact_marginal=false)
        maps = [training_codes(sample[:,j],model.marginals[j]) for j in axes(sample,2)]
        cache = Dict{Tuple,Tuple{Float64,Float64}}()
        function predict(codes)
            get!(cache,Tuple(codes)) do
                any(C.pdf(m,c)==0 for (m,c) in zip(model.marginals,codes)) && return (1.0,1.0)
                p = mean(CorrectMatch.Individual.smooth_weight(model,codes))
                @assert isfinite(p) && 0 <= p <= 1
                return exp((PN-1)*log1p(-p)), iszero(p) ? 1.0 : -expm1(PN*log1p(-p))/(PN*p)
            end
        end
        Random.seed!(fitseed+1000000)
        for (i,id) in enumerate(test)
            record = data[id,cols]
            unobserved = any(!haskey(m[1],v) for (m,v) in zip(maps,record))
            next = [get(m[1],v,m[2]) for (m,v) in zip(maps,record)]
            u, match = predict(next)
            last = unobserved ? first(predict([get(m[1],v,m[2]-1) for (m,v) in zip(maps,record)])) : u
            push!(rows,(pop,n,i,id,counts[keys[id]],Int(unobserved),u,last,match,baseline))
        end
    end
    csvfile(joinpath("pnad","individual","p$pop.csv"),
        ["projecao","n","ordem","linha_analitica","frequencia","inedita","risco","ultimo","acerto","base"],rows)
end

BLAS.set_num_threads(1)
mkpath(joinpath(PDIR,"individual"))
using FileWatching.Pidfile: trymkpidlock
pop = parse(Int,only(ARGS))
result = joinpath(PDIR,"individual","p$pop.csv")
trymkpidlock(joinpath(ROOT,".runtime","pnad","p$pop.pid");stale_age=600) do
    isfile(result) || individual(load_pnad(),pop)
end
