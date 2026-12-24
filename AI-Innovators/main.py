import argparse
import time
import math

from abdullah_unknown_world import (
    Action,
    DemoOracle,
    OracleClient,
    OracleError,
)
from abdullah_unknown_world.config import load_config
from agents.explorer import choose_position


OFFICIAL_EPISODE_ID = "episode-aiinnovators-8664a633d1c677cd"


def make_discovery_estimate(observation, readings):
    """
    Create a candidate estimate using the strongest sensor reading.
    This is an estimate, not an actual beacon coordinate.
    """
    if not readings:
        return None

    reading = max(
        readings,
        key=lambda item: (
            item.signal_strength,
            item.confidence,
        ),
    )

    distance = 5.0
    position = observation.own_position
    direction = reading.estimated_direction
    bounds = observation.world_dimensions

    estimate = tuple(
        position[i] + direction[i] * distance
        for i in range(3)
    )

    if not all(math.isfinite(value) for value in estimate):
        return None

    if any(
        value < 0 or value > bounds[i]
        for i, value in enumerate(estimate)
    ):
        return None

    return estimate


def run_demo(steps, no_browser):
    with DemoOracle(max_steps=steps) as oracle:
        episode = oracle.reset()

        viewer_url = oracle.start_viewer(
            open_browser=not no_browser
        )

        print("LOCAL PRACTICE MODE")
        print("Episode:", episode["episode_id"])
        print("Viewer:", viewer_url)

        agents = oracle.register_agents(3)
        agent_ids = [agent.agent_id for agent in agents]

        observations = {
            item.agent_id: item
            for item in oracle.step(
                observe_agent_ids=agent_ids
            ).observations
        }

        for step in range(steps):
            actions = []

            for agent in agents:
                observation = observations.get(agent.agent_id)

                if observation is None or observation.agent_destroyed:
                    continue

                actions.append(
                    Action(
                        agent.agent_id,
                        choose_position(observation),
                        observation.timestamp + 1,
                    )
                )

            if not actions:
                break

            result = oracle.step(
                actions,
                observe_agent_ids=[
                    action.agent_id for action in actions
                ],
            )
            
            observations.update(
                (item.agent_id, item)
                for item in result.observations
            )

            status = oracle.status()

            print(
                f"Step {step + 1} | "
                f"Active: {status['active_agents']} | "
                f"Destroyed: {status['destroyed_agents']} | "
                f"Visited: {status['visited_cells']}"
            )

            if not no_browser:
                time.sleep(0.3)

        print("Practice summary:", oracle.finish())

        if not no_browser:
            oracle.wait_for_viewer_close()


def run_oracle(steps):
    config = load_config("config.yaml")

    if not all((
        config.base_url,
        config.team_id,
        config.api_key,
    )):
        raise ValueError("Oracle configuration is incomplete.")

    with OracleClient(
        config.base_url,
        config.team_id,
        config.api_key,
        timeout=180.0,
    ) as oracle:

        # Continue the existing official episode.
        # Do not reset or manually finish the campaign.
        oracle.episode_id = OFFICIAL_EPISODE_ID

        with open("agent_ids.txt", "r") as file:
            agent_ids = [
                line.strip()
                for line in file
                if line.strip()
            ]

        if len(agent_ids) != 3:
            raise ValueError("Expected 3 saved agent IDs.")

        status = oracle.status()

        print("\nOFFICIAL ORACLE EXPLORATION")
        print("Episode:", OFFICIAL_EPISODE_ID)
        print("Saved agents:", agent_ids)
        print("Initial status:", status)

        if status["episode_done"]:
            print("Episode is already completed.")
            return

        if status["registered_agents"] < len(agent_ids):
            raise RuntimeError("Agent registration mismatch.")

        if status["registered_agents"] > len(agent_ids):
            print("Using the 3 saved agents only.")

        observations = {
            item.agent_id: item
            for item in oracle.step(
                observe_agent_ids=agent_ids
            ).observations
        }

        for step_number in range(steps):
            actions = []

            for agent_id in agent_ids:
                observation = observations.get(agent_id)

                if observation is None or observation.agent_destroyed:
                    continue

                if step_number % 2 == 0:
                    scan = oracle.scan_result(agent_id)

                    if scan.agent_destroyed:
                        continue

                    # Report a candidate estimate from the strongest
                    # available sensor reading.
                    estimate = make_discovery_estimate(
                        observation,
                        scan.readings,
                    )

                    if estimate is not None:
                        oracle.report_discovery(
                            agent_id,
                            estimate,
                        )
                        print(
                            f"Agent {agent_id}: "
                            f"candidate estimate submitted: {estimate}"
                        )

                    payload = {
                        "timestamp": observation.timestamp,
                        "position": list(observation.own_position),
                        "sensor_readings": [
                            {
                                "signal_strength": r.signal_strength,
                                "estimated_direction": list(
                                    r.estimated_direction
                                ),
                                "confidence": r.confidence,
                            }
                            for r in scan.readings
                        ],
                        "threat_signals": [
                            {
                                "signal_strength": t.signal_strength,
                                "estimated_direction": list(
                                    t.estimated_direction
                                ),
                                "confidence": t.confidence,
                            }
                            for t in scan.threat_signals
                        ],
                    }

                    oracle.communicate(
                        sender_id=agent_id,
                        payload=payload,
                    )

                new_position = choose_position(observation)

                actions.append(
                    Action(
                        agent_id,
                        new_position,
                        observation.timestamp + 1,
                    )
                )

            if not actions:
                print("No active saved agents remaining.")
                break

            result = oracle.step(
                actions,
                observe_agent_ids=[
                    action.agent_id for action in actions
                ],
            )

            observations.update(
                (item.agent_id, item)
                for item in result.observations
            )

            status = oracle.status()

            print(
                f"Step {step_number + 1:02d} | "
                f"Active: {status['active_agents']} | "
                f"Destroyed: {status['destroyed_agents']} | "
                f"Discovered: {status['discovered_count']}/"
                f"{status['total_beacons']} | "
                f"Visited: {status['visited_cells']} | "
                f"Messages: {status['communication_messages']}"
            )

            if status["episode_done"]:
                print("Episode completed.")
                break

        print("\n========== FINAL RESULTS ==========")
        print("Oracle status:", oracle.status())
        print("Resource usage:", oracle.resources())
        print("Exploration run completed.")
        print("Campaign was not manually finished.")


def main():
    parser = argparse.ArgumentParser(
        description="The Unknown World Multi-Agent Exploration"
    )

    parser.add_argument(
        "--mode",
        choices=["demo", "oracle"],
        default="demo",
    )

    parser.add_argument(
        "--steps",
        type=int,
        default=30,
    )

    parser.add_argument(
        "--no-browser",
        action="store_true",
    )

    args = parser.parse_args()

    try:
        if args.steps < 1:
            raise ValueError("Steps must be at least 1.")

        if args.mode == "demo":
            run_demo(args.steps, args.no_browser)
        else:
            run_oracle(args.steps)

    except (
        OracleError,
        ValueError,
        OSError,
        RuntimeError,
    ) as error:
        print("Error:", error)


if __name__ == "__main__":
    main()