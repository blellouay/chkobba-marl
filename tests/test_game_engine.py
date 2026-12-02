
import random
import pytest

from game.card import Card, Suit, Rank
from game.action import Action
from game.game_engine import GameEngine


@pytest.fixture
def engine():

    game = GameEngine(seed=42)
    game.start_match()

    return game


def play_random_round(engine, seed=42):

    rng = random.Random(seed)

    while not engine.round_over:

        actions = engine.get_legal_actions()

        assert actions

        engine.step(rng.choice(actions))


def test_initialization(engine):

    assert len(engine.players) == 4
    assert engine.match_scores == {0: 0, 1: 0}
    assert engine.round_number == 1
    assert not engine.round_over
    assert not engine.match_over


def test_initial_distribution(engine):

    assert len(engine.table) == 4

    assert all(
        len(p.hand) == 3
        for p in engine.players
    )

    assert len(engine.deck) == 24
    assert engine.deal_number == 1


def test_current_player(engine):

    assert engine.current_player_id == 0
    assert engine.current_player.player_id == 0


def test_legal_actions(engine):

    actions = engine.get_legal_actions()

    assert len(actions) > 0

    assert all(
        action.card in engine.current_player.hand
        for action in actions
    )


def test_turn_rotation(engine):

    for expected_player in [1, 2, 3, 0]:

        action = engine.get_legal_actions()[0]

        engine.step(action)

        assert (
            engine.current_player_id
            == expected_player
        )


def test_illegal_action(engine):

    card = next(
        c for c in engine.deck.cards
        if c not in engine.current_player.hand
    )

    action = Action(card)

    with pytest.raises(ValueError):
        engine.step(action)

    assert engine.move_number == 0


def test_capture_execution(engine):

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    target = Card(Suit.HEARTS, Rank.SEVEN)

    remaining = Card(Suit.CLUBS, Rank.TWO)

    engine.current_player.hand = [card]

    engine.table = [target, remaining]

    action = Action(card, (target,))

    result = engine.step(action)

    assert engine.table == [remaining]

    assert engine.players[0].captured == [
        card, target
    ]

    assert engine.last_capture_player_id == 0

    assert not result["is_chkobba"]


def test_discard_execution(engine):

    card = Card(Suit.DIAMONDS, Rank.ACE)

    target = Card(Suit.HEARTS, Rank.SEVEN)

    engine.current_player.hand = [card]

    engine.table = [target]

    engine.step(Action(card))

    assert engine.table == [target, card]

    assert engine.players[0].hand == []


def test_chkobba_execution(engine):

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    target = Card(Suit.HEARTS, Rank.SEVEN)

    engine.current_player.hand = [card]

    engine.table = [target]

    result = engine.step(
        Action(card, (target,))
    )

    assert engine.table == []
    assert result["is_chkobba"]
    assert engine.players[0].chkobbas == 1


def test_second_deal(engine):

    for _ in range(12):

        action = engine.get_legal_actions()[0]

        engine.step(action)

    assert engine.deal_number == 2
    assert len(engine.deck) == 12

    assert all(
        len(p.hand) == 3
        for p in engine.players
    )


def test_third_deal(engine):

    for _ in range(24):

        action = engine.get_legal_actions()[0]

        engine.step(action)

    assert engine.deal_number == 3
    assert len(engine.deck) == 0


def test_round_completion(engine):

    play_random_round(engine)

    assert engine.round_over
    assert engine.move_number == 36
    assert engine.deal_number == 3
    assert engine.deck.is_empty()
    assert engine.table == []


def test_final_card_distribution(engine):

    play_random_round(engine)

    captured = [
        card
        for player in engine.players
        for card in player.captured
    ]

    assert len(captured) == 40
    assert len(set(captured)) == 40


def test_round_scoring(engine):

    play_random_round(engine)

    for team_id in range(2):

        assert engine.match_scores[team_id] == (
            engine.round_scores[team_id].total
        )


def test_new_round(engine):

    play_random_round(engine)

    previous_scores = engine.match_scores.copy()

    engine.start_round()

    assert engine.round_number == 2
    assert engine.starting_player_id == 1
    assert engine.current_player_id == 1
    assert engine.move_number == 0
    assert engine.deal_number == 1

    assert engine.match_scores == previous_scores

    assert all(
        p.captured == []
        and p.chkobbas == 0
        for p in engine.players
    )


def test_complete_match(engine):

    rng = random.Random(42)

    max_rounds = 200

    while not engine.match_over:

        assert engine.round_number <= max_rounds

        while not engine.round_over:

            engine.step(
                rng.choice(
                    engine.get_legal_actions()
                )
            )

        if not engine.match_over:
            engine.start_round()

    assert engine.winner in [0, 1]

    assert (
        engine.match_scores[engine.winner]
        >= engine.target_score
    )

    assert (
        engine.match_scores[engine.winner]
        > engine.match_scores[1 - engine.winner]
    )


def test_start_new_match(engine):

    play_random_round(engine)

    engine.start_match()

    assert engine.round_number == 1
    assert engine.match_scores == {0: 0, 1: 0}
    assert engine.move_number == 0
    assert engine.winner is None
    assert not engine.match_over


def assert_card_conservation(engine):

    all_cards = (
        engine.deck.cards
        + engine.table
        + [
            card
            for p in engine.players
            for card in p.hand
        ]
        + [
            card
            for p in engine.players
            for card in p.captured
        ]
    )

    assert len(all_cards) == 40

    assert len(set(all_cards)) == 40

    assert {
        card.id for card in all_cards
    } == set(range(40))


@pytest.mark.parametrize("seed", range(10))
def test_card_conservation(seed):

    engine = GameEngine(seed=seed)

    rng = random.Random(seed)

    engine.start_match()

    assert_card_conservation(engine)

    while not engine.round_over:

        action = rng.choice(
            engine.get_legal_actions()
        )

        engine.step(action)

        assert_card_conservation(engine)

def prepare_final_move(engine, hand_card, table_cards):

    all_cards = (
        engine.deck.cards
        + engine.table
        + [
            c
            for p in engine.players
            for c in p.hand
        ]
    )

    for player in engine.players:
        player.reset()

    engine.deck.cards.clear()

    engine.table = list(table_cards)

    engine.current_player_id = 3

    engine.players[3].receive_cards([hand_card])

    remaining_cards = [
        c for c in all_cards
        if c != hand_card
        and c not in table_cards
    ]

    engine.players[0].capture_cards(
        remaining_cards
    )

    engine.last_capture_player_id = 0

    engine.move_number = 35
    engine.deal_number = 3


def test_last_capture_no_chkobba(engine):

    hand_card = Card(
        Suit.DIAMONDS,
        Rank.SEVEN
    )

    target = Card(
        Suit.HEARTS,
        Rank.SEVEN
    )

    prepare_final_move(
        engine,
        hand_card,
        [target]
    )

    result = engine.step(
        Action(hand_card, (target,))
    )

    assert engine.round_over
    assert not result["is_chkobba"]
    assert engine.players[3].chkobbas == 0

    assert_card_conservation(engine)


def test_leftover_cards(engine):

    hand_card = Card(
        Suit.DIAMONDS,
        Rank.ACE
    )

    target = Card(
        Suit.HEARTS,
        Rank.SEVEN
    )

    prepare_final_move(
        engine,
        hand_card,
        [target]
    )

    engine.step(Action(hand_card))

    assert engine.round_over
    assert engine.table == []

    assert hand_card in engine.players[0].captured
    assert target in engine.players[0].captured

    assert engine.players[0].chkobbas == 0

    assert_card_conservation(engine)
