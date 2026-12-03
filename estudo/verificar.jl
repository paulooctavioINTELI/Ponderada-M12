include("blocos.jl")

function validate_methods()
    BLAS.set_num_threads(1)
    x = read_adult()
    # Ajuste decomposto versus chamada pública sobre diversas amostras e números de atributos.
    for (seed,n,cols) in [(81,32561,[4,8]),(82,325,[1,3,5]),(83,162,[1,2,5,8,9])]
        indices = randperm(Xoshiro(seed),N)[1:n]
        train = x[indices,cols]
        Random.seed!(seed)
        direct = fit_mle(GaussianCopula,train;exact_marginal=false)
        Random.seed!(seed)
        margins,raw = raw_parameters(train)
        reconstructed = subset_model(margins,raw,collect(eachindex(cols)))
        @assert isequal(direct.marginals,reconstructed.marginals)
        @assert isapprox(direct.Σ.mat,reconstructed.Σ.mat;rtol=0,atol=1e-12)
        Random.seed!(seed+1)
        sample_direct = rand(direct,N)
        Random.seed!(seed+1)
        @assert sample_direct == rand(reconstructed,N)
    end
    # Probabilidades de retângulos com limites mistos (incluindo infinitos).
    lower = C.norminvcdf.([0.0,.3,.1])
    upper = C.norminvcdf.([.4,1.0,.8])
    _,prob,status = C.call_mvndst(lower,upper,Matrix{Float64}(I,3,3))
    @assert status==0 && isapprox(prob,.4*.7*.7;atol=1e-6,rtol=0)
    # Identidade bivariada exata para quadrantes normais correlacionados.
    for rho in (0.0,.5,-.4)
        _,p,status = C.call_mvndst([-Inf,-Inf],[0.,0.],[1. rho;rho 1.])
        @assert status==0 && isapprox(p,.25+asin(rho)/(2pi);atol=1e-7,rtol=0)
    end
    # Repetir blocos em outro processo Julia, quando os CSVs de trabalho estão presentes.
    for (f,k) in [(1,1),(4,1),(5,1)]
        path = joinpath(BLOCKS, "f$(f)_r$(k).csv")
        isfile(path) || continue
        rows = readdlm(path, ',', String; skipstart=1)
        idx, checksum = block_sample(TRAIN_SIZES[f],parse(Int,rows[1,6]))
        @assert all(rows[:,7] .== checksum)
        Random.seed!(parse(Int,rows[1,8]))
        m, raw = raw_parameters(x[idx,1:(f == 4 ? 11 : 10)])
        for j in unique([1,25,50,size(rows,1)])
            cols = parse.(Int,split(rows[j,3],"|"))
            g = subset_model(m,raw,cols)
            Random.seed!(parse(Int,rows[j,9]))
            @assert uniqueness(rand(g,N)) == parse(Float64,rows[j,11])
        end
    end
    println("Ajustes, populações sintéticas, probabilidades analíticas e blocos disponíveis verificados.")
end
validate_methods()
