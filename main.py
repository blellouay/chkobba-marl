
from agents.random_agent import RandomAgent
from evaluation.simulator import Simulator


agents = [
    RandomAgent(i, seed=100 + i)
    for i in range(4)
]

simulator = Simulator(
    target_score=21
)

result = simulator.play_match(
    agents,
    seed=42
)

print("\n--- Match results ---")

print("Winner:", result.winner)

print("Team 0 score:", result.team0_score)
print("Team 1 score:", result.team1_score)

print("Rounds:", result.rounds)
print("Total moves:", result.total_moves)

print("Team 0 Chkobbas:", result.team0_chkobbas)
print("Team 1 Chkobbas:", result.team1_chkobbas)

print("Truncated:", result.truncated)


