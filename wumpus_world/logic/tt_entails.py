from __future__ import annotations

import re
from typing import TYPE_CHECKING

from nltk.sem import Assignment, Model, Valuation
from nltk.sem.logic import Expression

from wumpus_world.logic.expressions import Expr, to_nltk_expression

if TYPE_CHECKING:
    from wumpus_world.logic.kb import KnowledgeBase


def symbols(sentences: list[Expression]) -> list[str]:
    found: set[str] = set()
    for sentence in sentences:
        found.update(re.findall(r"\b[A-Z][A-Za-z0-9_]*\b", str(sentence)))
    return sorted(symbol for symbol in found if symbol not in {"TRUE", "FALSE"})


def pl_true(sentence: "KnowledgeBase | Expr | Expression | str", model: dict[str, bool]) -> bool:
    if hasattr(sentence, "kb"):
        return all(pl_true(expr, model) for expr in sentence.kb)

    expression = to_nltk_expression(sentence)
    valuation = Valuation(list(model.items()))
    nltk_model = Model(valuation.domain, valuation)
    assignment = Assignment(valuation.domain)
    return nltk_model.evaluate(str(expression), assignment) is True


def tt_entails(kb: "KnowledgeBase | Expr | Expression | str", query: Expr | Expression | str) -> bool:
    kb_sentences = list(kb.kb) if hasattr(kb, "kb") else [to_nltk_expression(kb)]
    alpha = to_nltk_expression(query)
    return tt_check_all(kb_sentences, alpha, symbols(kb_sentences + [alpha]), {})


def tt_check_all(
    kb_sentences: list[Expression],
    query: Expression,
    symbols: list[str],
    model: dict[str, bool],
) -> bool:
    if not symbols:
        if all(pl_true(sentence, model) for sentence in kb_sentences):
            return pl_true(query, model)
        return True

    first, rest = symbols[0], symbols[1:]
    model_true = dict(model)
    model_true[first] = True
    model_false = dict(model)
    model_false[first] = False
    return tt_check_all(kb_sentences, query, rest, model_true) and tt_check_all(kb_sentences, query, rest, model_false)
