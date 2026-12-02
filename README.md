# Chkobba-MARL

Multi-Agent Reinforcement Learning for the traditional Tunisian card game Chkobba (الشكبة).

## Project Overview

This project aims to develop four autonomous agents that learn to play Chkobba in a cooperative and competitive multi-agent environment. The agents are divided into two teams and must develop effective strategies to maximize their chances of winning.

## Objectives

- Implement a complete Chkobba game engine.
- Develop a partially observable multi-agent environment.
- Establish random and heuristic baseline policies.
- Train agents using Deep Reinforcement Learning.
- Explore cooperation through multi-agent self-play.
- Evaluate and compare different agent strategies.

## Technologies

- Python
- NumPy
- Gymnasium
- PettingZoo
- Matplotlib
- Pytest
- PyTorch (planned)

## Project Progress

- [x] Card and deck implementation
- [x] Player management
- [x] Legal action generation
- [x] Chkobba scoring system
- [x] Complete game engine
- [ ] Random agents and baseline evaluation
- [ ] Heuristic agents
- [ ] PettingZoo environment
- [ ] Deep Q-Network (DQN)
- [ ] Multi-agent self-play
- [ ] MAPPO
- [ ] Graphical interface

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/chkobba-marl.git
cd chkobba-marl

python -m venv .venv
pip install -r requirements.txt
```

Activate the virtual environment before installing the dependencies.

## Running Tests

```bash
python -m pytest tests/ -v
```

## Running the Game

```bash
python main.py
```

## Project Status

Currently under development.