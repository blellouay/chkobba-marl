
from abc import ABC, abstractmethod

from game.action import Action
from agents.observation import Observation


class BaseAgent(ABC):

    def __init__(
        self,
        agent_id: int,
        name: str = "BaseAgent"
    ):

        if agent_id not in range(4):
            raise ValueError(
                "Agent ID must be between 0 and 3"
            )

        self.agent_id = agent_id
        self.team_id = agent_id % 2
        self.name = name

    @abstractmethod
    def select_action(
        self,
        observation: Observation
    ) -> Action:

        pass

    def reset(self):

        pass

    def __str__(self) -> str:

        return (
            f"{self.name} "
            f"(Agent {self.agent_id}, "
            f"Team {self.team_id})"
        )
