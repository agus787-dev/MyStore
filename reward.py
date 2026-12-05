"""V2 deducts reward points for orders the store cannot fill.

The penalty encourages enough chicken to serve customers. The simulator still
reports the same profit in won. V1 gives points for profit alone.
"""

from gymnasium import Wrapper

REWARD_VERSION = "v1"
REWARD_SCALE_KRW = 100_000  # User-confirmed training assumption.
LOST_ORDER_PENALTY_BY_VERSION = {"v1": 0.0, "v2": 0.01}  # Confirmed points per lost order.
V2_REWARD_SCHEME = "lost_orders"
REWARD_TERMS = ("profit_points", "lost_order_penalty_points")


def reward_terms(profit_krw, lost_orders, version):
    return {
        REWARD_TERMS[0]: profit_krw / REWARD_SCALE_KRW,
        REWARD_TERMS[1]: -LOST_ORDER_PENALTY_BY_VERSION[version] * lost_orders,
    }


def calculate_reward(profit_krw, waste_kg=0.0, version=REWARD_VERSION, *, lost_orders=None):
    # Keep the existing StoreEnv call with waste_kg valid for v1.
    if lost_orders is None and version != REWARD_VERSION:
        raise ValueError("V2 needs the lost-order count from RewardByTerm.")
    return sum(reward_terms(profit_krw, lost_orders or 0, version).values())


class RewardByTerm(Wrapper):
    def __init__(self, env, version):
        super().__init__(env)
        self.version = version

    def step(self, action):
        observation, _, terminated, truncated, info = self.env.step(action)
        terms = reward_terms(info["profit"], info["lost_orders"], self.version)
        return observation, sum(terms.values()), terminated, truncated, {**info, **terms}
