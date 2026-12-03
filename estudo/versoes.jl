# Compatível com Julia 1.5 e 1.10. Executar uma vez em cada ambiente.
using CorrectMatch, DelimitedFiles, Random, SHA, Statistics, LinearAlgebra
function compare_environment(label)
    BLAS.set_num_threads(1)
    root = dirname(@__DIR__)
    input = joinpath(root,"data","adults.csv")
    @assert bytes2hex(open(sha256,input)) == "8dcd2d5b00b14200016663e121e0d6784109bb1a6d49eab280025dad5cb7c756"
    x = readdlm(input, ',', Int; skipstart=1)
    output = joinpath(root,"results","academico","versoes")
    mkpath(output)
    for r in 1:10
        path = joinpath(output, "$(label)_r$(r).csv")
        isfile(path) && continue
        perm = sortperm([bytes2hex(sha256("adult-versoes-$r-$i")) for i in axes(x,1)])
        mktemp(output) do tmp, io
            println(io,"ambiente,julia,recorte,n_treino,ensaio,sha256_linhas,semente,observada,estimada,erro_absoluto,status")
            for (p,cols) in enumerate(([1,3,5],[1,8,4,6,7,2])), n in (32561,325,162)
                ids = n == size(x,1) ? collect(1:n) : perm[1:n]
                checksum = bytes2hex(sha256(join(ids,",")))
                seed = 40000*r + 11*n + p
                truth = uniqueness(x[:,cols])
                estimate, err, status = try
                    Random.seed!(seed)
                    g = fit_mle(GaussianCopula,x[ids,cols];exact_marginal=false)
                    u = uniqueness(rand(g,size(x,1)))
                    (u,abs(u-truth),"ok")
                catch e
                    e isa InterruptException && rethrow()
                    @warn "Falha no ajuste pareado" label p n r exception=(e,catch_backtrace())
                    ("","",string(typeof(e)))
                end
                println(io, join((label, VERSION, p, n, r, checksum, seed, truth, estimate, err, status),','))
            end
            close(io)
            mv(tmp,path;force=true)
        end
    end
end
compare_environment(only(ARGS))
