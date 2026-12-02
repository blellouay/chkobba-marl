
import pytest

from game.card import Card, Suit, Rank
from game.deck import Deck
from game.player import Player
from game.scoring import Score, Scoring


@pytest.fixture
def players():
    return [Player(i) for i in range(4)]


def distribute_cards(players, team0_cards):

    deck = Deck()

    team1_cards = [
        card for card in deck.cards
        if card not in team0_cards
    ]

    players[0].capture_cards(team0_cards)
    players[1].capture_cards(team1_cards)


def test_score_total():

    score = Score(
        karta=1,
        dinari=1,
        bermila=1,
        haya=1,
        chkobba=2
    )

    assert score.total == 6


def test_team_aggregation(players):

    players[0].capture_cards([
        Card(Suit.HEARTS, Rank.SEVEN)
    ])

    players[2].capture_cards([
        Card(Suit.DIAMONDS, Rank.SEVEN)
    ])

    stats = Scoring.get_team_stats(players, 0)

    assert stats.cards == 2
    assert stats.sevens == 2
    assert stats.diamonds == 1
    assert stats.has_haya


def test_karta(players):

    distribute_cards(players, Deck().cards[:24])

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].karta == 1
    assert scores[1].karta == 0


def test_karta_tie(players):

    distribute_cards(players, Deck().cards[:20])

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].karta == 0
    assert scores[1].karta == 0


def test_dinari(players):

    diamonds = [
        card for card in Deck().cards
        if card.suit == Suit.DIAMONDS
    ]

    distribute_cards(players, diamonds[:6])

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].dinari == 1
    assert scores[1].dinari == 0


def test_dinari_tie(players):

    diamonds = [
        card for card in Deck().cards
        if card.suit == Suit.DIAMONDS
    ]

    distribute_cards(players, diamonds[:5])

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].dinari == 0
    assert scores[1].dinari == 0


def test_haya(players):

    distribute_cards(players, [
        Card(Suit.DIAMONDS, Rank.SEVEN)
    ])

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].haya == 1
    assert scores[1].haya == 0


def test_bermila_sevens(players):

    distribute_cards(players, [
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.DIAMONDS, Rank.SEVEN),
        Card(Suit.CLUBS, Rank.SEVEN)
    ])

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].bermila == 1
    assert scores[1].bermila == 0


def test_bermila_sixes_tiebreak(players):

    distribute_cards(players, [
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.DIAMONDS, Rank.SEVEN),

        Card(Suit.HEARTS, Rank.SIX),
        Card(Suit.DIAMONDS, Rank.SIX),
        Card(Suit.CLUBS, Rank.SIX)
    ])

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].bermila == 1
    assert scores[1].bermila == 0


def test_bermila_complete_tie(players):

    distribute_cards(players, [
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.DIAMONDS, Rank.SEVEN),

        Card(Suit.HEARTS, Rank.SIX),
        Card(Suit.DIAMONDS, Rank.SIX)
    ])

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].bermila == 0
    assert scores[1].bermila == 0


def test_chkobba_aggregation(players):

    distribute_cards(players, Deck().cards[:20])

    players[0].add_chkobba()
    players[0].add_chkobba()
    players[2].add_chkobba()
    players[1].add_chkobba()

    scores = Scoring.calculate_round_scores(players)

    assert scores[0].chkobba == 3
    assert scores[1].chkobba == 1


@pytest.mark.parametrize(
    "match_scores, expected",
    [
        ({0: 18, 1: 16}, None),
        ({0: 21, 1: 18}, 0),
        ({0: 18, 1: 23}, 1),
        ({0: 21, 1: 21}, None),
        ({0: 22, 1: 21}, 0),
        ({0: 23, 1: 25}, 1)
    ]
)
def test_match_winner(match_scores, expected):

    assert Scoring.get_winner(
        match_scores
    ) == expected


def test_custom_target():

    assert Scoring.get_winner(
        {0: 11, 1: 8},
        target_score=11
    ) == 0
