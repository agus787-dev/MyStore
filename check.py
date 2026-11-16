"""Check persona evidence, trait ranges, dates and Gymnasium compatibility."""
import csv
import hashlib
import json
import math
from datetime import date, timedelta
from statistics import mean

import numpy as np
from stable_baselines3.common.env_checker import check_env

from config import ROOT, PERSONA_COUNT, MIN_AGE, MAX_AGE, TRAIN_START, DATA_END, SEED, EPISODE_DAYS
from env import StoreEnv, ACTIONS_KG, PRICE_KRW, OTHER_COST_KRW, CHICKEN_COST_KRW, PORTION_KG
from extract_personas import eligible

FLOAT_TOLERANCE = 1e-9  # Arithmetic tolerance, not a model assumption.


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def main():
    personas = read_csv("data/personas.csv")
    traits = read_csv("data/customer_traits.csv")
    assert len(personas) == PERSONA_COUNT == len(traits)
    ids = [row["uuid"] for row in personas]
    assert len(set(ids)) == len(ids) and ids == [row["uuid"] for row in traits]
    for index, (persona, trait) in enumerate(zip(personas, traits), 1):
        assert MIN_AGE <= int(persona["age"]) <= MAX_AGE
        assert persona["province"] == "경상남" and persona["district"] == "경상남-진주시"
        assert eligible(persona) and persona["persona_en"].isascii()
        assert int(trait["number"]) == index
        for field in ("visit_tendency", "visit_tendency_original", "visit_tendency_adjusted"):
            value = float(trait[field])
            assert math.isfinite(value) and 0 <= value <= 2
        assert trait["visit_tendency"] == trait["visit_tendency_adjusted"]
        assert trait["evidence_field"] in ("persona", "professional_persona", "culinary_persona", "occupation", "family_type", "housing_type")
        assert trait["evidence"] and trait["evidence"] in persona[trait["evidence_field"]]
        assert trait["confidence"] in ("high", "medium", "low")
    assert abs(mean(float(row["visit_tendency"]) for row in traits) - 1) < FLOAT_TOLERANCE
    selection = json.loads((ROOT / "data/persona_selection.json").read_text())
    assert hashlib.sha256((ROOT / "data/personas.csv").read_bytes()).hexdigest() == selection["sha256"]
    factors = read_csv("data/external_factors.csv")
    first, last = date.fromisoformat(TRAIN_START), date.fromisoformat(DATA_END)
    assert len(factors) == (last-first).days + 1
    for index, row in enumerate(factors):
        day = first + timedelta(days=index)
        assert row["date"] == str(day) and int(row["weekday"]) == day.weekday()
        assert int(row["is_weekend"]) == int(day.weekday() >= 5)
        assert math.isfinite(float(row["precipitation_mm"])) and float(row["precipitation_mm"]) >= 0
    environment = StoreEnv()
    check_env(environment, warn=True)
    for action in range(len(ACTIONS_KG)):
        environment.reset(seed=SEED, options={"start_date": "2025-01-01"})
        previous_end = 0.0
        for step in range(EPISODE_DAYS):
            observation, reward, done, truncated, info = environment.step(action)
            assert environment.observation_space.contains(observation) and not truncated
            assert abs(previous_end + info["prepared_kg"] - info["waste_kg"]
                       - info["orders_sold"] * PORTION_KG - info["ending_stock_kg"]) < FLOAT_TOLERANCE
            assert info["profit"] == ((PRICE_KRW - OTHER_COST_KRW) * info["orders_sold"]
                                       - CHICKEN_COST_KRW * info["prepared_kg"])
            assert info["potential_customers"] == info["orders_sold"] + info["lost_orders"]
            assert done == (step == EPISODE_DAYS - 1)
            previous_end = info["ending_stock_kg"]
    left, right = StoreEnv(), StoreEnv()
    left.reset(seed=SEED, options={"start_date": "2025-01-01"})
    right.reset(seed=SEED, options={"start_date": "2025-01-01"})
    for step in range(EPISODE_DAYS):
        first_result, second_result = left.step(step % len(ACTIONS_KG)), right.step(step % len(ACTIONS_KG))
        assert first_result[4] == second_result[4]
        np.testing.assert_array_equal(first_result[0], second_result[0])
    print(f"PASS: {len(personas)} distinct personas, quoted evidence and trait ranges; mean 1; {len(factors)} consecutive dates; check_env; all-action full-episode stock conservation, profit, termination and seeded replay.")


if __name__ == "__main__":
    main()
