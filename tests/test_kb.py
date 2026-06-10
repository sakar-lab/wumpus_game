from wumpus_world.logic.expressions import Symbol
from wumpus_world.logic.kb import KnowledgeBase


def test_kb_tell_ask_conjunction_and_string():
    kb = KnowledgeBase()
    a = Symbol("A")
    b = Symbol("B")
    kb.tell(a)
    kb.tell(a >> b)
    assert len(kb.sentences) == 2
    assert kb.ask(b)
    assert kb.as_expr().evaluate({"A": True, "B": True})
    assert "A" in str(kb)

