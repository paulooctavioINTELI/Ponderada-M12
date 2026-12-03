# SPDX-License-Identifier: GPL-3.0-or-later
include("comum.jl")

# Quando ambos os limites dão o mesmo quantil discreto, todo o intervalo dá esse valor.
const GRID = 1024
quantile_grid(m) = [Int(C.quantile(m,k/GRID)) for k in 1:GRID-1]
function encode_column!(out,u,m,grid)
    @inbounds for i in eachindex(out,u)
        k = floor(Int,u[i]*GRID)
        out[i] = 1 <= k < GRID-1 && grid[k]==grid[k+1] ? grid[k] : Int(C.quantile(m,u[i]))
    end
end
function sample_model(model,n,grids)
    u = C.gaussian_rvs(model.Σ,n)
    sample = Matrix{Int}(undef,size(u))
    for j in axes(u,2)
        encode_column!(view(sample,:,j),view(u,:,j),model.marginals[j],grids[j])
    end
    sample
end
function fast_fit(x)
    m = C._extract_marginals(x,false)
    grids = quantile_grid.(m)
    mi = C.mutual_information(x; normalize=false,adjusted=true)
    @assert all(isfinite,mi)
    d = length(m)
    raw = Matrix{Float64}(I,d,d)
    for i in 1:d, j in i+1:d
        mi[i,j] < 1e-5 && continue
        pair, tabs = m[[i,j]], grids[[i,j]]
        function loss(t)
            t < 0 && return -Inf
            t >= 1 && return Inf
            model = GaussianCopula(C.PDMat([1.0 t;t 1.0]),pair)
            draw = sample_model(model,10000,tabs)
            C.mutual_information(draw;normalize=false,adjusted=true)[2,1]-mi[i,j]
        end
        raw[i,j] = raw[j,i] = C.find_zero(loss,(-eps(),1+eps()),C.Bisection())
    end
    m,raw,grids
end
# Uma mesma simulação pode servir aos subconjuntos cuja matriz projetada
# coincide com a submatriz do grupo. Cada subconjunto mantém sua lei marginal.
function simulate_block(x,f,r)
    file = joinpath("pnad","blocos","f$(f)_r$(r).csv")
    isfile(joinpath(RESULTS,file)) && return
    n = SIZES[f]
    income = f in (4,6)
    columns = income ? 10 : 9
    seed = 20230000+1000*f+r
    idx = n==PN ? collect(1:PN) : randperm(Xoshiro(seed),PN)[1:n]
    checksum = bytes2hex(sha256(join(idx,",")))
    Random.seed!(seed+1000000)
    m, raw, grids = fast_fit(x[idx,1:columns])
    subsets = income ? vcat(PROJECTIONS,[[c;10] for c in PROJECTIONS]) : PROJECTIONS
    groups = Vector{Vector{Int}}()
    members = Vector{Vector{Int}}()
    for i in sortperm(length.(subsets); rev=true)
        cols = subsets[i]
        assigned = false
        for (j,group) in enumerate(groups)
            joined = sort!(union(cols,group))
            if isposdef(Symmetric(raw[joined,joined]-1e-9I))
                groups[j] = joined
                push!(members[j],i)
                assigned = true
                break
            end
        end
        if !assigned
            push!(groups,cols)
            push!(members,[i])
        end
    end
    rows = Tuple[]
    for (g,cols) in enumerate(groups)
        model = subset_model(m,raw,cols)
        simseed = 30000000+f*1000000+r*1000+g
        Random.seed!(simseed)
        draw = sample_model(model,PN,grids[cols])
        for i in members[g]
            localcols = [findfirst(==(c),cols)::Int for c in subsets[i]]
            sub = subset_model(m,raw,subsets[i])
            @assert isapprox(model.Σ.mat[localcols,localcols],sub.Σ.mat;rtol=0,atol=1e-10)
            total = try
                keys = profile_keys(draw,localcols)
                count(==(1),values(C.countmap(keys)))
            catch e
                e isa OverflowError || rethrow()
                count(==(1),values(frequency_map(Tuple.(eachrow(draw[:,localcols])))))
            end
            push!(rows,(n,r,mod1(i,50),Int(i>50),total,seed,checksum,simseed,join(cols,"|")))
        end
    end
    csvfile(file,["n","ensaio","projecao","renda","unicos_sinteticos","semente_linhas","sha256_linhas","semente_simulacao","grupo_simulado"],rows)
end
function batch_pnad()
    BLAS.set_num_threads(1)
    mkpath(joinpath(PDIR,"blocos"))
    x = load_pnad()
    cols = PROJECTIONS[1]
    Random.seed!(7001)
    a,b = raw_parameters(x[1:325,cols])
    Random.seed!(7001)
    m,raw,grid = fast_fit(x[1:325,cols])
    @assert a==m && b==raw
    model = subset_model(m,raw,1:3)
    Random.seed!(7002)
    direct = rand(model,20000)
    Random.seed!(7002)
    @assert sample_model(model,20000,grid)==direct
    csvfile(joinpath("pnad","desenho.csv"),["projecao","colunas"],[(p,join(c,"|")) for (p,c) in enumerate(PROJECTIONS)])
    jobs = [(f,r) for r in 1:100 for f in eachindex(SIZES)]
    Threads.@threads :dynamic for i in eachindex(jobs)
        simulate_block(x,jobs[i]...)
    end
end
if abspath(PROGRAM_FILE)==@__FILE__
    batch_pnad()
end
