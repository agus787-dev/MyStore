"""Evaluate fixed rules or the trained v1 policy on the same dated episodes."""
import argparse
import csv
import json
import shutil
from collections import Counter
from statistics import mean

import numpy as np

from config import ROOT, EVALUATION_STARTS, SEED, OPEN_HOUR, CLOSE_HOUR
from env import StoreEnv, ACTIONS_KG, PORTION_KG, FLOAT_TOLERANCE
from reward import REWARD_SCALE_KRW
from run_history import begin_run, finish_run

RULES = ("do_nothing", "maximum", "random", "stock_aware")


def choose_action(rule, env, rng, observation, model=None):
    if rule == "do_nothing":
        return 0
    if rule == "maximum":
        return len(ACTIONS_KG) - 1
    if rule == "random":
        return int(rng.integers(len(ACTIONS_KG)))
    if rule == "ppo_v1":
        action, _ = model.predict(observation, deterministic=True)
        return int(action)
    needed = float(env.expected_contributions().sum()) * PORTION_KG - env.carry
    return next((index for index, kg in enumerate(ACTIONS_KG)
                 if kg + FLOAT_TOLERANCE >= needed), len(ACTIONS_KG) - 1)


def episode_metrics(days):
    return {"profit": sum(row["profit"] for row in days),
            "waste_kg": sum(row["waste_kg"] for row in days),
            "lost_orders": sum(row["lost_orders"] for row in days),
            "final_reputation": days[-1]["reputation"],
            "daily_potential": mean(row["potential_customers"] for row in days),
            "daily_served": mean(row["orders_sold"] for row in days)}


def main(trained=False):
    folder = begin_run("evaluation_v1" if trained else "validation")
    log_folder = ROOT / "results/logs"
    log_folder.mkdir(exist_ok=True)
    public = ROOT / "public/data"
    public.mkdir(parents=True, exist_ok=True)
    with (ROOT / "data/weather_source.csv").open() as stream:
        weather = {row["date"]: row for row in csv.DictReader(stream)}
    with (ROOT / "data/personas.csv").open(encoding="utf-8-sig") as stream:
        personas = [{field: row[field] for field in ("uuid", "sex", "age", "occupation", "family_type")}
                    for row in csv.DictReader(stream)]
    (public / "personas.json").write_text(json.dumps(personas, ensure_ascii=False))
    model = None
    if trained:
        from stable_baselines3 import PPO
        model = PPO.load(ROOT / "results/models/v1", device="cpu")
    rules = (*RULES, "ppo_v1") if trained else RULES
    records, summaries = [], []
    for rule in rules:
        episodes, all_days = [], []
        for start in EVALUATION_STARTS:
            env, rng = StoreEnv(), np.random.default_rng(SEED)
            observation, _ = env.reset(seed=SEED, options={"start_date": start})
            days, done = [], False
            while not done:
                action = choose_action(rule, env, rng, observation, model)
                observation, reward, done, _, info = env.step(action)
                info["reward"] = reward
                source = weather[info["date"]]
                info["temperature_max_c"] = float(source["temperature_2m_max"])
                info["temperature_min_c"] = float(source["temperature_2m_min"])
                days.append(info)
            episodes.append({"start": start, "seed": SEED, "days": days, "metrics": episode_metrics(days)})
            all_days.extend(days)
        metrics = {key: mean(episode["metrics"][key] for episode in episodes) for key in episodes[0]["metrics"]}
        metrics.update({"rule": rule, "actions": dict(sorted(Counter(row["prepared_kg"] for row in all_days).items()))})
        summaries.append(metrics)
        records.append({"name": rule, "episodes": episodes})
        with (log_folder / f"{rule}.csv").open("w", newline="", encoding="utf-8") as stream:
            fields = ["date", "target", "state", "action", "reaction", "profit", "reward", "prepared_kg",
                      "orders_sold", "potential_customers", "lost_orders", "waste_kg", "reputation"]
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            for row in all_days:
                output = {field: row[field] for field in fields if field in row}
                output["state"] = json.dumps(row["state"])
                output["reaction"] = json.dumps({key: row[key] for key in ("orders_sold", "lost_orders", "waste_kg", "reputation")})
                writer.writerow(output)
    header = "| Rule | Mean episode profit KRW | Waste kg | Lost orders | Final reputation | Daily potential | Daily served | Actions (kg: count) |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |\n"
    table = header + "\n".join(f"| {row['rule']} | {row['profit']:,.0f} | {row['waste_kg']:.2f} | {row['lost_orders']:.1f} | {row['final_reputation']:.1f} | {row['daily_potential']:.2f} | {row['daily_served']:.2f} | {row['actions']} |" for row in summaries)
    maximum = next(row for row in summaries if row["rule"] == "maximum")
    best = max(summaries, key=lambda row: row["profit"])
    passed = best["profit"] > maximum["profit"]
    notes = ("PASS: maximum preparation every day is not best." if passed else
             "FAIL: maximum preparation every day is best among the tested rules. Do not alter confirmed assumptions without user choice.")
    text = ("# Evaluation v1\n\n" if trained else "# Environment validation\n\n") + "Same four non-overlapping 2025 episodes; fixed seed from config.py. Values are means across episodes; action counts cover all episodes.\n\n" + table + "\n\n" + notes + "\n\nHistorical weather is reanalysis used as a perfect forecast. University vacations and all business behavior are simulation assumptions. Personas cover workers only; normalized traits describe demand composition and do not change total demand. Different reputation paths can change potential demand under the same external conditions.\n"
    filename = "summary_v1.md" if trained else "validation.md"
    (ROOT / "results" / filename).write_text(text)
    payload = {"store": "Lavash House", "open_hour": OPEN_HOUR, "close_hour": CLOSE_HOUR,
               "reward_scale_krw": REWARD_SCALE_KRW, "records": records,
               "visual_note": "Within-day movement and stock progression are illustrative; only daily totals are simulated."}
    (public / "replay.json").write_text(json.dumps(payload, ensure_ascii=False))
    (folder / "logs").mkdir()
    for rule in rules:
        shutil.copy2(log_folder / f"{rule}.csv", folder / "logs" / f"{rule}.csv")
    shutil.copy2(ROOT / "results" / filename, folder / filename)
    shutil.copy2(public / "replay.json", folder / "replay.json")
    finish_run(folder, "evaluation_v1" if trained else "validation", best["profit"], notes)
    print(text)
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trained", action="store_true")
    main(parser.parse_args().trained)
