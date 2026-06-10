from __future__ import annotations

from nltk.sem.logic import Expression, LogicParser

from wumpus_world.logic.expressions import And, Expr, to_nltk_expression
from wumpus_world.logic.tt_entails import tt_entails


class KnowledgeBase:
    def __init__(self):
        self.parser = LogicParser()
        self.sentences: list[Expr | Expression | str] = []
        self.kb: set[Expression] = set()

    def tell(self, sentence: Expr | Expression | str) -> None:
        self.sentences.append(sentence)
        if isinstance(sentence, str):
            self.kb.add(self.parser.parse(sentence))
        else:
            self.kb.add(to_nltk_expression(sentence))

    def ask(self, query: Expr | Expression | str) -> bool:
        return tt_entails(self, query)

    def as_expr(self) -> Expr:
        return And(*(sentence for sentence in self.sentences if isinstance(sentence, Expr)))

    def __str__(self) -> str:
        if not self.sentences:
            return "(empty KB)"
        return "\n".join(str(sentence) for sentence in self.kb)
