module SharedProductOptimizer

using SymbolicRegression
using SymbolicRegression: Node, PopMember
using SymbolicRegression.ConstantOptimizationModule: optimize_constants
using SymbolicRegression.LossFunctionsModule: update_baseline_loss!

function specification(center)
    return TemplateStructure{(:identity,),(:p,)}(
        function ((; identity), (; p), (x,))
            v = identity(x)
            amplitude = 16.0 * tanh(p[1])
            frequency = center + 0.5 * tanh(p[2])
            return amplitude * v * v * sin(frequency * v)
        end;
        num_parameters=(p=2,),
    )
end

function refine(xs, ys, probes, amplitude, center)
    structure = specification(center)
    options = Options(
        expression_spec=TemplateExpressionSpec(; structure),
        binary_operators=[*], unary_operators=[sin], deterministic=true,
        optimizer_iterations=20, optimizer_nrestarts=0, autodiff_backend=nothing,
    )
    operators = options.operators
    identity = ComposableExpression(Node{Float64}(; feature=1); operators)
    start = atanh(clamp(amplitude / 16.0, -prevfloat(1.0), prevfloat(1.0)))
    tree = TemplateExpression(
        (; identity); structure, operators, parameters=(p=[start, 0.0],),
    )
    dataset = Dataset(reshape(Vector{Float64}(xs), 1, :), Vector{Float64}(ys))
    update_baseline_loss!(dataset, options)
    member = PopMember(dataset, tree, options; ref=1, deterministic=true)
    fitted, calls = optimize_constants(dataset, member, options)
    p = SymbolicRegression.get_metadata(fitted.tree).parameters.p
    values, valid = eval_tree_array(fitted.tree, reshape(Vector{Float64}(probes), 1, :), operators)
    valid || error("invalid native template prediction")
    return (16.0 * tanh(p[1]), center + 0.5 * tanh(p[2]), calls, values)
end

end
