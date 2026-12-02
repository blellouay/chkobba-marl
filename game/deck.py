
import random

from game.card import Card, Suit, Rank


class Deck:

    def __init__(self, seed: int | None = None):
        self.rng = random.Random(seed)
        self.cards: list[Card] = []
        self.reset()

    def reset(self):
        self.cards = [
            Card(suit, rank)
            for suit in Suit
            for rank in Rank
        ]

    def shuffle(self):
        self.rng.shuffle(self.cards)

    def deal(self, number: int = 1) -> list[Card]:

        if number < 0 or number > len(self.cards):
            raise ValueError("Invalid number of cards")

        return [
            self.cards.pop()
            for _ in range(number)
        ]

    def is_empty(self) -> bool:
        return len(self.cards) == 0

    def __len__(self) -> int:
        return len(self.cards)
