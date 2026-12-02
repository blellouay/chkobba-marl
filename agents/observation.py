
from dataclasses import dataclass

from game.card import Card
from game.action import Action
from game.game_engine import GameEngine


@dataclass(frozen=True)
class Observation:

    player_id: int
    team_id: int

    hand: tuple[Card, ...]
    table: tuple[Card, ...]

    match_scores: tuple[int, int]

    captured_counts: tuple[int, ...]
    chkobba_counts: tuple[int, ...]
    hand_sizes: tuple[int, ...]

    remaining_deck: int

    round_number: int
    deal_number: int
    move_number: int

    history: tuple[tuple[int, Action], ...]

    legal_actions: tuple[Action, ...]

    @classmethod
    def from_engine(
        cls,
        engine: GameEngine
    ) -> "Observation":

        if engine.round_over or engine.match_over:
            raise RuntimeError("No active turn")

        player = engine.current_player

        return cls(
            player_id=player.player_id,
            team_id=player.team_id,

            hand=tuple(player.hand),
            table=tuple(engine.table),

            match_scores=(
                engine.match_scores[0],
                engine.match_scores[1]
            ),

            captured_counts=tuple(
                len(p.captured)
                for p in engine.players
            ),

            chkobba_counts=tuple(
                p.chkobbas
                for p in engine.players
            ),

            hand_sizes=tuple(
                len(p.hand)
                for p in engine.players
            ),

            remaining_deck=len(engine.deck),

            round_number=engine.round_number,
            deal_number=engine.deal_number,
            move_number=engine.move_number,

            history=tuple(engine.history),

            legal_actions=tuple(
                engine.get_legal_actions()
            )
        )
