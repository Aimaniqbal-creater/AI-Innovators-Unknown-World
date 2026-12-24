# The Unknown World
## Autonomous Multi-Agent Exploration System

### 1. Project Overview

The Unknown World is an autonomous multi-agent exploration project designed to explore unknown and dynamic 3D environments.

Multiple intelligent agents work together to explore the environment, detect obstacles, analyze sensor signals, avoid threats, and search for hidden objects.

The main objective is to maximize exploration while minimizing time, resource consumption, and agent losses.

### 2. Project Objectives

- Explore unknown 3D environments.
- Use multiple autonomous agents.
- Detect and avoid obstacles.
- Analyze sensor readings and threat signals.
- Coordinate agents through communication.
- Search for hidden objects.
- Improve exploration efficiency and safety.

### 3. Technologies Used

- Python
- Unknown World SDK
- Oracle API
- Multi-Agent Systems
- Autonomous Navigation
- Sensor-Based Exploration
- 3D Simulation

### 4. Project Structure

```text
AI-Innovators/
│
├── agents/
│   └── explorer.py
│
├── main.py
├── main_backup.py
├── config.yaml
├── requirements.txt
└── README.md
```

### 5. Installation

Install Python and open the project folder in VS Code.

Install the required SDK:

```bash
pip install abdullah-unknown-world
```

Install project dependencies:

```bash
pip install -r requirements.txt
```

### 6. Running the Local Simulation

Run the following command:

```bash
python main.py --steps 30
```

The local simulation provides a 3D practice environment with moving agents, obstacles, beacons, and defenders.

No Oracle credentials are required for local practice.

### 7. Official Oracle Integration

For the official campaign:

1. Open `config.yaml`.
2. Enter the Oracle URL, team ID, and API key provided by the instructor.
3. Keep credentials private.
4. Run:

```bash
python main.py --mode oracle --steps 30
```

The Oracle integration uses sensor scanning, agent communication, movement actions, and resource statistics.

### 8. Exploration Algorithm

The exploration system uses:

- Position tracking.
- Sensor signal analysis.
- Threat signal analysis.
- Preferred movement directions.
- Obstacle-aware movement selection.
- Exploration scoring.

These techniques help agents make autonomous movement decisions.

### 9. Testing and Evaluation

The project can be evaluated using:

- Hidden-object discovery success.
- Exploration time.
- Agent survival.
- Environment coverage.
- Resource consumption.
- Communication activity.

Local simulation results should be distinguished from official Oracle campaign results.

### 10. Expected Outcomes

The expected outcome is a multi-agent system capable of exploring unknown environments, making autonomous decisions, sharing information, and improving exploration performance.

### 11. Team Information

**Project:** The Unknown World

**Team:** AI Innovators

**Language:** Python

**Project Type:** Artificial Intelligence and Autonomous Multi-Agent Systems

### 12. Conclusion

This project demonstrates the use of artificial intelligence, autonomous agents, sensor-based exploration, and multi-agent coordination to solve exploration problems in unknown 3D environments.