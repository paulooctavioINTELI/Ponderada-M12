include("../estudo/blocos.jl")

const PN = 202311
const SIZES = [PN, PN÷10, PN÷20, PN÷100, PN÷200, 325]
const MASKS = [7; shuffle(Xoshiro(202304), filter(m -> m != 7 && count_ones(m) >= 2, 1:511))[1:49]]
const PROJECTIONS = [findall(j -> !iszero(mask & (1 << (j-1))), 1:9) for mask in MASKS]
const PDIR = joinpath(RESULTS, "pnad")
function load_pnad()
    file = joinpath(ROOT, ".runtime", "pnad", "analitica.csv")
    @assert bytes2hex(open(sha256, file)) == "3c533c2184c9dd81876acb2ae811f2200c91e1aabd26c2d744ea3a17e6ebda4a"
    data, header = readdlm(file, ',', Int; header=true, dims=(PN+1,10))
    @assert size(data) == (PN,10)
    data
end
# Codificação injetiva dos valores observados, inclusive o código -1.
function profile_keys(data, cols)
    keys = zeros(Int, size(data,1))
    ceiling = 0
    for j in cols
        column = view(data,:,j)
        lo,hi = extrema(column)
        radix = hi-lo+1
        ceiling = Base.checked_add(Base.checked_mul(ceiling,radix),radix-1)
        @. keys = keys*radix + (column-lo)
    end
    keys
end
