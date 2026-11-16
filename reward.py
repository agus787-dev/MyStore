"""Reward v1: daily profit, divided by an assumed 100,000 KRW per point.

Profit is the user's success metric. Scaling changes its size for training,
not the accounting or which profit is better. No extra loss, reputation,
disposal or ending-stock penalty is added.
"""
REWARD_VERSION = "v1"
REWARD_SCALE_KRW = 100_000  # User-confirmed training assumption.


def calculate_reward(profit_krw):
    return float(profit_krw / REWARD_SCALE_KRW)
