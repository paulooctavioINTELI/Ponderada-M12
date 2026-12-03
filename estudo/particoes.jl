include("blocos.jl")

function export_splits()
    mkpath(STUDY)
    individual = map(1:50) do pop
        perm = randperm(Xoshiro(6100000+pop), N)
        train, test = perm[1:325], perm[326:1325]
        @assert isempty(intersect(train,test)) && length(unique([train;test]))==1325
        (pop, join(COLS[pop],"|"), join(train,"|"), join(test,"|"))
    end
    csvfile(joinpath("academico","particoes_individuais.csv"),
            ["populacao","colunas","indices_treino","indices_teste"],individual)
    blocks = [(f,k) for f in eachindex(TRAIN_SIZES) for k in 1:100]
    hashes = map(blocks) do (f,k)
        n=TRAIN_SIZES[f]
        seed = 201900000+1000*f+k
        idx, digest = block_sample(n,seed)
        @assert length(unique(idx))==n && all(i -> 1<=i<=N, idx)
        (n,k,digest)
    end
    csvfile(joinpath("academico","hashes_amostras.csv"),["n_treino","ensaio","sha256_linhas"],hashes)
end
export_splits()
