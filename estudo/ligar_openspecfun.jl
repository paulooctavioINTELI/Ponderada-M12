# Registrar a biblioteca na área gerada pelo instalador de SpecialFunctions 0.7.2.
using Pkg, UUIDs
provider = Base.require(Base.PkgId(UUID("b99e7846-7c00-51b0-8f62-c81ae34c0232"), "BinaryProvider"))
depsdir = only(ARGS)
prefix = provider.Prefix(joinpath(depsdir, "usr"))
product = provider.LibraryProduct(prefix, ["libopenspecfun"], :openspecfun)
@assert provider.satisfied(product)
provider.write_deps_file(joinpath(depsdir,"deps.jl"),[product])
