
from itertools import combinations

from game.card import Card
from game.action import Action


class Rules:

    @staticmethod
    def get_capture_options(
        card: Card,
        table: list[Card]
    ) -> list[tuple[Card, ...]]:

        # Step 1: Find direct captures
        direct_captures = [
            (table_card,)
            for table_card in table
            if table_card.value == card.value
        ]

        # Direct captures have priority
        if direct_captures:
            return direct_captures

        # Step 2: Find capture combinations
        capture_options = []

        max_size = min(len(table), card.value)

        for size in range(2, max_size + 1):

            for combination in combinations(table, size):

                total = sum(
                    c.value for c in combination
                )

                if total == card.value:
                    capture_options.append(combination)

        return capture_options

    @staticmethod
    def get_legal_actions(
        hand: list[Card],
        table: list[Card]
    ) -> list[Action]:

        actions = []

        for card in hand:

            captures = Rules.get_capture_options(
                card, table
            )

            if captures:

                for captured_cards in captures:

                    actions.append(
                        Action(
                            card=card,
                            captured=captured_cards
                        )
                    )

            else:

                actions.append(
                    Action(card=card)
                )

        return actions

    @staticmethod
    def is_chkobba(
        action: Action,
        table: list[Card],
        is_last_move: bool = False
    ) -> bool:

        return (
            not is_last_move
            and action.is_capture
            and set(action.captured) == set(table)
        )
