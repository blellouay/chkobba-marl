
import random

from dataclasses import dataclass
from math import comb

from game.card import Card, Suit, Rank
from game.action import Action

from agents.base_agent import BaseAgent
from agents.observation import Observation


@dataclass(frozen=True)
class HeuristicWeights:

    card: float = 1.0

    diamond: float = 2.0

    seven: float = 3.0

    six: float = 1.5

    haya: float = 8.0

    chkobba: float = 10.0

    danger: float = 6.0


class HeuristicAgent(BaseAgent):

    def __init__(
        self,
        agent_id: int,
        seed: int | None = None,
        weights: HeuristicWeights | None = None
    ):

        super().__init__(
            agent_id=agent_id,
            name="HeuristicAgent"
        )

        self.rng = random.Random(seed)

        self.weights = (
            weights
            if weights is not None
            else HeuristicWeights()
        )

    def _card_score(self, card: Card) -> float:

        score = self.weights.card

        if card.suit == Suit.DIAMONDS:

            score += self.weights.diamond

        if card.rank == Rank.SEVEN:

            score += self.weights.seven

        if card.rank == Rank.SIX:

            score += self.weights.six

        if (
            card.suit == Suit.DIAMONDS
            and card.rank == Rank.SEVEN
        ):

            score += self.weights.haya

        return score

    def _table_after_action(
        self,
        observation: Observation,
        action: Action
    ) -> list[Card]:

        table = list(observation.table)

        if action.is_capture:

            for card in action.captured:

                table.remove(card)

        else:

            table.append(action.card)

        return table

    def _get_unknown_cards(
        self,
        observation: Observation
    ) -> set[Card]:

        all_cards = {
            Card(suit, rank)
            for suit in Suit
            for rank in Rank
        }

        known_cards = set(observation.hand)

        known_cards.update(observation.table)

        for _, action in observation.history:

            known_cards.add(action.card)

            known_cards.update(action.captured)

        return all_cards - known_cards

    @staticmethod
    def _probability_at_least_one(
        population: int,
        successes: int,
        draws: int
    ) -> float:

        if (
            population < 0
            or not 0 <= successes <= population
            or not 0 <= draws <= population
        ):

            raise ValueError(
                "Invalid probability parameters"
            )

        if draws == 0 or successes == 0:

            return 0.0

        if population - successes < draws:

            return 1.0

        return 1.0 - (
            comb(population - successes, draws)
            / comb(population, draws)
        )

    def _estimate_danger(
        self,
        observation: Observation,
        action: Action
    ) -> float:

        # The final move has no subsequent opponent
        if observation.move_number == 35:

            return 0.0

        table = self._table_after_action(
            observation,
            action
        )

        # An empty table cannot be captured
        if not table:

            return 0.0

        total_value = sum(
            card.value for card in table
        )

        # No card has a value greater than 10
        if total_value > 10:

            return 0.0

        next_player_id = (
            observation.player_id + 1
        ) % 4

        opponent_hand_size = (
            observation.hand_sizes[next_player_id]
        )

        # Detect a new deal after the current move
        if (
            sum(observation.hand_sizes) == 1
            and observation.remaining_deck >= 12
        ):

            opponent_hand_size = 3

        unknown_cards = self._get_unknown_cards(
            observation
        )

        dangerous_cards = sum(
            card.value == total_value
            for card in unknown_cards
        )

        return self._probability_at_least_one(
            population=len(unknown_cards),
            successes=dangerous_cards,
            draws=opponent_hand_size
        )

    def evaluate_action(
        self,
        observation: Observation,
        action: Action
    ) -> float:

        score = 0.0

        if action.is_capture:

            captured_cards = (
                action.card,
                *action.captured
            )

            score += sum(
                self._card_score(card)
                for card in captured_cards
            )

            # Check if the action clears the table
            is_chkobba = (
                len(action.captured)
                == len(observation.table)
                and observation.move_number != 35
            )

            if is_chkobba:

                score += self.weights.chkobba

        else:

            # Avoid discarding valuable cards
            score -= (
                0.25 * self._card_score(action.card)
            )

        # Penalize dangerous remaining tables
        danger = self._estimate_danger(
            observation,
            action
        )

        score -= self.weights.danger * danger

        return score

    def select_action(
        self,
        observation: Observation
    ) -> Action:

        if observation.player_id != self.agent_id:

            raise ValueError(
                "Observation belongs to another agent"
            )

        actions = observation.legal_actions

        if not actions:

            raise ValueError(
                "No legal actions available"
            )

        scores = [
            self.evaluate_action(
                observation,
                action
            )
            for action in actions
        ]

        best_score = max(scores)

        best_actions = [
            action
            for action, score in zip(
                actions, scores
            )
            if score == best_score
        ]

        return self.rng.choice(best_actions)
