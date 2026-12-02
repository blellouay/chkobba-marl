
from dataclasses import dataclass
from enum import Enum


class Suit(Enum):
    HEARTS = "♥"
    DIAMONDS = "♦"
    CLUBS = "♣"
    SPADES = "♠"


class Rank(Enum):
    ACE = 1
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    QUEEN = 8
    JACK = 9
    KING = 10


@dataclass(frozen=True)
class Card:
    suit: Suit
    rank: Rank

    @property
    def value(self) -> int:
        return self.rank.value

    @property
    def id(self) -> int:
        suit_index = list(Suit).index(self.suit)
        return suit_index * 10 + self.value - 1

    def __str__(self) -> str:
        symbols = {
            Rank.ACE: "A",
            Rank.QUEEN: "Q",
            Rank.JACK: "J",
            Rank.KING: "K"
        }

        rank_symbol = symbols.get(
            self.rank, str(self.value)
        )

        return f"{rank_symbol}{self.suit.value}"
