"""Lavash House daily preparation environment; see project_spec.md.

All behavioral numbers below are user-confirmed simulation assumptions.
The weather input is historical reanalysis treated as a perfect forecast.
"""
import csv
import math
from datetime import date, timedelta

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from config import ROOT, EPISODE_DAYS, TRAIN_START, TRAIN_END, RAIN_MM, VACATION_MONTHS
from reward import REWARD_VERSION, calculate_reward

# Section 2 assumption block. Episode/date settings live only in config.py.
ACTIONS_KG = (0, 5, 10, 15)  # Morning preparation.
INITIAL_STOCK_KG = 0.0  # Starting stock.
PORTION_KG = 0.12  # Serving customers.
PRICE_KRW = 8000  # Revenue per order.
OTHER_COST_KRW = 2240  # Derived non-chicken cost per sold order.
CHICKEN_COST_KRW = 8000  # Charge once per newly prepared kg.
BASE_DEMAND = 90  # Baseline expected total before modifiers.
INITIAL_REPUTATION, MAX_REPUTATION = 70, 100  # Starting reputation and bounds.
REPUTATION_LOSS, REPUTATION_GAIN = 8, 1
REPUTATION_THRESHOLD, REPUTATION_FACTOR = 50, 0.85
WEEKEND_FACTOR, RAIN_FACTOR, VACATION_FACTOR, HOLIDAY_FACTOR = 1.2, 0.9, 0.7, 0.8
DEMAND_LOW, DEMAND_HIGH = 0.8, 1.2  # Uniform whole-count boundaries.
MAX_CARRY_KG = max(ACTIONS_KG)  # Derived age-1 carryover upper bound.
WEEKDAY_MAX = 6  # Calendar encoding, not an assumption.
FLOAT_TOLERANCE = 1e-9  # Arithmetic tolerance, not a behavioral assumption.


class StoreEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, reward_version=REWARD_VERSION):
        super().__init__()
        self.reward_version = reward_version
        with (ROOT / "data/external_factors.csv").open() as stream:
            self.external = {row["date"]: row for row in csv.DictReader(stream)}
        with (ROOT / "data/customer_traits.csv").open(encoding="utf-8-sig") as stream:
            self.weights = np.array([float(row["visit_tendency"]) for row in csv.DictReader(stream)])
        self.action_space = spaces.Discrete(len(ACTIONS_KG))
        self.observation_space = spaces.Box(0.0, 1.0, shape=(7,), dtype=np.float32)

    def factors(self):
        row = self.external[str(self.day)]
        return {"weekday": self.day.weekday(), "rain": float(row["precipitation_mm"]) >= RAIN_MM,
                "vacation": self.day.month in VACATION_MONTHS,
                "holiday": bool(int(row["is_holiday"])), "weekend": bool(int(row["is_weekend"]))}

    def expected_contributions(self):
        factors = self.factors()
        modifier = ((WEEKEND_FACTOR if factors["weekend"] else 1.0)
                    * (RAIN_FACTOR if factors["rain"] else 1.0)
                    * (VACATION_FACTOR if factors["vacation"] else 1.0)
                    * (HOLIDAY_FACTOR if factors["holiday"] else 1.0)
                    * (REPUTATION_FACTOR if self.reputation <= REPUTATION_THRESHOLD else 1.0))
        return BASE_DEMAND / len(self.weights) * self.weights * modifier

    def _observation(self):
        if self.elapsed == EPISODE_DAYS:
            return np.zeros(self.observation_space.shape, dtype=np.float32)
        factors = self.factors()
        return np.array([self.carry / MAX_CARRY_KG, self.reputation / MAX_REPUTATION,
                         factors["weekday"] / WEEKDAY_MAX, factors["rain"], factors["vacation"],
                         factors["holiday"], (EPISODE_DAYS - self.elapsed) / EPISODE_DAYS], dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        earliest = date.fromisoformat(TRAIN_START)
        latest = date.fromisoformat(TRAIN_END) - timedelta(days=EPISODE_DAYS - 1)
        if options and "start_date" in options:
            self.day = date.fromisoformat(options["start_date"])
        else:
            self.day = earliest + timedelta(days=int(self.np_random.integers((latest - earliest).days + 1)))
        last = self.day + timedelta(days=EPISODE_DAYS - 1)
        if str(self.day) not in self.external or str(last) not in self.external:
            raise ValueError("Episode dates are outside the available external data.")
        self.elapsed = 0
        self.carry = INITIAL_STOCK_KG
        self.discard_next = INITIAL_STOCK_KG
        self.reputation = INITIAL_REPUTATION
        return self._observation(), {}

    def step(self, action):
        if self.elapsed >= EPISODE_DAYS:
            raise RuntimeError("Reset before stepping a finished episode.")
        if not self.action_space.contains(action):
            raise ValueError("Action must be an index from the discrete action space.")
        state = self._observation().tolist()
        factors = self.factors()
        waste = self.discard_next  # Age-2 remainder discarded before preparation.
        old = self.carry  # All usable carryover is age 1.
        prepared = ACTIONS_KG[int(action)]
        contributions = self.expected_contributions()
        expected = float(contributions.sum())
        lower = math.ceil(DEMAND_LOW * expected - FLOAT_TOLERANCE)
        upper = math.floor(DEMAND_HIGH * expected + FLOAT_TOLERANCE)
        potential = int(self.np_random.integers(lower, upper + 1))
        capacity = math.floor((old + prepared + FLOAT_TOLERANCE) / PORTION_KG)
        sold = min(potential, capacity)
        consumed = sold * PORTION_KG
        used_old = min(old, consumed)
        old_left = max(0.0, old - used_old)
        fresh_left = max(0.0, prepared - (consumed - used_old))
        lost = potential - sold
        profit = (PRICE_KRW - OTHER_COST_KRW) * sold - CHICKEN_COST_KRW * prepared
        self.reputation = (max(0, self.reputation - REPUTATION_LOSS) if lost
                           else min(MAX_REPUTATION, self.reputation + REPUTATION_GAIN))
        self.carry, self.discard_next = fresh_left, old_left
        info = {"date": str(self.day), "target": "whole_store", "state": state,
                "action": int(action), "prepared_kg": prepared, "old_kg": old,
                "potential_customers": potential, "expected_customers": expected,
                "orders_sold": sold, "lost_orders": lost, "waste_kg": waste,
                "ending_stock_kg": old_left + fresh_left, "carryover_kg": fresh_left,
                "reputation": self.reputation, "profit": profit, **factors}
        self.elapsed += 1
        self.day += timedelta(days=1)
        terminated = self.elapsed == EPISODE_DAYS
        reward = calculate_reward(profit, waste, self.reward_version)
        return self._observation(), reward, terminated, False, info
