#!/bin/sh
# Preparação isolada do contraste histórico no macOS com suporte a x86_64.
set -eu
cd "$(dirname "$0")/.."
base="$PWD/.runtime"
project="$base/CorrectMatch-2019"
commit=50b731272a44f2aba876d1145bdcf6e7cc73eed0
julia="$base/julia-1.5.4/bin/julia"
export JULIA_DEPOT_PATH="$base/depot2019"
mkdir -p "$base" "$project"

fetch_verified() {
    url="$1"
    dest="$2"
    digest="$3"
    if [ ! -f "$dest" ]; then
        curl --fail --location --silent --show-error "$url" --output "$dest.part"
        printf '%s  %s\n' "$digest" "$dest.part" | shasum -a 256 -c -
        mv "$dest.part" "$dest"
    fi
    printf '%s  %s\n' "$digest" "$dest" | shasum -a 256 -c -
}

if [ ! -f "$project/Manifest.toml" ]; then
    if [ ! -d "$base/historico-git/.git" ]; then
        git clone https://github.com/imperial-aisp/CorrectMatch.jl "$base/historico-git"
    fi
    git -C "$base/historico-git" archive "$commit" -o "$base/historico.tar"
    tar -xf "$base/historico.tar" -C "$project"
fi
printf '%s  %s\n' 11f037766f11e15b6002c23840caf9a8eb5c425dd86326f50760a70df6481a90 "$project/Manifest.toml" | shasum -a 256 -c -
fetch_verified 'https://julialang-s3.julialang.org/bin/mac/x64/1.5/julia-1.5.4-mac64.tar.gz' "$base/julia-1.5.4.tar.gz" b44571621b6318edad15c94497e6d934d23249ec075b81befa9c7d28482cf107
if [ ! -x "$julia" ]; then tar -xzf "$base/julia-1.5.4.tar.gz" -C "$base"; fi
"$julia" --startup-file=no --project="$project" -e 'using Pkg; Pkg.instantiate()'

special="$JULIA_DEPOT_PATH/packages/SpecialFunctions/fvheQ/deps"
fetch_verified 'https://github.com/JuliaBinaryWrappers/OpenSpecFun_jll.jl/releases/download/OpenSpecFun-v0.5.3%2B2/OpenSpecFun.v0.5.3.x86_64-apple-darwin14-libgfortran5.tar.gz' "$base/openspecfun-0.5.3.tar.gz" 3ce91ef1c169fbc3eff30b3f7c410c0a384067942c16cc97cd86d649029551ba
mkdir -p "$special/usr"
tar -xzf "$base/openspecfun-0.5.3.tar.gz" -C "$special/usr"
"$julia" --startup-file=no --project="$project" estudo/ligar_openspecfun.jl "$special"
"$julia" --startup-file=no --project="$project" estudo/versoes.jl historico
