from abdullah_unknown_world import OracleClient, OracleError
from abdullah_unknown_world.config import load_config

config = load_config("config.yaml")

try:
    with OracleClient(
        config.base_url,
        config.team_id,
        config.api_key,
        timeout=180.0
    ) as oracle:

        oracle.episode_id = "episode-aiinnovators-8664a633d1c677cd"

        print("Checking current Oracle status...")
        print(oracle.status())

        print("\nChecking resource usage...")
        print(oracle.resources())

except OracleError as error:
    print("Oracle error:", error)