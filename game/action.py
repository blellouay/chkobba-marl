
from dataclasses import dataclass

from game.card import Card


@dataclass(frozen=True)
class Action:

    card: Card
    captured: tuple[Card, ...] = ()

    @property
    def is_capture(self) -> bool:
        return len(self.captured) > 0

    def __str__(self) -> str:

        if not self.is_capture:
            return f"Play {self.card} without capture"

        captured_cards = ", ".join(
            str(card) for card in self.captured
        )

        return f"Play {self.card} -> Capture [{captured_cards}]"
