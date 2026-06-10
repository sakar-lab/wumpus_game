from __future__ import annotations

from wumpus_world.agents.base_agent import (
    Agent,
    AgentDecision,
    CandidateActionTrace,
    DecisionTrace,
    EntailmentQueryTrace,
)
from wumpus_world.agents.planning import actions_for_route, find_route
from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Percept, Position
from wumpus_world.logic.expressions import Biconditional, Not, Or
from wumpus_world.logic.kb import KnowledgeBase
from wumpus_world.logic.symbols import breeze_symbol, pit_symbol, safe_symbol, stench_symbol, visited_symbol, wumpus_symbol
from wumpus_world.logic.tt_entails import tt_entails
from wumpus_world.logic.wumpus_axioms import background_axioms


class LogicAgent(Agent):
    def __init__(self, risk_tolerant: bool = False):
        self.risk_tolerant = risk_tolerant

    def reset(self, grid_size: int) -> None:
        self.grid_size = grid_size
        self.time = 0
        self.position = Position(1, 1)
        self.direction = Direction.EAST
        self.visited: set[Position] = {self.position}
        self.percepts_by_position: dict[Position, Percept] = {}
        self.known_safe: set[Position] = {self.position}
        self.known_unsafe: set[Position] = set()
        self.has_arrow = True
        self.has_gold = False
        self.wumpus_alive = True
        self.planned_actions: list[Action] = []
        self.planned_route: list[Position] = []
        self.plan_reason = ""
        self.kb = KnowledgeBase()
        self.told_sentences: set[str] = set()
        self.background_sentences = list(background_axioms(grid_size, include_wumpus_uniqueness=False))
        for sentence in self.background_sentences:
            self.kb.tell(sentence)
            self.told_sentences.add(str(sentence))
        self._remember_square_safe(self.position, [])

    def decide(self, percept: Percept) -> AgentDecision:
        kb_added = self._tell_percept(percept)
        queries: list[EntailmentQueryTrace] = []
        self._infer_known_squares(percept, queries, kb_added)

        candidates: list[CandidateActionTrace] = []
        route: list[Position] = []
        plan: list[Action] = []

        if percept.glitter:
            action = Action.GRAB
            reason = "Glitter is perceived in the current square, so grabbing is immediately useful."
            candidates.append(CandidateActionTrace(Action.GRAB, reason, score=100, accepted=True))
            return self._decision(percept, kb_added, queries, candidates, action, reason, route, plan)

        if self.has_gold and self.position == Position(1, 1):
            action = Action.CLIMB
            reason = "The agent has gold and is back at [1,1], so climbing ends with the success reward."
            candidates.append(CandidateActionTrace(Action.CLIMB, reason, score=100, accepted=True))
            return self._decision(percept, kb_added, queries, candidates, action, reason, route, plan)

        if self.planned_actions:
            action = self.planned_actions.pop(0)
            reason = self.plan_reason or "Continuing the current route."
            candidates.append(CandidateActionTrace(action, reason, score=50, accepted=True))
            return self._decision(percept, kb_added, queries, candidates, action, reason, self.planned_route, [action])

        if self.has_gold:
            route = find_route(self.position, Position(1, 1), self.known_safe, self.grid_size) or []
            if route:
                plan = actions_for_route(self.position, self.direction, route)
                if plan:
                    self.planned_actions = plan[1:]
                    self.planned_route = route
                    self.plan_reason = "Returning to [1,1] through known safe squares with the gold."
                    action = plan[0]
                    reason = "The agent has gold and found a safe route back to [1,1]."
                    candidates.append(CandidateActionTrace(action, reason, score=90, accepted=True))
                    return self._decision(percept, kb_added, queries, candidates, action, reason, route, plan)

        target_route = self._nearest_safe_unvisited_route()
        if target_route:
            route = target_route
            plan = actions_for_route(self.position, self.direction, route)
            if plan:
                self.planned_actions = plan[1:]
                self.planned_route = route
                target = route[-1]
                self.plan_reason = f"Moving toward proven-safe unvisited square {target}."
                action = plan[0]
                reason = f"The KB entails that {target} is safe and it has not been visited."
                candidates.append(CandidateActionTrace(Action.FORWARD, f"accepted if route movement reaches {target}", score=80, accepted=action == Action.FORWARD))
                candidates.append(CandidateActionTrace(Action.TURN_LEFT, "accepted only if needed to face the selected route.", score=60, accepted=action == Action.TURN_LEFT))
                candidates.append(CandidateActionTrace(Action.TURN_RIGHT, "accepted only if needed to face the selected route.", score=60, accepted=action == Action.TURN_RIGHT))
                return self._decision(percept, kb_added, queries, candidates, action, reason, route, plan)

        if self.risk_tolerant:
            risky_choice = self._least_risky_frontier_route()
            if risky_choice:
                risky_route, risk_score, risk_reason = risky_choice
                route = risky_route
                plan = actions_for_route(self.position, self.direction, route)
                if plan:
                    self.planned_actions = plan[1:]
                    self.planned_route = route
                    self.plan_reason = f"Taking the least risky unknown frontier: {risk_reason}."
                    action = plan[0]
                    target = route[-1]
                    reason = f"No safe frontier is known, so the risky agent tries {target}: {risk_reason}."
                    candidates.append(CandidateActionTrace(action, reason, score=25 - risk_score, accepted=True))
                    return self._decision(percept, kb_added, queries, candidates, action, reason, route, plan)
            candidates.append(CandidateActionTrace(Action.FORWARD, "rejected: every frontier square is proven unsafe or unreachable.", score=-100, accepted=False))
        else:
            retreat_route = find_route(self.position, Position(1, 1), self.known_safe, self.grid_size) or []
            if self.position == Position(1, 1):
                action = Action.CLIMB
                reason = "No proven-safe unvisited square remains, so the cautious agent retreats empty handed from [1,1]."
                candidates.append(CandidateActionTrace(action, reason, score=40, accepted=True))
                return self._decision(percept, kb_added, queries, candidates, action, reason, route, plan)
            if retreat_route:
                route = retreat_route
                plan = actions_for_route(self.position, self.direction, route)
                if plan:
                    self.planned_actions = plan[1:]
                    self.planned_route = route
                    self.plan_reason = "Retreating to [1,1] through known safe squares because all frontiers are risky."
                    action = plan[0]
                    reason = "No proven-safe unvisited square remains, so the cautious agent heads back empty handed."
                    candidates.append(CandidateActionTrace(action, reason, score=35, accepted=True))
                    return self._decision(percept, kb_added, queries, candidates, action, reason, route, plan)

        forward_target = self.position.moved(self.direction)
        if forward_target in self.known_unsafe:
            candidates.append(CandidateActionTrace(Action.FORWARD, f"rejected: target {forward_target} is known unsafe.", score=-100, accepted=False))
        else:
            candidates.append(CandidateActionTrace(Action.FORWARD, f"rejected: target {forward_target} is not proven safe.", score=-10, accepted=False))
        action = Action.TURN_RIGHT
        reason = "No safe unvisited route is known, so the conservative fallback is to rotate instead of walking into uncertainty."
        candidates.append(CandidateActionTrace(action, reason, score=1, accepted=True))
        return self._decision(percept, kb_added, queries, candidates, action, reason, route, plan)

    def observe_result(self, action, percept_after, reward_delta, done, info) -> None:
        self.time += 1
        if action == Action.TURN_LEFT:
            self.direction = self.direction.turn_left()
        elif action == Action.TURN_RIGHT:
            self.direction = self.direction.turn_right()
        elif action == Action.FORWARD and not info.get("bump"):
            self.position = self.position.moved(self.direction)
            self.visited.add(self.position)
            if done and reward_delta <= -1000:
                self.known_unsafe.add(self.position)
            else:
                self._remember_square_safe(self.position, [])
        elif action == Action.GRAB and info.get("grabbed_gold"):
            self.has_gold = True
        elif action == Action.SHOOT:
            self.has_arrow = False
            if info.get("killed_wumpus"):
                self.wumpus_alive = False

    def debug_state(self) -> dict:
        return {
            "position": self.position,
            "direction": self.direction,
            "visited": sorted(self.visited),
            "known_safe": sorted(self.known_safe),
            "known_unsafe": sorted(self.known_unsafe),
            "has_gold": self.has_gold,
            "has_arrow": self.has_arrow,
            "kb": str(self.kb),
        }

    def _tell_percept(self, percept: Percept) -> list[str]:
        self.percepts_by_position[self.position] = percept
        facts = [
            stench_symbol(self.position) if percept.stench else Not(stench_symbol(self.position)),
            breeze_symbol(self.position) if percept.breeze else Not(breeze_symbol(self.position)),
            visited_symbol(self.position),
            safe_symbol(self.position),
            Not(pit_symbol(self.position)),
            Not(wumpus_symbol(self.position)),
        ]
        if not percept.breeze:
            facts.extend(Not(pit_symbol(neighbor)) for neighbor in sorted(self.position.neighbors(self.grid_size)))
        if not percept.stench:
            wumpus_free = {self.position} | self.position.neighbors(self.grid_size)
            facts.extend(Not(wumpus_symbol(pos)) for pos in sorted(wumpus_free))

        added: list[str] = []
        for fact in facts:
            self._tell_once(fact, added)
        return added

    def _infer_known_squares(self, percept: Percept, queries: list[EntailmentQueryTrace], kb_added: list[str]) -> None:
        for neighbor in sorted(self.position.neighbors(self.grid_size)):
            pit_free = self._ask_local_no_pit(self.position, neighbor, percept.breeze, queries)
            wumpus_free = self._ask_local_no_wumpus(self.position, neighbor, percept.stench, queries)
            if pit_free and wumpus_free:
                self.known_safe.add(neighbor)
                self._remember_square_safe(neighbor, kb_added)
                ok_result = self._ask_local_safe(neighbor, queries)
                if ok_result:
                    self.known_safe.add(neighbor)
                    self._remember_square_safe(neighbor, kb_added)
            pit_proven = self._ask_local_pit(self.position, neighbor, percept.breeze, queries)
            wumpus_proven = self._ask_local_wumpus(self.position, neighbor, percept.stench, queries)
            if pit_proven:
                self.known_unsafe.add(neighbor)
                self._tell_once(pit_symbol(neighbor), kb_added)
            if wumpus_proven:
                self.known_unsafe.add(neighbor)
                self._tell_once(wumpus_symbol(neighbor), kb_added)

    def _tell_once(self, sentence, added: list[str]) -> None:
        key = str(sentence)
        if key in self.told_sentences:
            return
        self.kb.tell(sentence)
        self.told_sentences.add(key)
        added.append(f"TELL KB: {sentence}")

    def _remember_square_safe(self, square: Position, added: list[str]) -> None:
        self.known_safe.add(square)
        self._tell_once(Not(pit_symbol(square)), added)
        self._tell_once(Not(wumpus_symbol(square)), added)
        self._tell_once(safe_symbol(square), added)

    def _ask_local_no_pit(self, sensed_at: Position, target: Position, breeze: bool, queries: list[EntailmentQueryTrace]) -> bool:
        kb = KnowledgeBase()
        kb.tell(breeze_symbol(sensed_at) if breeze else Not(breeze_symbol(sensed_at)))
        kb.tell(Biconditional(breeze_symbol(sensed_at), Or(*(pit_symbol(n) for n in sorted(sensed_at.neighbors(self.grid_size))))))
        query = Not(pit_symbol(target))
        result = tt_entails(kb, query)
        queries.append(EntailmentQueryTrace(str(query), result, f"Local breeze axiom at {sensed_at}."))
        return result

    def _ask_local_no_wumpus(self, sensed_at: Position, target: Position, stench: bool, queries: list[EntailmentQueryTrace]) -> bool:
        kb = KnowledgeBase()
        kb.tell(stench_symbol(sensed_at) if stench else Not(stench_symbol(sensed_at)))
        cells = {sensed_at} | sensed_at.neighbors(self.grid_size)
        kb.tell(Biconditional(stench_symbol(sensed_at), Or(*(wumpus_symbol(n) for n in sorted(cells)))))
        query = Not(wumpus_symbol(target))
        result = tt_entails(kb, query)
        queries.append(EntailmentQueryTrace(str(query), result, f"Local stench axiom at {sensed_at}."))
        return result

    def _ask_local_safe(self, target: Position, queries: list[EntailmentQueryTrace]) -> bool:
        kb = KnowledgeBase()
        kb.tell(Not(pit_symbol(target)))
        kb.tell(Not(wumpus_symbol(target)))
        kb.tell(Biconditional(safe_symbol(target), Not(Or(pit_symbol(target), wumpus_symbol(target)))))
        query = safe_symbol(target)
        result = tt_entails(kb, query)
        queries.append(EntailmentQueryTrace(str(query), result, f"Safety axiom for {target}."))
        return result

    def _ask_local_pit(self, sensed_at: Position, target: Position, breeze: bool, queries: list[EntailmentQueryTrace]) -> bool:
        kb = KnowledgeBase()
        kb.tell(breeze_symbol(sensed_at) if breeze else Not(breeze_symbol(sensed_at)))
        kb.tell(Biconditional(breeze_symbol(sensed_at), Or(*(pit_symbol(n) for n in sorted(sensed_at.neighbors(self.grid_size))))))
        query = pit_symbol(target)
        result = tt_entails(kb, query)
        queries.append(EntailmentQueryTrace(str(query), result, f"Checks whether local breeze proves a pit at {target}."))
        return result

    def _ask_local_wumpus(self, sensed_at: Position, target: Position, stench: bool, queries: list[EntailmentQueryTrace]) -> bool:
        kb = KnowledgeBase()
        kb.tell(stench_symbol(sensed_at) if stench else Not(stench_symbol(sensed_at)))
        cells = {sensed_at} | sensed_at.neighbors(self.grid_size)
        kb.tell(Biconditional(stench_symbol(sensed_at), Or(*(wumpus_symbol(n) for n in sorted(cells)))))
        query = wumpus_symbol(target)
        result = tt_entails(kb, query)
        queries.append(EntailmentQueryTrace(str(query), result, f"Checks whether local stench proves a Wumpus at {target}."))
        return result

    def _nearest_safe_unvisited_route(self) -> list[Position] | None:
        targets = sorted(self.known_safe - self.visited)
        best: list[Position] | None = None
        for target in targets:
            route = find_route(self.position, target, self.known_safe, self.grid_size)
            if route and (best is None or len(route) < len(best)):
                best = route
        return best

    def _least_risky_frontier_route(self) -> tuple[list[Position], int, str] | None:
        best: tuple[int, int, Position, list[Position], str] | None = None
        for safe_square in sorted(self.known_safe):
            route_to_safe = find_route(self.position, safe_square, self.known_safe, self.grid_size)
            if not route_to_safe:
                continue
            for target in sorted(safe_square.neighbors(self.grid_size)):
                if target in self.known_safe or target in self.known_unsafe or target in self.visited:
                    continue
                route = route_to_safe + [target]
                risk_score, reason = self._risk_score(target)
                choice = (risk_score, len(route), target, route, reason)
                if best is None or choice[:3] < best[:3]:
                    best = choice
        if best is None:
            return None
        risk_score, _route_length, _target, route, reason = best
        return route, risk_score, reason

    def _risk_score(self, target: Position) -> tuple[int, str]:
        breeze_count = 0
        stench_count = 0
        reassuring_count = 0
        for neighbor in sorted(target.neighbors(self.grid_size)):
            percept = self.percepts_by_position.get(neighbor)
            if percept is None:
                continue
            if percept.breeze:
                breeze_count += 1
            else:
                reassuring_count += 1
            if self.wumpus_alive and percept.stench:
                stench_count += 1
            elif self.wumpus_alive:
                reassuring_count += 1
        risk_score = breeze_count * 3 + stench_count * 3 - reassuring_count
        risk_score = max(0, risk_score)
        return (
            risk_score,
            f"risk={risk_score}, adjacent breezes={breeze_count}, adjacent stenches={stench_count}, reassuring clear percepts={reassuring_count}",
        )

    def _decision(
        self,
        percept: Percept,
        kb_added: list[str],
        queries: list[EntailmentQueryTrace],
        candidates: list[CandidateActionTrace],
        action: Action,
        reason: str,
        route: list[Position],
        plan: list[Action],
    ) -> AgentDecision:
        all_squares = {Position(x, y) for x in range(1, self.grid_size + 1) for y in range(1, self.grid_size + 1)}
        trace = DecisionTrace(
            step_index=self.time + 1,
            time=self.time,
            percept=percept,
            estimated_position=self.position,
            estimated_direction=self.direction,
            kb_sentences_added=kb_added,
            entailment_queries=queries,
            known_safe_squares=set(self.known_safe),
            known_unsafe_squares=set(self.known_unsafe),
            unknown_squares=all_squares - self.known_safe - self.known_unsafe,
            visited_squares=set(self.visited),
            candidate_actions=candidates,
            selected_action=action,
            selected_reason=reason,
            planned_route=list(route),
            planned_actions=list(plan),
        )
        return AgentDecision(action, trace)


class RiskyLogicAgent(LogicAgent):
    def __init__(self):
        super().__init__(risk_tolerant=True)
