
from game.card import Card, Suit, Rank
from game.rules import Rules
from game.action import Action


def test_direct_capture():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)
    target = Card(Suit.HEARTS, Rank.SEVEN)

    table = [target]

    assert Rules.get_capture_options(
        card, table
    ) == [(target,)]


def test_sum_capture():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    c1 = Card(Suit.CLUBS, Rank.THREE)
    c2 = Card(Suit.HEARTS, Rank.FOUR)

    assert Rules.get_capture_options(
        card, [c1, c2]
    ) == [(c1, c2)]


def test_direct_capture_priority():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    direct = Card(Suit.HEARTS, Rank.SEVEN)
    c1 = Card(Suit.CLUBS, Rank.THREE)
    c2 = Card(Suit.HEARTS, Rank.FOUR)

    table = [direct, c1, c2]

    assert Rules.get_capture_options(
        card, table
    ) == [(direct,)]


def test_multiple_direct_captures():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    c1 = Card(Suit.HEARTS, Rank.SEVEN)
    c2 = Card(Suit.SPADES, Rank.SEVEN)

    options = Rules.get_capture_options(
        card, [c1, c2]
    )

    assert options == [(c1,), (c2,)]


def test_multiple_combinations():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    c1 = Card(Suit.CLUBS, Rank.TWO)
    c2 = Card(Suit.DIAMONDS, Rank.FIVE)
    c3 = Card(Suit.HEARTS, Rank.THREE)
    c4 = Card(Suit.SPADES, Rank.FOUR)

    table = [c1, c2, c3, c4]

    options = Rules.get_capture_options(
        card, table
    )

    assert len(options) == 2
    assert (c1, c2) in options
    assert (c3, c4) in options


def test_three_card_capture():

    card = Card(Suit.DIAMONDS, Rank.NINE) \
        if hasattr(Rank, "NINE") \
        else Card(Suit.DIAMONDS, Rank.JACK)

    table = [
        Card(Suit.CLUBS, Rank.TWO),
        Card(Suit.HEARTS, Rank.THREE),
        Card(Suit.SPADES, Rank.FOUR)
    ]

    assert Rules.get_capture_options(
        card, table
    ) == [tuple(table)]


def test_no_capture():

    card = Card(Suit.DIAMONDS, Rank.ACE)
    table = [Card(Suit.CLUBS, Rank.SEVEN)]

    actions = Rules.get_legal_actions(
        [card], table
    )

    assert actions == [Action(card)]


def test_empty_table():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    actions = Rules.get_legal_actions(
        [card], []
    )

    assert actions == [Action(card)]


def test_mandatory_capture():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)
    target = Card(Suit.HEARTS, Rank.SEVEN)

    actions = Rules.get_legal_actions(
        [card], [target]
    )

    assert actions == [Action(card, (target,))]
    assert Action(card) not in actions


def test_chkobba():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    table = [
        Card(Suit.CLUBS, Rank.THREE),
        Card(Suit.HEARTS, Rank.FOUR)
    ]

    action = Action(card, tuple(table))

    assert Rules.is_chkobba(action, table)


def test_last_move_no_chkobba():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)
    target = Card(Suit.HEARTS, Rank.SEVEN)

    action = Action(card, (target,))

    assert not Rules.is_chkobba(
        action,
        [target],
        is_last_move=True
    )


def test_discard_is_not_chkobba():

    card = Card(Suit.DIAMONDS, Rank.SEVEN)

    assert not Rules.is_chkobba(
        Action(card), []
    )
