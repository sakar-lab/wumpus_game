from wumpus_world.agents.logic_agent import LogicAgent, RiskyLogicAgent
from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Percept, Position


def test_glitter_grabs_and_gold_at_start_climbs():
    agent = LogicAgent()
    agent.reset(4)
    decision = agent.decide(Percept(False, False, True, False, False))
    assert decision.action == Action.GRAB
    agent.observe_result(Action.GRAB, Percept(False, False, False, False, False), -1, False, {"grabbed_gold": True})
    decision = agent.decide(Percept(False, False, False, False, False))
    assert decision.action == Action.CLIMB


def test_no_breeze_no_stench_infers_adjacent_safe_and_traces_queries():
    agent = LogicAgent()
    agent.reset(4)
    decision = agent.decide(Percept(False, False, False, False, False))
    trace = decision.trace
    assert Position(1, 2) in trace.known_safe_squares
    assert Position(2, 1) in trace.known_safe_squares
    assert trace.kb_sentences_added
    assert trace.entailment_queries
    assert trace.selected_reason


def test_agent_does_not_intentionally_move_into_known_unsafe_square():
    agent = LogicAgent()
    agent.reset(4)
    agent.known_unsafe.add(Position(2, 1))
    agent.known_safe = {Position(1, 1)}
    decision = agent.decide(Percept(True, True, False, False, False))
    assert not (decision.action == Action.FORWARD and agent.position.moved(agent.direction) in agent.known_unsafe)


def test_cautious_agent_retreats_empty_handed_when_no_safe_frontier_is_known():
    agent = LogicAgent()
    agent.reset(4)
    decision = agent.decide(Percept(True, True, False, False, False))
    assert decision.action == Action.CLIMB
    assert "retreats empty handed" in decision.trace.selected_reason


def test_risky_agent_tries_uncertain_frontier_when_no_safe_route_is_known():
    agent = RiskyLogicAgent()
    agent.reset(4)
    agent.direction = Direction.NORTH
    decision = agent.decide(Percept(True, True, False, False, False))
    assert decision.action == Action.FORWARD
    assert decision.trace.planned_route[-1] not in decision.trace.known_safe_squares
    assert "risky agent" in decision.trace.selected_reason


def test_risky_agent_prefers_frontier_with_less_breeze_evidence():
    agent = RiskyLogicAgent()
    agent.reset(4)
    agent.position = Position(2, 2)
    agent.direction = Direction.NORTH
    agent.visited = {Position(2, 2)}
    agent.known_safe = {Position(2, 2)}
    agent.known_unsafe = {Position(1, 2), Position(2, 1)}
    agent.percepts_by_position = {
        Position(2, 2): Percept(False, False, False, False, False),
        Position(3, 1): Percept(False, True, False, False, False),
        Position(4, 2): Percept(False, True, False, False, False),
    }
    route, risk_score, reason = agent._least_risky_frontier_route()
    assert route[-1] == Position(2, 3)
    assert risk_score == 0
    assert "adjacent breezes=0" in reason


def test_logic_agent_records_derived_safety_facts_in_kb():
    agent = LogicAgent()
    agent.reset(4)
    decision = agent.decide(Percept(False, False, False, False, False))
    kb_text = str(agent.kb)
    assert "-P_1_2" in kb_text
    assert "-W_2_1" in kb_text
    assert any("OK_1_2" in sentence for sentence in decision.trace.kb_sentences_added)


def test_deadly_forward_result_is_not_marked_safe():
    agent = RiskyLogicAgent()
    agent.reset(4)
    agent.observe_result(Action.FORWARD, Percept(False, False, False, False, False), -1001, True, {"death": "pit"})
    assert agent.position in agent.known_unsafe
    assert agent.position not in agent.known_safe
