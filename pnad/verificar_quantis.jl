include("populacao.jl")

function verificar_quantis()
    marginais = [C.Categorical([0.6,0.4]), CorrectMatch.Marginal.Logarithmic(0.99),
                 C.Geometric(0.03), C.NegativeBinomial(0.78,0.042)]
    bordas = (1:GRID-1)./GRID
    u = [rand(Xoshiro(202304),20000); nextfloat(0.0); prevfloat(1.0);
         bordas; prevfloat.(bordas); nextfloat.(bordas)]
    saida = zeros(Int,length(u))
    for m in marginais
        encode_column!(saida,u,m,quantile_grid(m))
        @assert saida==map(v -> Int(C.quantile(m,v)),u)
    end
    println(length(u)," probabilidades verificadas em cada uma das quatro famílias.")
end
verificar_quantis()

x = load_pnad()[1:325,PROJECTIONS[1]]
Random.seed!(7001)
reference = fit_mle(GaussianCopula,x;exact_marginal=false)
Random.seed!(7001)
m,raw,grid = fast_fit(x)
separate = subset_model(m,raw,1:3)
@assert reference.marginals==separate.marginals
@assert isapprox(reference.Σ.mat,separate.Σ.mat;rtol=0,atol=1e-12)
Random.seed!(7002)
draw = rand(reference,20000)
Random.seed!(7002)
@assert draw==sample_model(separate,20000,grid)
println("Ajuste e 20.000 linhas do trio conferem com fit_mle e rand oficiais.")
