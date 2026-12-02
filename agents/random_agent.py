
import random

from agents.base_agent import BaseAgent
from agents.observation import Observation
from game.action import Action


class RandomAgent(BaseAgent):

    def __init__(
        self,
        agent_id: int,
        seed: int | None = None
    ):

        super().__init__(
            agent_id=agent_id,
            name="RandomAgent"
        )

        self.rng = random.Random(seed)

    def select_action(
        self,
        observation: Observation
    ) -> Action:

        if observation.player_id != self.agent_id:
            raise ValueError(
                "Observation belongs to another agent"
            )

        legal_actions = observation.legal_actions

        if not legal_actions:
            raise ValueError(
                "No legal actions available"
            )

        return self.rng.choice(legal_actions)
