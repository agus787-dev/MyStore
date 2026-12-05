"""Training rewards. Reported profit uses the same accounting in both versions."""
REWARD_VERSION = "v1"
REWARD_SCALE_KRW = 100_000  # User-confirmed training assumption.
WASTE_PENALTY_BY_VERSION = {"v1": 0.0, "v2": 0.04}  # Confirmed points per kg discarded.


def calculate_reward(profit_krw, waste_kg=0.0, version=REWARD_VERSION):
    return float(profit_krw / REWARD_SCALE_KRW - WASTE_PENALTY_BY_VERSION[version] * waste_kg)
