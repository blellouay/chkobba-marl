
import pytest

from dataclasses import replace

from game.card import Card, Suit, Rank
from game.action import Action
from game.rules import Rules
from game.game_engine import GameEngine

from agents.observation import Observation
from agents.random_agent import RandomAgent

from agents.heuristic_agent import (
    HeuristicAgent,
    HeuristicWeights
)

from evaluation.simulator import Simulator
from evaluation.compare_agents import compare_agents


@pytest.fixture
def agent():

    return HeuristicAgent(
        agent_id=0,
        seed=42
    )


@pytest.fixture
def observation():

    engine = GameEngine(seed=42)

    engine.start_match()

    return Observation.from_engine(engine)


def test_initialization(agent):

    assert agent.agent_id == 0

    assert agent.team_id == 0

    assert agent.name == "HeuristicAgent"


def test_normal_card_score(agent):

    card = Card(
        Suit.CLUBS,
        Rank.THREE
    )

    assert agent._card_score(card) == 1


def test_diamond_score(agent):

    card = Card(
        Suit.DIAMONDS,
        Rank.THREE
    )

    assert agent._card_score(card) == 3


def test_seven_score(agent):

    card = Card(
        Suit.CLUBS,
        Rank.SEVEN
    )

    assert agent._card_score(card) == 4


def test_six_score(agent):

    card = Card(
        Suit.HEARTS,
        Rank.SIX
    )

    assert agent._card_score(card) == 2.5


def test_haya_score(agent):

    card = Card(
        Suit.DIAMONDS,
        Rank.SEVEN
    )

    assert agent._card_score(card) == 14


def test_custom_weights():

    agent = HeuristicAgent(
        agent_id=0,
        weights=HeuristicWeights(
            haya=20
        )
    )

    card = Card(
        Suit.DIAMONDS,
        Rank.SEVEN
    )

    assert agent._card_score(card) == 26


def test_probability(agent):

    probability = (
        agent._probability_at_least_one(
            population=20,
            successes=3,
            draws=3
        )
    )

    assert probability == pytest.approx(
        0.40350877
    )


def test_zero_dangerous_cards(agent):

    probability = (
        agent._probability_at_least_one(
            population=20,
            successes=0,
            draws=3
        )
    )

    assert probability == 0


def test_certain_probability(agent):

    probability = (
        agent._probability_at_least_one(
            population=4,
            successes=3,
            draws=2
        )
    )

    assert probability == 1


def test_invalid_probability(agent):

    with pytest.raises(ValueError):

        agent._probability_at_least_one(
            population=10,
            successes=12,
            draws=3
        )


def test_unknown_cards(agent, observation):

    unknown = agent._get_unknown_cards(
        observation
    )

    assert len(unknown) == 33

    assert not unknown.intersection(
        observation.hand
    )

    assert not unknown.intersection(
        observation.table
    )


def test_table_after_capture(agent, observation):

    played = Card(
        Suit.DIAMONDS,
        Rank.SEVEN
    )

    target = Card(
        Suit.HEARTS,
        Rank.SEVEN
    )

    remaining = Card(
        Suit.CLUBS,
        Rank.THREE
    )

    obs = replace(
        observation,
        hand=(played,),
        table=(target, remaining)
    )

    action = Action(
        played,
        (target,)
    )

    table = agent._table_after_action(
        obs,
        action
    )

    assert table == [remaining]

    assert obs.table == (
        target, remaining
    )


def test_selects_legal_action(agent, observation):

    action = agent.select_action(
        observation
    )

    assert action in observation.legal_actions


def test_selects_highest_score(agent, observation):

    action = agent.select_action(
        observation
    )

    selected_score = agent.evaluate_action(
        observation,
        action
    )

    best_score = max(
        agent.evaluate_action(
            observation,
            candidate
        )
        for candidate in observation.legal_actions
    )

    assert selected_score == best_score


def test_wrong_observation(agent, observation):

    obs = replace(
        observation,
        player_id=1
    )

    with pytest.raises(ValueError):

        agent.select_action(obs)


def test_no_legal_actions(agent, observation):

    obs = replace(
        observation,
        legal_actions=()
    )

    with pytest.raises(ValueError):

        agent.select_action(obs)


def test_prefers_haya(agent, observation):

    haya = Card(
        Suit.DIAMONDS,
        Rank.SEVEN
    )

    other_card = Card(
        Suit.CLUBS,
        Rank.THREE
    )

    table = (
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.HEARTS, Rank.THREE)
    )

    hand = (haya, other_card)

    obs = replace(
        observation,
        hand=hand,
        table=table,

        legal_actions=tuple(
            Rules.get_legal_actions(
                list(hand),
                list(table)
            )
        )
    )

    action = agent.select_action(obs)

    assert action.card == haya


def test_chkobba_bonus(observation):

    card = Card(
        Suit.CLUBS,
        Rank.SEVEN
    )

    table = (
        Card(Suit.HEARTS, Rank.THREE),
        Card(Suit.SPADES, Rank.FOUR)
    )

    action = Action(card, table)

    obs = replace(
        observation,
        hand=(card,),
        table=table,
        move_number=10
    )

    with_bonus = HeuristicAgent(
        0,
        weights=HeuristicWeights(chkobba=10)
    )

    without_bonus = HeuristicAgent(
        0,
        weights=HeuristicWeights(chkobba=0)
    )

    difference = (
        with_bonus.evaluate_action(obs, action)
        - without_bonus.evaluate_action(obs, action)
    )

    assert difference == pytest.approx(10)


def test_final_move_no_chkobba(agent, observation):

    card = Card(
        Suit.CLUBS,
        Rank.SEVEN
    )

    target = Card(
        Suit.HEARTS,
        Rank.SEVEN
    )

    obs = replace(
        observation,
        hand=(card,),
        table=(target,),
        move_number=35
    )

    action = Action(card, (target,))

    score = agent.evaluate_action(
        obs,
        action
    )

    assert score == 8


def test_mixed_agents_complete_match():

    agents = [
        HeuristicAgent(0, seed=100),
        RandomAgent(1, seed=101),
        HeuristicAgent(2, seed=102),
        RandomAgent(3, seed=103)
    ]

    simulator = Simulator()

    result = simulator.play_match(
        agents,
        seed=42
    )

    assert not result.truncated

    assert result.winner in [0, 1]

    assert result.total_moves == (
        result.rounds * 36
    )


def test_counterbalanced_comparison():

    results = compare_agents(
        num_matches=4,
        base_seed=42
    )

    assert len(results) == 4

    assert sum(
        r.heuristic_team == 0
        for r in results
    ) == 2

    assert sum(
        r.heuristic_team == 1
        for r in results
    ) == 2

    assert results[0].seed == results[1].seed

    assert results[2].seed == results[3].seed
