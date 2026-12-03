
import csv

import matplotlib.pyplot as plt

from statistics import mean


def load_results():

    with open(
        "results/heuristic_vs_random.csv",
        encoding="utf-8"
    ) as file:

        rows = list(csv.DictReader(file))

    return [
        row for row in rows
        if row["truncated"] == "False"
    ]


def plot_comparison(rows):

    if not rows:

        raise ValueError("No completed matches")

    total = len(rows)

    heuristic_wins = sum(
        row["heuristic_won"] == "True"
        for row in rows
    )

    heuristic_rate = (
        heuristic_wins / total * 100
    )

    # Chart 1: Win rates

    plt.figure(figsize=(7, 5))

    bars = plt.bar(
        ["Heuristic", "Random"],
        [heuristic_rate, 100 - heuristic_rate]
    )

    plt.bar_label(bars, fmt="%.2f%%")

    plt.axhline(
        50,
        linestyle="--",
        label="Balanced performance"
    )

    plt.ylim(0, 100)

    plt.ylabel("Win rate (%)")

    plt.title("Heuristic vs Random Agents")

    plt.legend()

    plt.tight_layout()

    plt.savefig(
        "results/heuristic_win_rates.png",
        dpi=150
    )

    plt.show()

    # Chart 2: Average match scores

    scores = [
        mean(
            int(row["heuristic_score"])
            for row in rows
        ),

        mean(
            int(row["random_score"])
            for row in rows
        )
    ]

    plt.figure(figsize=(7, 5))

    bars = plt.bar(
        ["Heuristic", "Random"],
        scores
    )

    plt.bar_label(bars, fmt="%.2f")

    plt.ylabel("Average final score")

    plt.title("Average Match Scores")

    plt.tight_layout()

    plt.savefig(
        "results/heuristic_average_scores.png",
        dpi=150
    )

    plt.show()

    # Chart 3: Chkobbas per round

    total_rounds = sum(
        int(row["rounds"])
        for row in rows
    )

    chkobbas = [
        sum(
            int(row["heuristic_chkobbas"])
            for row in rows
        ) / total_rounds,

        sum(
            int(row["random_chkobbas"])
            for row in rows
        ) / total_rounds
    ]

    plt.figure(figsize=(7, 5))

    bars = plt.bar(
        ["Heuristic", "Random"],
        chkobbas
    )

    plt.bar_label(bars, fmt="%.3f")

    plt.ylabel("Average Chkobbas per round")

    plt.title("Chkobba Performance")

    plt.tight_layout()

    plt.savefig(
        "results/heuristic_chkobbas.png",
        dpi=150
    )

    plt.show()

    # Chart 4: Score difference distribution

    differences = [
        int(row["heuristic_score"])
        - int(row["random_score"])
        for row in rows
    ]

    plt.figure(figsize=(8, 5))

    plt.hist(
        differences,
        bins=range(
            min(differences),
            max(differences) + 2
        ),
        edgecolor="black"
    )

    plt.axvline(
        0,
        linestyle="--",
        label="Equal scores"
    )

    plt.xlabel("Heuristic score - Random score")

    plt.ylabel("Frequency")

    plt.title("Score Difference Distribution")

    plt.legend()

    plt.tight_layout()

    plt.savefig(
        "results/heuristic_score_difference.png",
        dpi=150
    )

    plt.show()


if __name__ == "__main__":

    rows = load_results()

    plot_comparison(rows)
