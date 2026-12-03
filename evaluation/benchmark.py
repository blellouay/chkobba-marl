
import csv
import time
import random

from pathlib import Path
from dataclasses import asdict
from statistics import mean

from agents.random_agent import RandomAgent

from evaluation.simulator import (
    Simulator,
    MatchResult
)


def run_benchmark(
    num_matches: int = 1000,
    base_seed: int = 42
) -> list[MatchResult]:

    if num_matches <= 0:
        raise ValueError(
            "Number of matches must be positive"
        )

    simulator = Simulator(
        target_score=21
    )

    master_rng = random.Random(base_seed)

    results = []

    start_time = time.perf_counter()

    for match_id in range(num_matches):

        match_seed = master_rng.getrandbits(64)

        agents = [
            RandomAgent(
                agent_id=i,
                seed=master_rng.getrandbits(64)
            )
            for i in range(4)
        ]

        result = simulator.play_match(
            agents,
            seed=match_seed
        )

        results.append(result)

        if (match_id + 1) % 100 == 0:

            print(
                f"Completed "
                f"{match_id + 1}/{num_matches} matches"
            )

    elapsed = (
        time.perf_counter() - start_time
    )

    print(
        f"\nSimulation time: {elapsed:.2f} seconds"
    )

    print(
        f"Matches per second: "
        f"{num_matches / elapsed:.2f}"
    )

    return results


def analyze_results(
    results: list[MatchResult]
):

    completed = [
        r for r in results
        if not r.truncated
    ]

    total = len(completed)

    truncated = len(results) - total

    print("\n" + "=" * 50)
    print("BASELINE BENCHMARK")
    print("=" * 50)

    print("Total matches:", len(results))
    print("Completed matches:", total)
    print("Truncated matches:", truncated)

    if total == 0:
        print("No completed matches to analyze")
        return

    team0_wins = sum(
        r.winner == 0
        for r in completed
    )

    team1_wins = sum(
        r.winner == 1
        for r in completed
    )

    print("\n--- Win rates ---")

    print(
        f"Team 0: {team0_wins} wins "
        f"({team0_wins / total * 100:.2f}%)"
    )

    print(
        f"Team 1: {team1_wins} wins "
        f"({team1_wins / total * 100:.2f}%)"
    )

    print("\n--- Average statistics ---")

    print(
        f"Team 0 score: "
        f"{mean(r.team0_score for r in completed):.2f}"
    )

    print(
        f"Team 1 score: "
        f"{mean(r.team1_score for r in completed):.2f}"
    )

    print(
        f"Rounds per match: "
        f"{mean(r.rounds for r in completed):.2f}"
    )

    print(
        f"Moves per match: "
        f"{mean(r.total_moves for r in completed):.2f}"
    )

    print(
        f"Team 0 Chkobbas: "
        f"{mean(r.team0_chkobbas for r in completed):.2f}"
    )

    print(
        f"Team 1 Chkobbas: "
        f"{mean(r.team1_chkobbas for r in completed):.2f}"
    )

    print("\n--- Score difference ---")

    print(
        f"Average Team 0 - Team 1: "
        f"{mean(r.team0_score - r.team1_score for r in completed):.2f}"
    )

    print(
        f"Average absolute difference: "
        f"{mean(abs(r.team0_score - r.team1_score) for r in completed):.2f}"
    )


def save_results(
    results: list[MatchResult],
    filename: str = "results/random_baseline.csv"
):

    if not results:
        raise ValueError("No results to save")

    path = Path(filename)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    rows = [
        asdict(result)
        for result in results
    ]

    with path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"\nResults saved to: {path}")


if __name__ == "__main__":

    results = run_benchmark(
        num_matches=1000,
        base_seed=42
    )

    analyze_results(results)

    save_results(results)
