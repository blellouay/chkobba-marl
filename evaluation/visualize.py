
import csv

from pathlib import Path

import matplotlib.pyplot as plt


def load_results():

    path = Path(
        "results/random_baseline.csv"
    )

    with path.open(
        encoding="utf-8"
    ) as file:

        rows = list(csv.DictReader(file))

    return [
        row for row in rows
        if row["truncated"] == "False"
    ]


def plot_win_rates(rows):

    total = len(rows)

    wins0 = sum(
        row["winner"] == "0"
        for row in rows
    )

    wins1 = sum(
        row["winner"] == "1"
        for row in rows
    )

    rates = [
        wins0 / total * 100,
        wins1 / total * 100
    ]

    plt.figure(figsize=(7, 5))

    bars = plt.bar(
        ["Team 0", "Team 1"],
        rates
    )

    plt.bar_label(
        bars,
        fmt="%.2f%%"
    )

    plt.axhline(
        50,
        linestyle="--",
        label="Balanced baseline"
    )

    plt.ylim(0, 100)

    plt.ylabel("Win rate (%)")
    plt.title("Random Agents: Win Rates")

    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "results/win_rates.png",
        dpi=150
    )

    plt.show()


def plot_score_distribution(rows):

    team0 = [
        int(row["team0_score"])
        for row in rows
    ]

    team1 = [
        int(row["team1_score"])
        for row in rows
    ]

    plt.figure(figsize=(8, 5))

    bins = range(
        min(team0 + team1),
        max(team0 + team1) + 2
    )

    plt.hist(
        team0,
        bins=bins,
        alpha=0.6,
        label="Team 0"
    )

    plt.hist(
        team1,
        bins=bins,
        alpha=0.6,
        label="Team 1"
    )

    plt.xlabel("Final match score")
    plt.ylabel("Frequency")
    plt.title("Distribution of Final Scores")

    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "results/score_distribution.png",
        dpi=150
    )

    plt.show()


def plot_round_distribution(rows):

    rounds = [
        int(row["rounds"])
        for row in rows
    ]

    plt.figure(figsize=(8, 5))

    plt.hist(
        rounds,
        bins=range(
            min(rounds),
            max(rounds) + 2
        ),
        align="left",
        edgecolor="black"
    )

    plt.xlabel("Rounds per match")
    plt.ylabel("Frequency")
    plt.title("Match Duration Distribution")

    plt.tight_layout()

    plt.savefig(
        "results/round_distribution.png",
        dpi=150
    )

    plt.show()


def plot_cumulative_win_rate(rows):

    matches = []
    win_rates = []

    wins = 0

    for i, row in enumerate(rows, start=1):

        wins += int(row["winner"] == "0")

        matches.append(i)

        win_rates.append(
            wins / i * 100
        )

    plt.figure(figsize=(9, 5))

    plt.plot(
        matches,
        win_rates,
        label="Team 0 win rate"
    )

    plt.axhline(
        50,
        linestyle="--",
        label="Expected baseline"
    )

    plt.xlabel("Number of completed matches")
    plt.ylabel("Cumulative win rate (%)")

    plt.title("Win Rate Stabilization")

    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "results/cumulative_win_rate.png",
        dpi=150
    )

    plt.show()


if __name__ == "__main__":

    rows = load_results()

    if not rows:

        print("No completed matches found")

    else:

        plot_win_rates(rows)

        plot_score_distribution(rows)

        plot_round_distribution(rows)

        plot_cumulative_win_rate(rows)
