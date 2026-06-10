from wumpus_world.core.models import Position
from wumpus_world.logic.expressions import Biconditional, Or, Symbol
from wumpus_world.logic.kb import KnowledgeBase
from wumpus_world.logic.symbols import breeze_symbol, pit_symbol
from wumpus_world.logic.tt_entails import tt_entails


def test_basic_entailment_examples():
    a = Symbol("A")
    b = Symbol("B")
    assert tt_entails(a, a)
    assert tt_entails(a & (a >> b), b)
    assert not tt_entails(a | b, a)


def test_nltk_style_string_entailment_examples():
    kb = KnowledgeBase()
    kb.tell("A")
    kb.tell("A -> B")
    assert kb.ask("B")
    assert not kb.ask("C")


def test_wumpus_style_breeze_entailment():
    start = Position(1, 1)
    p12 = Position(1, 2)
    p21 = Position(2, 1)
    kb = KnowledgeBase()
    kb.tell(~breeze_symbol(start))
    kb.tell(Biconditional(breeze_symbol(start), Or(pit_symbol(p12), pit_symbol(p21))))
    assert kb.ask(~pit_symbol(p12))
    assert kb.ask(~pit_symbol(p21))
