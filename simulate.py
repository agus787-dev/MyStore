"""Evaluate fixed rules and trained policies on the same dated episodes."""
import argparse
import csv
import json
import shutil
from collections import Counter
from statistics import mean

import numpy as np

from config import ROOT, EVALUATION_STARTS, SEED, OPEN_HOUR, CLOSE_HOUR
from env import StoreEnv, ACTIONS_KG, PORTION_KG, FLOAT_TOLERANCE
from reward import (
    LOST_ORDER_PENALTY_BY_VERSION, REWARD_SCALE_KRW, REWARD_TERMS, REWARD_VERSION,
    V2_REWARD_SCHEME, RewardByTerm,
)
from run_history import begin_run, finish_run

RULES = ("do_nothing", "maximum", "random", "stock_aware")
COMPARISON_CURVE_POINTS = 500  # Presentation export assumption: keep each web curve small.
SECONDARY_LIMITS = {  # User-confirmed simulation assumptions from project_spec.md Section 1.
    "waste_kg": ("at most", 5.0),
    "lost_orders": ("at most", 64.0),
    "final_reputation": ("at least", 66.5),
    "daily_potential": ("at least", 78.0),
    "daily_served": ("at least", 78.0),
}


def sampled_learning_curve(version):
    with (ROOT / f"results/learning_curve_{version}.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    indices = [round(index * (len(rows) - 1) / (COMPARISON_CURVE_POINTS - 1))
               for index in range(min(COMPARISON_CURVE_POINTS, len(rows)))]
    return [[int(rows[index]["training_step"]), float(rows[index]["episode_reward"]),
             float(rows[index]["episode_profit_krw"])] for index in indices]


def choose_action(rule, env, rng, observation, model=None):
    if rule == "do_nothing":
        return 0
    if rule == "maximum":
        return len(ACTIONS_KG) - 1
    if rule == "random":
        return int(rng.integers(len(ACTIONS_KG)))
    if model is not None:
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


def secondary_failures(metrics):
    failures = []
    for key, (direction, limit) in SECONDARY_LIMITS.items():
        value = metrics[key]
        failed = value > limit if direction == "at most" else value < limit
        if failed:
            failures.append((key, value, direction, limit))
    return failures


