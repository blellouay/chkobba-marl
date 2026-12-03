
from game.game_engine import GameEngine

from agents.observation import Observation
from agents.heuristic_agent import HeuristicAgent


engine = GameEngine(seed=42)

engine.start_match()

agent = HeuristicAgent(
    agent_id=0,
    seed=42
)

observation = Observation.from_engine(
    engine
)

engine.render(show_hands=True)

print("\n--- Action evaluation ---")

for action in observation.legal_actions:

    score = agent.evaluate_action(
        observation,
        action
    )

    danger = agent._estimate_danger(
        observation,
        action
    )

    print(f"\nAction: {action}")

    print(f"Score: {score:.3f}")

    print(f"Danger: {danger:.2%}")

best_action = agent.select_action(
    observation
)

print("\nSelected action:", best_action)


