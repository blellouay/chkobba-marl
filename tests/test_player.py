
import pytest

from game.player import Player
from game.card import Card, Suit, Rank


def test_team_assignment():

    players = [Player(i) for i in range(4)]

    assert [p.team_id for p in players] == [0, 1, 0, 1]


def test_receive_cards():

    player = Player(0)

    cards = [
        Card(Suit.DIAMONDS, Rank.SEVEN),
        Card(Suit.CLUBS, Rank.THREE)
    ]

    player.receive_cards(cards)

    assert len(player.hand) == 2


def test_play_card():

    player = Player(0)
    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    player.receive_cards([card])

    assert player.play_card(card) == card
    assert not player.has_cards()


def test_invalid_card():

    player = Player(0)
    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    with pytest.raises(ValueError):
        player.play_card(card)


def test_capture_cards():

    player = Player(0)
    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    player.capture_cards([card])

    assert player.captured == [card]


def test_reset():

    player = Player(0)
    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    player.receive_cards([card])
    player.capture_cards([
        Card(Suit.CLUBS, Rank.THREE)
    ])
    player.add_chkobba()

    player.reset()

    assert player.hand == []
    assert player.captured == []
    assert player.chkobbas == 0
    assert player.team_id == 0
