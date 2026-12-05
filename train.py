"""PPO on CPU. Defaults from SB3; main budget calibrated by the trial.

Training is separate from the fixed 2025 evaluation. Timing is measured on
this machine; no guessed training duration is presented as a measurement.
"""
import argparse
import csv
import json
import math
import os
import shutil
import time

from config import ROOT, SEED

os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "results/matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback

from env import StoreEnv
from reward import LOST_ORDER_PENALTY_BY_VERSION, REWARD_VERSION, V2_REWARD_SCHEME, RewardByTerm
from run_history import begin_run, finish_run

TRIAL_STEPS = 2048  # Operational trial assumption: one SB3 default PPO rollout.
TRIAL_LIMIT_SECONDS = 45  # Operational allowance below the requested minute.
MAIN_BUDGET_SECONDS = 480  # Operational target below the requested ten minutes.
MAIN_STOP_SECONDS = 540  # Operational wall-clock guard below ten minutes.
EXPERIENCE_ROWS = 1000  # Guide-requested experience sample size.
CPU_THREADS = 1  # Operational setting for the small network, not a store assumption.


class TrainingLog(BaseCallback):
    def __init__(self, trial, reward_version=REWARD_VERSION):
        super().__init__()
        self.trial = trial
        self.reward_version = reward_version
        self.experience = []
        self.curve = []
        self.episode_reward = 0.0
        self.episode_profit = 0

    def _on_training_start(self):
        self.started = time.perf_counter()

    def _on_step(self):
        reward = float(self.locals["rewards"][0])
        done = bool(self.locals["dones"][0])
        info = self.locals["infos"][0]
        self.episode_reward += reward
        self.episode_profit += info["profit"]
        if len(self.experience) < EXPERIENCE_ROWS:
            next_state = info.get("terminal_observation", self.locals["new_obs"][0])
            self.experience.append({"step": self.num_timesteps, "state": json.dumps(self.model._last_obs[0].tolist()),
                                    "action": int(self.locals["actions"][0]), "reward": reward,
                                    "next_state": json.dumps(next_state.tolist()), "done": done})
        if done:
            self.curve.append({"training_step": self.num_timesteps, "episode_reward": self.episode_reward,
                               "episode_profit_krw": self.episode_profit})
            self.episode_reward = 0.0
            self.episode_profit = 0
        limit = TRIAL_LIMIT_SECONDS if self.trial else MAIN_STOP_SECONDS
        return time.perf_counter() - self.started < limit

    def _on_rollout_end(self):
        suffix = "" if self.reward_version == REWARD_VERSION else f"_{self.reward_version}"
        (ROOT / f"results/training_progress{suffix}.json").write_text(json.dumps({
            "trial": self.trial, "steps": self.num_timesteps,
            "elapsed_seconds": time.perf_counter() - self.started}))


def main(trial=False, reward_version=REWARD_VERSION, steps=None):
    torch.set_num_threads(CPU_THREADS)
    run_type = f"{'trial' if trial else 'training'}_{reward_version}"
    if steps is None and trial:
        steps = TRIAL_STEPS
    elif steps is None and reward_version != REWARD_VERSION:
        steps = PPO.load(ROOT / f"results/models/{REWARD_VERSION}", device="cpu").num_timesteps
    elif steps is None:
        timing = json.loads((ROOT / f"results/trial_{reward_version}.json").read_text())
        rollouts = max(1, math.floor(MAIN_BUDGET_SECONDS / timing["seconds_per_step"] / TRIAL_STEPS))
        steps = rollouts * TRIAL_STEPS
    folder = begin_run(run_type)
    env = StoreEnv()
    if reward_version != REWARD_VERSION:
        env = RewardByTerm(env, reward_version)
    model = PPO("MlpPolicy", env, device="cpu", seed=SEED, verbose=0)
    if reward_version != REWARD_VERSION:
        model.store_reward_scheme = V2_REWARD_SCHEME
    callback = TrainingLog(trial, reward_version)
    started = time.perf_counter()
    model.learn(total_timesteps=steps, callback=callback)
    elapsed = time.perf_counter() - started
    report = {"algorithm": "PPO", "device": "cpu", "trial": trial, "reward_version": reward_version,
              "requested_steps": steps, "completed_steps": model.num_timesteps,
              "elapsed_seconds": elapsed, "seconds_per_step": elapsed / model.num_timesteps,
              "episode_count": len(callback.curve), "seed": SEED}
    (folder / "timing.json").write_text(json.dumps(report, indent=2))
    if trial:
        (ROOT / f"results/trial_{reward_version}.json").write_text(json.dumps(report, indent=2))
        model.save(folder / "trial_model")
        with (folder / f"learning_curve_{reward_version}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=("training_step", "episode_reward", "episode_profit_krw"),
                                    lineterminator=chr(10))
            writer.writeheader()
            writer.writerows(callback.curve)
    else:
        (ROOT / "results/models").mkdir(exist_ok=True)
        model.save(ROOT / f"results/models/{reward_version}")
        for filename, rows in ((f"experience_sample_{reward_version}.csv", callback.experience),
                               (f"learning_curve_{reward_version}.csv", callback.curve)):
            with (ROOT / "results" / filename).open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
            shutil.copy2(ROOT / "results" / filename, folder / filename)
        plt.figure(figsize=(8, 4))
        plt.plot([row["training_step"] for row in callback.curve], [row["episode_reward"] for row in callback.curve], linewidth=0.8)
        plt.xlabel("Training steps")
        plt.ylabel("Episode reward (points)")
        plt.title(f"PPO {reward_version} — training episodes")
        plt.tight_layout()
        plot_name = f"learning_curve_{reward_version}.png"
        plt.savefig(ROOT / "results" / plot_name)
        plt.close()
        shutil.copy2(ROOT / "results" / plot_name, folder / plot_name)
        shutil.copy2(ROOT / f"results/models/{reward_version}.zip", folder / f"{reward_version}.zip")
    mean_profit = sum(row["episode_profit_krw"] for row in callback.curve) / len(callback.curve) if callback.curve else ""
    finish_run(folder, run_type, mean_profit, json.dumps(report))
    print(json.dumps(report, indent=2))
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trial", action="store_true")
    parser.add_argument("--reward-version", choices=LOST_ORDER_PENALTY_BY_VERSION, default=REWARD_VERSION)
    parser.add_argument("--steps", type=int, help="Use an exact training step count divisible by the PPO rollout size.")
    args = parser.parse_args()
    if args.steps is not None and (args.steps < TRIAL_STEPS or args.steps % TRIAL_STEPS):
        parser.error(f"--steps must be a positive multiple of {TRIAL_STEPS}")
    main(args.trial, args.reward_version, args.steps)
