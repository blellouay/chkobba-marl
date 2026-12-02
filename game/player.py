
from game.card import Card


class Player:

    def __init__(self, player_id: int):

        if player_id not in range(4):
            raise ValueError("Player ID must be between 0 and 3")

        self.player_id = player_id
        self.team_id = player_id % 2

        self.hand: list[Card] = []
        self.captured: list[Card] = []
        self.chkobbas = 0

    def receive_cards(self, cards: list[Card]):
        self.hand.extend(cards)

    def play_card(self, card: Card) -> Card:

        if card not in self.hand:
            raise ValueError("Card is not in the player's hand")

        self.hand.remove(card)

        return card

    def capture_cards(self, cards: list[Card]):
        self.captured.extend(cards)

    def add_chkobba(self):
        self.chkobbas += 1

    def has_cards(self) -> bool:
        return len(self.hand) > 0

    def reset(self):
        self.hand.clear()
        self.captured.clear()
        self.chkobbas = 0

    def __str__(self) -> str:

        hand = ", ".join(str(card) for card in self.hand)

        return (
            f"Player {self.player_id} "
            f"(Team {self.team_id}): [{hand}]"
        )
