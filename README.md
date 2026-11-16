# Lavash House simulation

A reinforcement-learning project for a simulated Uzbek chicken-lavash store in Gajwa-dong, Jinju, South Korea. The manager chooses how much chicken to prepare each morning, balancing shortages and surplus across a daily episode. Business values are confirmed simulation assumptions, not measured store facts. [project_spec.md](project_spec.md) is the reference.

## Install and run

Install [uv](https://docs.astral.sh/uv/), clone this repository, then run:

```sh
uv sync
uv run check.py
uv run run.py
```

On macOS, double-click `run.command` to open the same menu. The menu contains:

1. Virtual data and environment validation.
2. Trial training v1.
3. Main training v1 (uses the saved trial timing).
4. Evaluate trained v1 (requires the local saved model).

Choose `0` to exit.

Run a trial before main training. Main training uses PPO on CPU, a measured time budget and a wall-clock guard. Evaluation uses fixed, separate dates and seeds. Every run creates a distinct folder and appends the history; existing archives stay intact. Large local training outputs and models are excluded from Git. A new clone must train locally before choosing trained-policy evaluation.

## Replay

```sh
uv run python -m http.server --directory public
```

Open the address printed by Python, or use Microsoft's VS Code Live Preview extension on `public/index.html`. Select a policy record and an episode, then use playback, speed and day-jump controls. This is a Canvas replay of daily totals; customer paths and within-day stock progression are illustrations, not hourly simulation observations. Opening hours are 10:00–22:00.

Browser visual QA is currently unverified because the browser-control service was unavailable. Local HTTP responses and JavaScript syntax have been checked; no browser-console error count or screenshot is available yet.

## Files

| Path | Purpose |
| --- | --- |
| `project_spec.md`, `config.py` | Confirmed model, dates and reproducibility settings |
| `data/personas.csv` | Seeded adult worker sample, Korean descriptions and one-line English summaries |
| `data/customer_traits.csv` | Evidence, confidence, original estimates and normalized visit tendencies |
| `data/external_factors.csv` | Model inputs: daily precipitation, calendar flags and weekday |
| `data/weather_source.csv`, `data/*sources.json`, `data/persona_selection.json` | Public-data provenance and additional source weather fields for replay; no extra weather effects |
| `extract_personas.py`, `make_customer_traits.py`, `make_external_factors.py` | Reproduce the saved inputs |
| `env.py`, `reward.py`, `check.py` | Virtual store, v1 profit reward and verification |
| `simulate.py`, `train.py` | Fixed-rule/policy evaluation and PPO training |
| `run.py`, `run.command`, `run_history.py` | Menu, macOS launcher and per-run archives |
| `results/logs/`, `results/validation.md`, `results/summary_v1.md` | Latest synthetic evaluation logs and reports |
| `results/runs/`, `results/run_history.csv` | Local archived runs and append-only history |
| `results/models/v1.zip`, `results/learning_curve_v1.*`, `results/experience_sample_v1.csv` | Local trained model, plot/numbers and first training experiences |
| `public/`, `screen_design.md` | Local-only scene, replay records and unchanged supplied design rules |

To regenerate public inputs, run `uv run extract_personas.py`, `uv run make_customer_traits.py`, then `uv run make_external_factors.py`. The persona extractor requests a pinned dataset revision and projects only the required Parquet columns remotely. It filters location and age before retaining candidates, excludes current job seekers, checks descriptions for explicit current-student evidence, sorts identifiers and samples with the confirmed seed. It does not save complete dataset files. DuckDB's HTTP extension may need network access on first use.

## Sources and limits

Initial PPO v1 training completed 1,861,632 steps in 441 seconds on CPU. On the fixed evaluation episodes, mean profit was 35,701,920 KRW versus 33,731,280 KRW for the stock-aware rule. These are results for the assumed model and fixed evaluation seed, not real-store performance claims. See [the evaluation summary](results/summary_v1.md) for waste, shortages, reputation and action counts.

- **NVIDIA, [Nemotron-Personas-Korea](https://huggingface.co/datasets/nvidia/Nemotron-Personas-Korea), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**, pinned revision `ada0f5b53a38bb5a30cce09358adde883c1ab63a`. Personas are entirely synthetic. The selected age range is 19–35; location is all Jinju, not only Gajwa-dong. The eligible pool contains 1,045 workers and no confirmed current students, so the saved sample contains 100 workers. Local changes include selection, English summaries and assumed traits. Korean source descriptions are preserved.
- **[Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), CC BY 4.0**: ERA5 reanalysis at geocoded Jinju-si coordinates 35.19278, 128.08472, daily 2016–2025 in Asia/Seoul. These are modeled historical estimates, not station observations. Source parameters and versions are saved in `data/external_sources.json`.
- **[python-holidays](https://holidays.readthedocs.io/)**: Korean public-holiday calendar generated with the version pinned in `uv.lock`.
- **[Stable-Baselines3](https://stable-baselines3.readthedocs.io/)** and **[Gymnasium](https://gymnasium.farama.org/)** provide PPO and the environment interface.
- `screen_design.md` is downloaded unchanged from the Google Drive link specified in the supplied course guide.

Rain means precipitation at least 1 mm. University vacation months are assumed, not sourced academic calendars. Historical daily weather is treated as a perfect forecast, so evaluation does not measure forecast error. Traits describe relative demand composition and are normalized to preserve the confirmed baseline; they do not change aggregate demand or profit in this model. Do not interpret model profits as forecasts for an actual business.

Never add raw store records, API keys, passwords or credentials. `.gitignore` excludes common secret/raw-data paths, installed libraries and local run archives while allowing synthetic logs and public replay data. Check unfamiliar files before adding them.
