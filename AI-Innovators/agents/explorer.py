visited_positions = {}
agent_history = {}
last_directions = {}

AGENT_DIRECTIONS = {
    "agent_000": (1, 0, 0),
    "agent_001": (0, 0, 1),
    "agent_002": (0, 1, 0),
}

DIRECTIONS = [
    (1, 0, 0),
    (-1, 0, 0),
    (0, 0, 1),
    (0, 0, -1),
    (0, 1, 0),
    (0, -1, 0),
]


def normalize(vector):
    length = sum(v * v for v in vector) ** 0.5

    if length == 0:
        return (0.0, 0.0, 0.0)

    return tuple(v / length for v in vector)


def position_key(position):
    return tuple(round(v, 1) for v in position)


def path_blocked(start, end, obstacles):
    for step in range(1, 11):
        ratio = step / 10

        point = tuple(
            start[i] + (end[i] - start[i]) * ratio
            for i in range(3)
        )

        for obstacle in obstacles:
            center = obstacle["center"]
            size = obstacle["size"]

            inside = all(
                abs(point[i] - center[i]) <= size[i] / 2
                for i in range(3)
            )

            if inside:
                return True

    return False


def calculate_threat_risk(direction, threats):
    risk = 0.0

    for threat in threats:
        threat_direction = normalize(
            threat.estimated_direction
        )

        alignment = sum(
            direction[i] * threat_direction[i]
            for i in range(3)
        )

        if alignment > 0:
            risk += (
                alignment
                * max(0.0, threat.signal_strength)
                * max(0.0, threat.confidence)
            )

    return risk


def choose_position(observation, step_size=5.0):
    agent_id = observation.agent_id

    x, y, z = observation.own_position
    current = (x, y, z)
    dimensions = observation.world_dimensions

    memory = visited_positions.setdefault(agent_id, {})
    history = agent_history.setdefault(agent_id, [])

    current_key = position_key(current)

    # Record the current location.
    memory[current_key] = memory.get(current_key, 0) + 1

    if not history or history[-1] != current_key:
        history.append(current_key)

    # Keep recent history limited.
    history[:] = history[-12:]

    preferred = AGENT_DIRECTIONS.get(
        agent_id,
        (1, 0, 0)
    )

    # Combine sensor readings.
    sensor_vector = [0.0, 0.0, 0.0]

    for reading in observation.sensor_readings:
        weight = (
            max(0.0, reading.signal_strength)
            * max(0.0, reading.confidence)
        )

        direction = normalize(
            reading.estimated_direction
        )

        for i in range(3):
            sensor_vector[i] += direction[i] * weight

    sensor_vector = normalize(sensor_vector)

    candidates = []

    # Try normal movement first, then smaller movements
    # if the normal movement is unavailable.
    movement_sizes = [
        step_size,
        step_size * 0.6,
        step_size * 0.3,
    ]

    for distance in movement_sizes:
        for index, direction in enumerate(DIRECTIONS):

            candidate = tuple(
                current[i] + direction[i] * distance
                for i in range(3)
            )

            # Validate world boundaries.
            if any(
                candidate[i] < 0
                or candidate[i] > dimensions[i]
                for i in range(3)
            ):
                continue

            # Avoid obstacles along the path.
            if path_blocked(
                current,
                candidate,
                observation.nearby_obstacles,
            ):
                continue

            key = position_key(candidate)

            # Individual and shared exploration memory.
            own_visits = memory.get(key, 0)

            other_visits = sum(
                other_memory.get(key, 0)
                for other_id, other_memory in visited_positions.items()
                if other_id != agent_id
            )

            recent_penalty = (
                1.0 if key in history else 0.0
            )

            # Reward unexplored locations.
            novelty_score = (
                12.0 / (1 + own_visits + other_visits)
            )

            # Sensor guidance.
            sensor_score = sum(
                direction[i] * sensor_vector[i]
                for i in range(3)
            )

            # Agent-specific exploration direction.
            coordination_score = sum(
                direction[i] * preferred[i]
                for i in range(3)
            )

            # Avoid moving immediately backwards.
            previous = last_directions.get(agent_id)
            reverse_penalty = 0.0

            if previous is not None:
                reverse_alignment = sum(
                    direction[i] * previous[i]
                    for i in range(3)
                )

                if reverse_alignment < -0.9:
                    reverse_penalty = 2.0

            # Threat avoidance.
            risk = calculate_threat_risk(
                direction,
                observation.threat_signals,
            )

            score = (
                4.0 * novelty_score
                + 3.0 * sensor_score
                + 1.5 * coordination_score
                - 2.0 * recent_penalty
                - 2.0 * reverse_penalty
                - 10.0 * risk
            )

            # Small deterministic variation prevents
            # repeated identical choices in ties.
            tie_break = (
                (observation.timestamp + index) % 6
            ) * 0.001

            score += tie_break

            candidates.append(
                (candidate, direction, risk, score)
            )

        # Prefer the normal step size whenever a safe
        # candidate exists at that size.
        if candidates:
            break

    if not candidates:
        return current

    # First prioritize lower-risk movement.
    safest_risk = min(
        item[2] for item in candidates
    )

    safe_candidates = [
        item for item in candidates
        if item[2] <= safest_risk + 0.05
    ]

    best = max(
        safe_candidates,
        key=lambda item: item[3]
    )

    selected_position = best[0]
    selected_direction = best[1]

    last_directions[agent_id] = selected_direction

    return selected_position