def main(trained=False, reward_version=REWARD_VERSION):
    run_type = f"evaluation_{reward_version}" if trained else "validation"
    refresh_replay = reward_version == REWARD_VERSION
    models = {}
    if trained:
        from stable_baselines3 import PPO
        model_dir = ROOT / "results/models"
        if not refresh_replay:
            candidate_path = model_dir / f"{reward_version}.zip"
            message = "Run main training v2 (menu option 3) before evaluating the lost-order reward."
            if not candidate_path.is_file():
                raise SystemExit(message)
            candidate = PPO.load(candidate_path, device="cpu")
            if getattr(candidate, "store_reward_scheme", None) != V2_REWARD_SCHEME:
                raise SystemExit(message)
        models[f"ppo_{REWARD_VERSION}"] = PPO.load(model_dir / REWARD_VERSION, device="cpu")
        if not refresh_replay:
            models[f"ppo_{reward_version}"] = candidate
    folder = begin_run(run_type)
    archived_logs = folder / "logs"
    log_folder = ROOT / "results/logs" if refresh_replay else archived_logs
    log_folder.mkdir(exist_ok=True)
    public = ROOT / "public/data"
    with (ROOT / "data/weather_source.csv").open() as stream:
        weather = {row["date"]: row for row in csv.DictReader(stream)}
    if refresh_replay:
        public.mkdir(parents=True, exist_ok=True)
        with (ROOT / "data/personas.csv").open(encoding="utf-8-sig") as stream:
            personas = [{field: row[field] for field in ("uuid", "sex", "age", "occupation", "family_type")}
                        for row in csv.DictReader(stream)]
        (public / "personas.json").write_text(json.dumps(personas, ensure_ascii=False))
    rules = (*RULES, *models)
    records, summaries = [], []
    for rule in rules:
        episodes, all_days = [], []
        policy_reward = reward_version if rule == f"ppo_{reward_version}" else REWARD_VERSION
        for start in EVALUATION_STARTS:
            env, rng = StoreEnv(), np.random.default_rng(SEED)
            if not refresh_replay:
                env = RewardByTerm(env, policy_reward)
            observation, _ = env.reset(seed=SEED, options={"start_date": start})
            days, done = [], False
            while not done:
                action = choose_action(rule, env.unwrapped, rng, observation, models.get(rule))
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
        if not refresh_replay:
            metrics.update({term: sum(row[term] for row in all_days) for term in REWARD_TERMS})
            metrics["reward"] = sum(metrics[term] for term in REWARD_TERMS)
        summaries.append(metrics)
        records.append({"name": rule, "episodes": episodes})
        with (log_folder / f"{rule}.csv").open("w", newline="", encoding="utf-8") as stream:
            fields = ["date", "target", "state", "action", "reaction", "profit", "reward", "prepared_kg",
                      "orders_sold", "potential_customers", "lost_orders", "waste_kg", "reputation"]
            if not refresh_replay:
                fields.extend(REWARD_TERMS)
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            for row in all_days:
                output = {field: row[field] for field in fields if field in row}
                output["state"] = json.dumps(row["state"])
                output["reaction"] = json.dumps({key: row[key] for key in ("orders_sold", "lost_orders", "waste_kg", "reputation")})
                writer.writerow(output)
    columns = ["Rule", "Mean episode profit KRW", "Waste kg", "Lost orders", "Final reputation",
               "Daily potential", "Daily served"]
    if not refresh_replay:
        columns.extend(("Total profit points", "Total lost-order penalty points", "Total reward points"))
    columns.append("Actions (kg: count)")
    rows = [columns, ["---"] + ["---:"] * (len(columns) - 2) + ["---"]]
    for row in summaries:
        cells = [
            row["rule"], f"{row['profit']:,.0f}", f"{row['waste_kg']:.2f}", f"{row['lost_orders']:.1f}",
            f"{row['final_reputation']:.1f}", f"{row['daily_potential']:.2f}", f"{row['daily_served']:.2f}",
        ]
        if not refresh_replay:
            cells.extend(f"{row[key]:,.4f}" for key in (*REWARD_TERMS, "reward"))
        cells.append(str(row["actions"]))
        rows.append(cells)
    table = "".join("| " + " | ".join(row) + " |\n" for row in rows)
    maximum = next(row for row in summaries if row["rule"] == "maximum")
    best = max(summaries, key=lambda row: row["profit"])
    passed = best["profit"] > maximum["profit"]
    notes = ("PASS: maximum preparation every day is not best." if passed else
             "FAIL: maximum preparation every day is best among the tested rules. Do not alter confirmed assumptions without user choice.")
    text = (f"# Evaluation {reward_version}\n\n" if trained else "# Environment validation\n\n") + "Same four non-overlapping 2025 episodes; fixed seed from config.py. Values are means across episodes; action counts cover all episodes.\n\n" + table + "\n\n" + notes + "\n\nHistorical weather is reanalysis used as a perfect forecast. University vacations and all business behavior are simulation assumptions. Personas cover workers only; normalized traits describe demand composition and do not change total demand. Different reputation paths can change potential demand under the same external conditions.\n"
    if not refresh_replay:
        text = text.replace(
            "\n\n| Rule", "\n\nReward points are summed across all evaluation days. "
            f"V1 uses profit points alone. V2 deducts {LOST_ORDER_PENALTY_BY_VERSION[reward_version]:g} "
            "points per lost order.\n\n| Rule", 1
        )
        candidate = next(row for row in summaries if row["rule"] == f"ppo_{reward_version}")
        failures = secondary_failures(candidate)
        if failures:
            details = ", ".join(
                f"{key} {value:.2f} ({direction} {limit:g})"
                for key, value, direction, limit in failures
            )
            decision = (f"REJECTED: PPO {reward_version} crossed the confirmed secondary limit for {details}. "
                        f"PPO {REWARD_VERSION} remains accepted.")
        else:
            decision = f"ACCEPTED: PPO {reward_version} passed every confirmed secondary limit."
        text = text.replace("\n\nPASS: maximum preparation", f"\n\n{decision}\n\nPASS: maximum preparation", 1)
    filename = f"summary_{reward_version}.md" if trained else "validation.md"
    (ROOT / "results" / filename).write_text(text)
    payload = {"store": "Lavash House", "open_hour": OPEN_HOUR, "close_hour": CLOSE_HOUR,
               "reward_scale_krw": REWARD_SCALE_KRW, "records": records,
               "visual_note": "Within-day movement and stock progression are illustrative; only daily totals are simulated."}
    (folder / "replay.json").write_text(json.dumps(payload, ensure_ascii=False))
    if refresh_replay:
        shutil.copy2(folder / "replay.json", public / "replay.json")
        archived_logs.mkdir()
        for rule in rules:
            shutil.copy2(log_folder / f"{rule}.csv", archived_logs / f"{rule}.csv")
    else:
        revised = next(record for record in records if record["name"] == f"ppo_{reward_version}")
        revised.update({
            "label": "PPO v2 - lost-order candidate",
            "reward_label": "profit / KRW 100,000 - 0.01 x lost orders",
        })
        comparison = {
            "records": [revised],
            "learning_curves": {
                f"ppo_{REWARD_VERSION}": sampled_learning_curve(REWARD_VERSION),
                f"ppo_{reward_version}": sampled_learning_curve(reward_version),
            },
        }
        (public / "reward_comparison.json").write_text(json.dumps(comparison, ensure_ascii=False))
    shutil.copy2(ROOT / "results" / filename, folder / filename)
    reported = next(row for row in summaries if row["rule"] == f"ppo_{reward_version}") if not refresh_replay else best
    finish_run(folder, run_type, reported["profit"], notes)
    print(text)
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trained", action="store_true")
    parser.add_argument("--reward-version", choices=LOST_ORDER_PENALTY_BY_VERSION, default=REWARD_VERSION)
    args = parser.parse_args()
    if not args.trained and args.reward_version != REWARD_VERSION:
        parser.error("--reward-version requires --trained")
    main(args.trained, args.reward_version)
