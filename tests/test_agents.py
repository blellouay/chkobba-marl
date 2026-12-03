
import pytest

from dataclasses import FrozenInstanceError

from game.game_engine import GameEngine

from agents.base_agent import BaseAgent
from agents.random_agent import RandomAgent
from agents.observation import Observation

from evaluation.simulator import Simulator


@pytest.fixture
def engine():

    game = GameEngine(seed=42)

    game.start_match()

    return game


def test_base_agent_is_abstract():

    with pytest.raises(TypeError):
        BaseAgent(agent_id=0)


def test_agent_initialization():

    agent = RandomAgent(agent_id=2)

    assert agent.agent_id == 2
    assert agent.team_id == 0
    assert agent.name == "RandomAgent"


def test_invalid_agent_id():

    with pytest.raises(ValueError):
        RandomAgent(agent_id=4)


def test_observation(engine):

    observation = Observation.from_engine(
        engine
    )

    assert observation.player_id == 0
    assert observation.team_id == 0

    assert len(observation.hand) == 3
    assert len(observation.table) == 4

    assert observation.remaining_deck == 24

    assert observation.hand_sizes == (
        3, 3, 3, 3
    )


def test_observation_hides_private_cards(engine):

    observation = Observation.from_engine(
        engine
    )

    assert not hasattr(
        observation, "opponent_hands"
    )

    assert not hasattr(
        observation, "deck"
    )

    assert not hasattr(
        observation, "players"
    )


def test_observation_immutable(engine):

    observation = Observation.from_engine(
        engine
    )

    with pytest.raises(FrozenInstanceError):

        observation.player_id = 2


def test_observation_snapshot(engine):

    observation = Observation.from_engine(
        engine
    )

    action = observation.legal_actions[0]

    engine.step(action)

    assert len(observation.hand) == 3
    assert observation.move_number == 0
    assert engine.move_number == 1


def test_random_action_is_legal(engine):

    agent = RandomAgent(
        agent_id=0,
        seed=42
    )

    observation = Observation.from_engine(
        engine
    )

    for _ in range(100):

        action = agent.select_action(
            observation
        )

        assert action in observation.legal_actions


def test_agent_wrong_observation(engine):

    agent = RandomAgent(agent_id=1)

    observation = Observation.from_engine(
        engine
    )

    with pytest.raises(ValueError):

        agent.select_action(observation)


def test_random_agent_reproducibility(engine):

    observation = Observation.from_engine(
        engine
    )

    agent1 = RandomAgent(0, seed=42)
    agent2 = RandomAgent(0, seed=42)

    actions1 = [
        agent1.select_action(observation)
        for _ in range(100)
    ]

    actions2 = [
        agent2.select_action(observation)
        for _ in range(100)
    ]

    assert actions1 == actions2


def test_simulator_complete_match():

    agents = [
        RandomAgent(i, seed=100 + i)
        for i in range(4)
    ]

    simulator = Simulator()

    result = simulator.play_match(
        agents,
        seed=42
    )

    assert result.winner in [0, 1]

    assert not result.truncated

    assert result.total_moves == (
        result.rounds * 36
    )

    assert max(
        result.team0_score,
        result.team1_score
    ) >= 21


def test_simulator_invalid_agents():

    agents = [
        RandomAgent(i)
        for i in range(3)
    ]

    simulator = Simulator()

    with pytest.raises(ValueError):

        simulator.play_match(agents)


def test_simulator_duplicate_agents():

    agents = [
        RandomAgent(0)
        for _ in range(4)
    ]

    simulator = Simulator()

    with pytest.raises(ValueError):

        simulator.play_match(agents)


def test_simulator_truncation():

    agents = [
        RandomAgent(i, seed=100 + i)
        for i in range(4)
    ]

    simulator = Simulator(
        target_score=1000,
        max_rounds=1
    )

    result = simulator.play_match(
        agents,
        seed=42
    )

    assert result.truncated
    assert result.winner is None
    assert result.rounds == 1
    assert result.total_moves == 36


def test_simulator_reproducibility():

    simulator = Simulator()

    agents1 = [
        RandomAgent(i, seed=100 + i)
        for i in range(4)
    ]

    agents2 = [
        RandomAgent(i, seed=100 + i)
        for i in range(4)
    ]

    result1 = simulator.play_match(
        agents1,
        seed=42
    )

    result2 = simulator.play_match(
        agents2,
        seed=42
    )

    assert result1 == result2
