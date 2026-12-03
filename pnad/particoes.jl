include("comum.jl")
function verify_population()
    allrows_hash = bytes2hex(sha256(join(collect(1:PN),",")))
    for f in eachindex(SIZES), r in 1:100
        n = SIZES[f]
        seed = 20230000+1000*f+r
        digest = if n==PN
            allrows_hash
        else
            rows = randperm(Xoshiro(seed),PN)[1:n]
            bytes2hex(sha256(join(rows,",")))
        end
        file = joinpath(PDIR,"blocos","f$(f)_r$(r).csv")
        open(file) do io
            readline(io)
            for line in eachline(io)
                fields = split(line,',')
                @assert parse(Int,fields[6])==seed && fields[7]==digest
            end
        end
    end
end
function verify_individual()
    x = load_pnad()
    for p in 1:50
        perm = randperm(Xoshiro(450000+p),PN)
        @assert isdisjoint(perm[1:1000],perm[1001:1000+PN÷100])
        cols = PROJECTIONS[p]
        seen = Dict(n => [Set(x[perm[1001:1000+n],j]) for j in cols] for n in (325,PN÷100))
        file = joinpath(PDIR,"individual","p$p.csv")
        open(file) do io
            readline(io)
            for line in eachline(io)
                fields = split(line,',')
                id = parse(Int,fields[4])
                @assert perm[parse(Int,fields[3])] == id
                n = parse(Int,fields[2])
                unseen = any(x[id,j] ∉ s for (j,s) in zip(cols,seen[n]))
                @assert unseen == parse(Int,fields[6])
            end
        end
    end
end
if isempty(ARGS) || ARGS==["populacao"]
    verify_population()
    println("600 amostras populacionais verificadas.")
end
if isempty(ARGS) || ARGS==["individual"]
    verify_individual()
    println("50 partições individuais e categorias inéditas verificadas.")
end
