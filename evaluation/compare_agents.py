
import csv
import random
import time

from pathlib import Path
from statistics import mean
from dataclasses import dataclass, asdict

from agents.random_agent import RandomAgent

from agents.heuristic_agent import (
    HeuristicAgent,
    HeuristicWeights
)

from evaluation.simulator import Simulator


@dataclass
class ComparisonResult:

    seed: int

    heuristic_team: int

    winner: int | None

    heuristic_won: bool

    heuristic_score: int

    random_score: int

    heuristic_chkobbas: int

    random_chkobbas: int

    rounds: int

    total_moves: int

    truncated: bool


def compare_agents(
    num_matches: int = 1000,
    base_seed: int = 42,
    weights: HeuristicWeights | None = None
) -> list[ComparisonResult]:

    if num_matches <= 0 or num_matches % 2 != 0:

        raise ValueError(
            "Number of matches must be positive and even"
        )

    rng = random.Random(base_seed)

    simulator = Simulator(
        target_score=21
    )

    results = []

    start_time = time.perf_counter()

    for _ in range(num_matches // 2):

        match_seed = rng.getrandbits(64)

        agent_seeds = [
            rng.getrandbits(64)
            for _ in range(4)
        ]

        for heuristic_team in [0, 1]:

            agents = []

            for agent_id in range(4):

                team_id = agent_id % 2

                if team_id == heuristic_team:

                    agent = HeuristicAgent(
                        agent_id=agent_id,
                        seed=agent_seeds[agent_id],
                        weights=weights
                    )

                else:

                    agent = RandomAgent(
                        agent_id=agent_id,
                        seed=agent_seeds[agent_id]
                    )

                agents.append(agent)

            result = simulator.play_match(
                agents,
                seed=match_seed
            )

            scores = [
                result.team0_score,
                result.team1_score
            ]

            chkobbas = [
                result.team0_chkobbas,
                result.team1_chkobbas
            ]

            random_team = 1 - heuristic_team

            comparison = ComparisonResult(
                seed=match_seed,

                heuristic_team=heuristic_team,

                winner=result.winner,

                heuristic_won=(
                    result.winner == heuristic_team
                ),

                heuristic_score=scores[
                    heuristic_team
                ],

                random_score=scores[
                    random_team
                ],

                heuristic_chkobbas=chkobbas[
                    heuristic_team
                ],

                random_chkobbas=chkobbas[
                    random_team
                ],

                rounds=result.rounds,

                total_moves=result.total_moves,

                truncated=result.truncated
            )

            results.append(comparison)

            if len(results) % 100 == 0:

                print(
                    f"Completed "
                    f"{len(results)}/{num_matches} matches"
                )

    elapsed = time.perf_counter() - start_time

    print(f"\nExecution time: {elapsed:.2f}s")

    print(
        f"Matches per second: "
        f"{num_matches / elapsed:.2f}"
    )

    return results

def analyze_comparison(
    results: list[ComparisonResult]
):

    completed = [
        r for r in results
        if not r.truncated
    ]

    total = len(completed)

    print("\n" + "=" * 50)

    print("HEURISTIC VS RANDOM BENCHMARK")

    print("=" * 50)

    print("Total matches:", len(results))

    print("Completed matches:", total)

    print("Truncated matches:", len(results) - total)

    if total == 0:

        print("No completed matches")

        return

    heuristic_wins = sum(
        r.heuristic_won
        for r in completed
    )

    random_wins = total - heuristic_wins

    print("\n--- Win rates ---")

    print(
        f"Heuristic: {heuristic_wins} wins "
        f"({heuristic_wins / total:.2%})"
    )

    print(
        f"Random: {random_wins} wins "
        f"({random_wins / total:.2%})"
    )

    print("\n--- Average match scores ---")

    print(
        f"Heuristic: "
        f"{mean(r.heuristic_score for r in completed):.2f}"
    )

    print(
        f"Random: "
        f"{mean(r.random_score for r in completed):.2f}"
    )

    print(
        f"Average score difference: "
        f"{mean(r.heuristic_score - r.random_score for r in completed):.2f}"
    )

    print("\n--- Average Chkobbas per round ---")

    total_rounds = sum(
        r.rounds for r in completed
    )

    print(
        f"Heuristic: "
        f"{sum(r.heuristic_chkobbas for r in completed) / total_rounds:.3f}"
    )

    print(
        f"Random: "
        f"{sum(r.random_chkobbas for r in completed) / total_rounds:.3f}"
    )

    print("\n--- Match duration ---")

    print(
        f"Average rounds: "
        f"{mean(r.rounds for r in completed):.2f}"
    )

    print(
        f"Average moves: "
        f"{mean(r.total_moves for r in completed):.2f}"
    )

    print("\n--- Position analysis ---")

    for team in [0, 1]:

        subset = [
            r for r in completed
            if r.heuristic_team == team
        ]

        if subset:

            win_rate = (
                sum(r.heuristic_won for r in subset)
                / len(subset)
            )

            print(
                f"Heuristic as Team {team}: "
                f"{win_rate:.2%}"
            )

def save_comparison(
    results: list[ComparisonResult],
    filename: str = "results/heuristic_vs_random.csv"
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

    results = compare_agents(
        num_matches=1000,
        base_seed=42
    )

    analyze_comparison(results)

    save_comparison(results)
