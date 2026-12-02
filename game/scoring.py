
from dataclasses import dataclass

from game.card import Card, Suit, Rank
from game.player import Player


@dataclass
class Score:

    karta: int = 0
    dinari: int = 0
    bermila: int = 0
    haya: int = 0
    chkobba: int = 0

    @property
    def total(self) -> int:

        return (
            self.karta
            + self.dinari
            + self.bermila
            + self.haya
            + self.chkobba
        )

    def __str__(self) -> str:

        return (
            f"Karta: {self.karta} | "
            f"Dinari: {self.dinari} | "
            f"Bermila: {self.bermila} | "
            f"Haya: {self.haya} | "
            f"Chkobba: {self.chkobba} | "
            f"Total: {self.total}"
        )


@dataclass
class TeamStats:

    cards: int = 0
    diamonds: int = 0
    sevens: int = 0
    sixes: int = 0
    has_haya: bool = False
    chkobbas: int = 0


class Scoring:

    @staticmethod
    def get_team_stats(
        players: list[Player],
        team_id: int
    ) -> TeamStats:

        team_players = [
            player for player in players
            if player.team_id == team_id
        ]

        captured_cards = [
            card
            for player in team_players
            for card in player.captured
        ]

        return TeamStats(
            cards=len(captured_cards),

            diamonds=sum(
                card.suit == Suit.DIAMONDS
                for card in captured_cards
            ),

            sevens=sum(
                card.rank == Rank.SEVEN
                for card in captured_cards
            ),

            sixes=sum(
                card.rank == Rank.SIX
                for card in captured_cards
            ),

            has_haya=Card(
                Suit.DIAMONDS,
                Rank.SEVEN
            ) in captured_cards,

            chkobbas=sum(
                player.chkobbas
                for player in team_players
            )
        )

    @staticmethod
    def calculate_round_scores(
        players: list[Player]
    ) -> dict[int, Score]:

        stats0 = Scoring.get_team_stats(players, 0)
        stats1 = Scoring.get_team_stats(players, 1)

        score0 = Score()
        score1 = Score()

        # Karta
        if stats0.cards > stats1.cards:
            score0.karta = 1

        elif stats1.cards > stats0.cards:
            score1.karta = 1

        # Dinari
        if stats0.diamonds > stats1.diamonds:
            score0.dinari = 1

        elif stats1.diamonds > stats0.diamonds:
            score1.dinari = 1

        # Bermila
        if stats0.sevens > stats1.sevens:
            score0.bermila = 1

        elif stats1.sevens > stats0.sevens:
            score1.bermila = 1

        else:

            if stats0.sixes > stats1.sixes:
                score0.bermila = 1

            elif stats1.sixes > stats0.sixes:
                score1.bermila = 1

        # Haya
        score0.haya = int(stats0.has_haya)
        score1.haya = int(stats1.has_haya)

        # Chkobba
        score0.chkobba = stats0.chkobbas
        score1.chkobba = stats1.chkobbas

        return {
            0: score0,
            1: score1
        }

    @staticmethod
    def get_winner(
        match_scores: dict[int, int],
        target_score: int = 21
    ) -> int | None:

        score0 = match_scores[0]
        score1 = match_scores[1]

        if max(score0, score1) < target_score:
            return None

        if score0 == score1:
            return None

        return 0 if score0 > score1 else 1
