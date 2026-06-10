from wumpus_world.logic.expressions import Biconditional, Symbol


def test_expression_evaluation_and_symbols():
    a = Symbol("A")
    b = Symbol("B")
    model = {"A": True, "B": False}
    assert a.evaluate(model)
    assert (~b).evaluate(model)
    assert (a & ~b).evaluate(model)
    assert (a | b).evaluate(model)
    assert (a >> b).evaluate(model) is False
    assert Biconditional(a, ~b).evaluate(model)
    assert (a & b).symbols() == {"A", "B"}

