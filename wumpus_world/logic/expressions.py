from __future__ import annotations

from dataclasses import dataclass
from functools import reduce
from typing import Iterable

from nltk.sem import Assignment, Model, Valuation
from nltk.sem.logic import Expression


class Expr:
    def symbols(self) -> set[str]:
        raise NotImplementedError

    def evaluate(self, model: dict[str, bool]) -> bool:
        valuation = Valuation(list(model.items()))
        nltk_model = Model(valuation.domain, valuation)
        assignment = Assignment(valuation.domain)
        return nltk_model.evaluate(self.to_nltk_string(), assignment) is True

    def to_nltk(self) -> Expression:
        return Expression.fromstring(self.to_nltk_string())

    def to_nltk_string(self) -> str:
        raise NotImplementedError

    def __invert__(self) -> "Expr":
        return Not(self)

    def __and__(self, other: "Expr") -> "Expr":
        return And(self, other)

    def __or__(self, other: "Expr") -> "Expr":
        return Or(self, other)

    def __rshift__(self, other: "Expr") -> "Expr":
        return Implies(self, other)


@dataclass(frozen=True)
class Symbol(Expr):
    name: str

    def symbols(self) -> set[str]:
        return {self.name}

    def evaluate(self, model: dict[str, bool]) -> bool:
        return super().evaluate(model)

    def to_nltk_string(self) -> str:
        return self.name

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Not(Expr):
    operand: Expr

    def symbols(self) -> set[str]:
        return self.operand.symbols()

    def evaluate(self, model: dict[str, bool]) -> bool:
        return super().evaluate(model)

    def to_nltk_string(self) -> str:
        return f"-{self.operand.to_nltk_string()}"

    def __str__(self) -> str:
        return f"¬{self.operand}"


@dataclass(frozen=True)
class And(Expr):
    operands: tuple[Expr, ...]

    def __init__(self, *operands: Expr):
        object.__setattr__(self, "operands", tuple(operands))

    def symbols(self) -> set[str]:
        return set().union(*(operand.symbols() for operand in self.operands)) if self.operands else set()

    def evaluate(self, model: dict[str, bool]) -> bool:
        return super().evaluate(model)

    def to_nltk_string(self) -> str:
        if not self.operands:
            return "TRUE"
        return "(" + " & ".join(operand.to_nltk_string() for operand in self.operands) + ")"

    def __str__(self) -> str:
        if not self.operands:
            return "TRUE"
        return "(" + " ∧ ".join(str(operand) for operand in self.operands) + ")"


@dataclass(frozen=True)
class Or(Expr):
    operands: tuple[Expr, ...]

    def __init__(self, *operands: Expr):
        object.__setattr__(self, "operands", tuple(operands))

    def symbols(self) -> set[str]:
        return set().union(*(operand.symbols() for operand in self.operands)) if self.operands else set()

    def evaluate(self, model: dict[str, bool]) -> bool:
        return super().evaluate(model)

    def to_nltk_string(self) -> str:
        if not self.operands:
            return "FALSE"
        return "(" + " | ".join(operand.to_nltk_string() for operand in self.operands) + ")"

    def __str__(self) -> str:
        if not self.operands:
            return "FALSE"
        return "(" + " ∨ ".join(str(operand) for operand in self.operands) + ")"


@dataclass(frozen=True)
class Implies(Expr):
    antecedent: Expr
    consequent: Expr

    def symbols(self) -> set[str]:
        return self.antecedent.symbols() | self.consequent.symbols()

    def evaluate(self, model: dict[str, bool]) -> bool:
        return super().evaluate(model)

    def to_nltk_string(self) -> str:
        return f"({self.antecedent.to_nltk_string()} -> {self.consequent.to_nltk_string()})"

    def __str__(self) -> str:
        return f"({self.antecedent} => {self.consequent})"


@dataclass(frozen=True)
class Biconditional(Expr):
    left: Expr
    right: Expr

    def symbols(self) -> set[str]:
        return self.left.symbols() | self.right.symbols()

    def evaluate(self, model: dict[str, bool]) -> bool:
        return super().evaluate(model)

    def to_nltk_string(self) -> str:
        return f"({self.left.to_nltk_string()} <-> {self.right.to_nltk_string()})"

    def __str__(self) -> str:
        return f"({self.left} <=> {self.right})"


def conjoin(expressions: Iterable[Expr]) -> Expr:
    items = tuple(expressions)
    return And(*items)


def disjoin(expressions: Iterable[Expr]) -> Expr:
    items = tuple(expressions)
    return Or(*items)


def to_nltk_expression(expression: Expr | Expression | str) -> Expression:
    if isinstance(expression, Expr):
        return expression.to_nltk()
    if isinstance(expression, Expression):
        return expression
    return Expression.fromstring(expression)
