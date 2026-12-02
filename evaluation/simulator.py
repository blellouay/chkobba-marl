
from dataclasses import dataclass

from game.game_engine import GameEngine

from agents.base_agent import BaseAgent
from agents.observation import Observation


@dataclass
class MatchResult:

    seed: int | None

    winner: int | None

    team0_score: int
    team1_score: int

    rounds: int
    total_moves: int

    team0_chkobbas: int
    team1_chkobbas: int

    truncated: bool = False


class Simulator:

    def __init__(
        self,
        target_score: int = 21,
        max_rounds: int = 200
    ):

        if target_score <= 0 or max_rounds <= 0:
            raise ValueError(
                "Limits must be positive"
            )

        self.target_score = target_score
        self.max_rounds = max_rounds

    def play_match(
        self,
        agents: list[BaseAgent],
        seed: int | None = None
    ) -> MatchResult:

        if (
            len(agents) != 4
            or sorted(a.agent_id for a in agents)
            != [0, 1, 2, 3]
        ):
            raise ValueError(
                "Exactly four unique agents required"
            )

        agents_by_id = {
            agent.agent_id: agent
            for agent in agents
        }

        engine = GameEngine(
            seed=seed,
            target_score=self.target_score
        )

        for agent in agents:
            agent.reset()

        engine.start_match()

        total_moves = 0

        team_chkobbas = {
            0: 0,
            1: 0
        }

        while not engine.match_over:

            while not engine.round_over:

                player_id = engine.current_player_id

                agent = agents_by_id[player_id]

                observation = (
                    Observation.from_engine(engine)
                )

                action = agent.select_action(
                    observation
                )

                engine.step(action)

                total_moves += 1

            # Record completed round statistics
            for team_id in range(2):

                team_chkobbas[team_id] += (
                    engine.round_scores[
                        team_id
                    ].chkobba
                )

            if engine.match_over:
                break

            if engine.round_number >= self.max_rounds:
                break

            engine.start_round()

        return MatchResult(
            seed=seed,
            winner=engine.winner,

            team0_score=engine.match_scores[0],
            team1_score=engine.match_scores[1],

            rounds=engine.round_number,
            total_moves=total_moves,

            team0_chkobbas=team_chkobbas[0],
            team1_chkobbas=team_chkobbas[1],

            truncated=not engine.match_over
        )
