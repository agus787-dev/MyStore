"""PPO v1 on CPU. Defaults from SB3; main budget calibrated by the trial.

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
from reward import REWARD_SCALE_KRW
from run_history import begin_run, finish_run

TRIAL_STEPS = 2048  # Operational trial assumption: one SB3 default PPO rollout.
TRIAL_LIMIT_SECONDS = 45  # Operational allowance below the requested minute.
MAIN_BUDGET_SECONDS = 480  # Operational target below the requested ten minutes.
MAIN_STOP_SECONDS = 540  # Operational wall-clock guard below ten minutes.
EXPERIENCE_ROWS = 1000  # Guide-requested experience sample size.
CPU_THREADS = 1  # Operational setting for the small network, not a store assumption.


class TrainingLog(BaseCallback):
    def __init__(self, trial):
        super().__init__()
        self.trial = trial
        self.experience = []
        self.curve = []
        self.episode_reward = 0.0

    def _on_training_start(self):
        self.started = time.perf_counter()

    def _on_step(self):
        reward = float(self.locals["rewards"][0])
        done = bool(self.locals["dones"][0])
        info = self.locals["infos"][0]
        self.episode_reward += reward
        if len(self.experience) < EXPERIENCE_ROWS:
            next_state = info.get("terminal_observation", self.locals["new_obs"][0])
            self.experience.append({"step": self.num_timesteps, "state": json.dumps(self.model._last_obs[0].tolist()),
                                    "action": int(self.locals["actions"][0]), "reward": reward,
                                    "next_state": json.dumps(next_state.tolist()), "done": done})
        if done:
            self.curve.append({"training_step": self.num_timesteps, "episode_reward": self.episode_reward,
                               "episode_profit_krw": self.episode_reward * REWARD_SCALE_KRW})
            self.episode_reward = 0.0
        limit = TRIAL_LIMIT_SECONDS if self.trial else MAIN_STOP_SECONDS
        return time.perf_counter() - self.started < limit

    def _on_rollout_end(self):
        (ROOT / "results/training_progress.json").write_text(json.dumps({
            "trial": self.trial, "steps": self.num_timesteps,
            "elapsed_seconds": time.perf_counter() - self.started}))


def main(trial=False):
    torch.set_num_threads(CPU_THREADS)
    folder = begin_run("trial_v1" if trial else "training_v1")
    if trial:
        steps = TRIAL_STEPS
    else:
        timing = json.loads((ROOT / "results/trial_v1.json").read_text())
        rollouts = max(1, math.floor(MAIN_BUDGET_SECONDS / timing["seconds_per_step"] / TRIAL_STEPS))
        steps = rollouts * TRIAL_STEPS
    model = PPO("MlpPolicy", StoreEnv(), device="cpu", seed=SEED, verbose=0)
    callback = TrainingLog(trial)
    started = time.perf_counter()
    model.learn(total_timesteps=steps, callback=callback)
    elapsed = time.perf_counter() - started
    report = {"algorithm": "PPO", "device": "cpu", "trial": trial,
              "requested_steps": steps, "completed_steps": model.num_timesteps,
              "elapsed_seconds": elapsed, "seconds_per_step": elapsed / model.num_timesteps,
              "episode_count": len(callback.curve), "seed": SEED}
    (folder / "timing.json").write_text(json.dumps(report, indent=2))
    if trial:
        (ROOT / "results/trial_v1.json").write_text(json.dumps(report, indent=2))
        model.save(folder / "trial_model")
    else:
        (ROOT / "results/models").mkdir(exist_ok=True)
        model.save(ROOT / "results/models/v1")
        for filename, rows in (("experience_sample_v1.csv", callback.experience), ("learning_curve_v1.csv", callback.curve)):
            with (ROOT / "results" / filename).open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
            shutil.copy2(ROOT / "results" / filename, folder / filename)
        plt.figure(figsize=(8, 4))
        plt.plot([row["training_step"] for row in callback.curve], [row["episode_reward"] for row in callback.curve], linewidth=0.8)
        plt.xlabel("Training steps")
        plt.ylabel("Episode reward (profit / 100,000 KRW)")
        plt.title("PPO v1 — training episodes")
        plt.tight_layout()
        plt.savefig(ROOT / "results/learning_curve_v1.png")
        plt.close()
        shutil.copy2(ROOT / "results/learning_curve_v1.png", folder / "learning_curve_v1.png")
        shutil.copy2(ROOT / "results/models/v1.zip", folder / "v1.zip")
    mean_profit = sum(row["episode_profit_krw"] for row in callback.curve) / len(callback.curve) if callback.curve else ""
    finish_run(folder, "trial_v1" if trial else "training_v1", mean_profit, json.dumps(report))
    print(json.dumps(report, indent=2))
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trial", action="store_true")
    main(parser.parse_args().trial)
