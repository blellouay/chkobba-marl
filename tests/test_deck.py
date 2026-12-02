
import pytest

from game.deck import Deck


def test_deck_size():
    deck = Deck()
    assert len(deck) == 40


def test_unique_cards():
    deck = Deck()
    ids = [card.id for card in deck.cards]

    assert len(set(ids)) == 40
    assert set(ids) == set(range(40))


def test_shuffle():
    deck = Deck(seed=42)
    original_cards = deck.cards.copy()

    deck.shuffle()

    assert deck.cards != original_cards
    assert set(deck.cards) == set(original_cards)


def test_deal():
    deck = Deck()
    hand = deck.deal(3)

    assert len(hand) == 3
    assert len(deck) == 37


def test_empty_deck():
    deck = Deck()
    deck.deal(40)

    assert deck.is_empty()


def test_invalid_deal():
    deck = Deck()

    with pytest.raises(ValueError):
        deck.deal(41)


def test_reproducibility():
    deck1 = Deck(seed=42)
    deck2 = Deck(seed=42)

    deck1.shuffle()
    deck2.shuffle()

    assert deck1.cards == deck2.cards
