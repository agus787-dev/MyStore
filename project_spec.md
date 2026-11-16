# 1 Store Definition

All values below are user-confirmed assumptions for the simulation, not verified store facts.

Newly confirmed assumptions: start with 0 kg of prepared chicken; finish preparation before opening; exclude preparation delays, preparation failures and frozen-stock shortages; give ending stock no credit or additional disposal charge; and use the accounting exclusions and daily rounding convention below. Inventory bounds, non-chicken ingredient cost and peak-demand comparisons are derived from the confirmed assumptions, not measured store limits.

| Item | Definition |
| --- | --- |
| Store name and type | Lavash House · Uzbek fast food specializing in chicken lavash |
| Location and trade area | Jinju, Gajwa-dong, South Korea · nearby university students and residents |
| Repeated decision | How much chicken to thaw and marinate each morning, considering usable prepared chicken remaining |
| Action options | 0, 5, 10, or 15 kg of additional chicken per day (assumption) |
| Reason for the action maximum | Keep the simplified preparation choices to study surplus versus shortages, including peak days that require carryover. The 15 kg maximum is a simulation assumption, not a measured kitchen limit. |
| Comparison with the busiest modeled day | With no reputation reduction, a weekend and no demand-reducing external conditions: 90 × 1.2 × 1.2 = 129.6 before whole-customer rounding. The largest permitted whole count is 129 customers, requiring 15.48 kg. Fresh preparation of 15 kg serves 125 customers; carryover of 0.48 kg covers the peak gap. All comparison values are derived. |
| Decision unit | Whole store |
| Gain and loss | Sales earn revenue. Charge non-chicken ingredients for sold orders and all newly prepared chicken, including chicken later discarded. Running out reduces sales; lost orders, reputation and disposal receive no additional money penalty. |
| Success metric | Maximize episode profit = sum of daily [8,000 KRW/order × orders sold − 2,240 KRW/order × orders sold − 8,000 KRW/kg × kilograms newly prepared]. The non-chicken ingredient cost is derived below. |
| Decision cycle | Once per day, before opening (assumption) |
| Episode length | 90 days (assumption) |
| External factor candidates | Day of week, weather, university calendar, public holidays |
| Main customers | Students and young workers, mainly aged 18–35 (assumption) |
| Persona selection | 100 synthetic adults aged 19–35 from `province = 경상남`, `district = 경상남-진주시`, employed excluding current job seekers or explicitly current university/graduate students; seed 42 (confirmed assumption), pinned NVIDIA revision `ada0f5b53a38bb5a30cce09358adde883c1ab63a`; selected-column remote reads; save data/personas.csv with English summaries. The verified eligible pool has 1,045 workers and no confirmed current students, so the sample covers workers only; Gajwa-dong remains the store location. |
| Opening hours | Daily 10:00–22:00 (user-confirmed assumption). |
| Training and evaluation | User-confirmed assumptions: training starts uniformly among valid dates in 2016–2024, with each 90-day episode ending inside that period; evaluation starts 2025-01-01, 2025-04-01, 2025-07-01 and 2025-10-01, seed 42 for each policy comparison; report mean episode profit and secondary metrics of waste kg, lost orders, final reputation and mean daily potential/served customers. |
| Customer scale | Baseline expected demand is 90 potential customers per day before external factors, reputation, daily chance and chicken availability (assumption); the episode's final average may differ. |
| Price and cost ratio | Average order 8,000 KRW; ingredient costs 40% of sales; chicken costs 8,000 KRW/kg, included in ingredient costs (assumptions) |
| Derived non-chicken ingredient cost | 40% × 8,000 KRW/order − 0.12 kg/order × 8,000 KRW/kg = 2,240 KRW/order. Apply the ingredient ratio to derive this cost, not as another deduction alongside chicken costs. |
| Accounting exclusions | Exclude fixed costs such as rent and regular salaries, separate non-chicken waste, and separate packaging, delivery commission, tax or other operating charges. Any costs already contained in the confirmed ingredient ratio remain counted there once. These exclusions are user-confirmed simulation assumptions. |
| Episode ending | Remaining stock receives no credit and no additional disposal charge; its preparation cost stays in episode profit (user-confirmed assumption). |

Charge chicken once when it enters prepared stock, rather than at frozen bulk purchase and again at preparation. Do not subtract its purchase cost again when sold, discarded or left at episode end. Do not subtract hypothetical revenue from lost orders or add a separate reputation penalty: their effects already reduce revenue through actual sales and future demand.

# 2 Reaction Rules

All numerical inputs below are user-confirmed simulation assumptions. The starting stock, demand rounding, batch-combining convention and episode-ending treatment were newly confirmed during the review. Inventory bounds and equivalent demand factors are derived from the confirmed assumptions.

| Rule | Cause | Result | Number |
| --- | --- | --- | --- |
| Starting prepared stock | A simulation episode begins. | Begin without prepared chicken carried from an earlier episode. | Initial prepared stock is 0 kg (newly confirmed assumption). |
| Morning preparation | Morning disposal is complete and the manager chooses additional preparation. | Add a new batch ready before opening; exclude preparation delays, failures and frozen-stock shortages. | Choose 0, 5, 10 or 15 kg; the new batch starts at age 0. |
| Serving customers | Potential customer demand and usable chicken are available. | Serve whole orders, using the oldest chicken first. A portion may combine usable batches; keep any remainder in its original batch. | Each customer buys 1 lavash using 0.12 kg. Orders sold = minimum of potential customers and usable kg ÷ 0.12 rounded down. Batch combining is a newly confirmed assumption. |
| Running out | Usable chicken runs out while customers still want to buy. | Remaining customers leave without buying. | 100% of unserved orders are lost. |
| Accumulating prepared stock | Chicken remains unsold in a preparation-day batch. | Carry its remaining kilograms forward in that batch and track its age; subtract quantities served or discarded. | Each batch is within 0–15 kg; carryover after morning disposal is within 0–15 kg; total usable stock after preparation is within 0–30 kg. These are derived bounds, not physical storage capacities; add no separate storage constraint. |
| Aging prepared stock | A preparation-day batch survives to a later day. | Advance its age before deciding whether it can remain available for sales. | Preparation day is age 0, the following day age 1, and the next morning age 2. |
| Risk of chicken waste | An age-1 batch still contains chicken; this is its final selling day before disposal. | Use it first. Any remainder is discarded before the following day's sales; its preparation cost remains in profit without an extra penalty. Model no illness or random spoilage event. | Risk begins with remaining stock at age 1 day; disposal occurs at age 2 days. |
| Discarding chicken | Remaining chicken reaches its disposal age. | Remove it before preparation and sales, without charging its purchase cost again. | Discard remaining batch kilograms at age 2 days. |
| Starting reputation | A simulation episode begins. | Set the starting reputation and its allowed range. | Start at 70; keep reputation within 0–100. |
| Losing reputation | A day has lost orders. | Reduce reputation after sales, affecting demand from the next day; stop at the lower range limit. | Subtract 8 reputation points, with a minimum of 0. |
| Rebuilding reputation | A day has no lost orders, including a day without customers. | Increase reputation after sales, affecting demand from the next day; stop at the upper range limit. | Add 1 reputation point, with a maximum of 100. |
| Reputation risk and demand | Reputation at the start of a day is at or below its risk threshold because of accumulated daily changes. | Reduce that day's expected demand from its baseline calculation. Recalculate each day; do not compound a reduction from yesterday's demand. | At reputation 50 or below, use ×0.85, equivalent to a 15% reduction; otherwise use ×1. |
| External factors affecting demand | Weekend, rain, university vacation, or public-holiday conditions apply. | Adjust expected demand; multiply the applicable factors together when conditions overlap. | Weekend ×1.2; rain ×0.9; university vacation ×0.7; public holiday ×0.8; otherwise ×1.0. |
| Calculating expected demand | The day's external conditions and starting reputation are known. | Calculate demand before daily chance and chicken availability limit sales. | Expected demand = 90 × applicable external factors × reputation factor. |
| Daily chance affecting demand | Expected demand has been calculated, and customer arrivals vary unpredictably. | Choose potential demand uniformly among whole customer counts in the permitted range, before chicken availability limits sales. | Lower boundary: 80% of expected demand rounded up; upper boundary: 120% rounded down. Rounding is a newly confirmed assumption. |
| Counting chicken purchase costs | Chicken enters prepared stock. | Charge its cost, including chicken later sold, discarded or left at episode end; do not charge it again. | Charge 8,000 KRW/kg of newly prepared chicken exactly 1 time. |
| Counting other ingredient costs | An order is sold. | Charge the derived non-chicken ingredient cost; exclude separate non-chicken waste and the other charges excluded in Section 1. | Charge 2,240 KRW per sold order, derived from the existing ingredient assumptions. |
| Ending the episode | The episode ends with prepared chicken remaining. | Retain the already charged preparation cost; provide no stock credit or extra disposal charge. | At the end of day 90, ending-stock credit and additional disposal charge are both 0 KRW (newly confirmed assumption). |

Daily sequence: age and discard → prepare → calculate demand → serve oldest stock first → retain leftovers → update reputation. User-confirmed external-factor assumptions: rain means daily precipitation at least 1 mm; university vacations are January–February and July–August, not sourced academic calendars. Use historical Jinju precipitation and Korean public holidays, and calculate weekends from dates. Treat the day's recorded weather as a perfect forecast available before the decision; this is an explicit simulation assumption, not a deployable forecast evaluation. Temperatures and snowfall may be retained in a source report, but are not model inputs because no reaction rule uses them.

Persona demand preserves the existing total-demand behavior: each profile contributes `90 / 100 × normalized_visit_tendency × applicable external factors × reputation factor` expected customers. Add all contributions, then apply the existing uniform whole-customer daily chance rule. These profiles represent demand shares, not independent single-visit probabilities; individual reactions are expected demand contributions. Since normalized tendencies sum to 100, changing their composition does not change store-level profit in this version. Use them for demand composition and scene replay, without inventing person-specific price or weather responses.

# 3 Customer Traits

All trait numbers are user-confirmed simulation assumptions, estimated once from persona evidence rather than observed behavior.

| Field | Unit and range | Reference values and customer | Linked reaction rule | Target average |
| --- | --- | --- | --- | --- |
| visit_tendency | Relative expected-demand share, 0–2 | 0: explicit avoidance; 0.5: infrequent eating out or strong home-cooking preference; 1: neutral/unclear evidence; 1.5: frequent convenient meals; 2: explicit frequent matching fast-food use | Calculating expected demand: individual contributions above, followed by the existing daily chance rule | 1 after group normalization; baseline expected total remains 90 |

Use persona, culinary_persona, occupation, family_type and housing_type as evidence; never age or sex alone. Quote brief source evidence and record confidence (high/medium/low); use neutral values when evidence is weak. Preserve the original estimate in `visit_tendency_original` and record normalized values in `visit_tendency_adjusted` and `visit_tendency`. Normalize by scaling deviations from the mean if direct mean division would violate the range. Validate every identifier, range, quote and the group mean in check.py; normalization tolerance is only floating-point arithmetic tolerance, not a behavioral assumption.

# 4 Design Card

| Item | Definition |
| --- | --- |
| Agent | Store manager choosing daily chicken preparation. |
| State / observation | Usable age-1 carryover / 15 kg; reputation / 100; weekday / 6; rain, vacation and holiday flags; remaining decisions / 90. All are known at decision time, using the perfect-weather-forecast assumption above. After morning disposal, carryover has only one usable age, so no hidden age mix remains. |
| Action | Discrete choice among 0, 5, 10 and 15 kg, encoded as indices 0–3. |
| Success metric | Section 1 episode profit, unchanged. |
| Reward | v1: daily profit / 100,000 KRW per point (user-confirmed training scale); reward.py owns the calculation. |
| Algorithm and device | User-selected PPO on CPU: discrete actions, a small numeric observation and inexpensive simulated experience fit PPO; CPU avoids GPU overhead for this network. Use SB3 defaults, a fixed seed, a measured trial, and a wall-clock guard below the guide's training limit. |

Observation values are scaled to 0–1. Stock after the day's sales becomes next morning's age-1 carryover; any older remainder is discarded before the next decision. Persona traits remain outside the observation because this is a whole-store decision.

# 5 Reward

| Version | Reward | Reason |
| --- | --- | --- |
| v1 | `(5,760 × orders_sold − 8,000 × newly_prepared_kg) / 100,000` | User-confirmed initial reward: the simplest form of the success metric, scaled for training. No extra penalties or ending-stock value. Profit comparisons remain in KRW. |

The 100,000 KRW scale is a training assumption; price and cost inputs are the existing confirmed model values. A short PPO trial completed 2,048 steps in approximately 0.528 seconds of measured training time. Main training is user-approved, targets approximately eight minutes using measured throughput, and has a nine-minute training-loop guard; the plot/model save occurs afterward.

Measured initial training result: PPO v1 completed 1,861,632 steps in 441.07 seconds on CPU. Fixed-date evaluation mean episode profit was 35,701,920 KRW, compared with 33,731,280 KRW for the stock-aware rule and 32,224,320 KRW for maximum preparation. PPO used 5, 10 and 15 kg actions rather than collapsing to a single action. These are results of the assumed simulation under the fixed evaluation conditions; no business assumptions were tuned after observing them.

Validation uses the user-approved stock-aware rule: choose the smallest preparation option covering expected demand after usable carryover, plus do-nothing, always-maximum and separately seeded random-action rules. Keep identical evaluation dates and demand seeds across policies. Preserve every run under results/runs/ with settings snapshots, logs and summary; append results/run_history.csv, while refreshing latest logs and replay. The local Canvas scene replays daily totals, uses 10:00–22:00 opening hours, and labels within-day movement/stock progression as illustrative. It does not invent hourly observations.

# Python Environment

Use uv to manage this project with Python 3.12, as requested by the user. `.python-version` selects the 3.12 series and `pyproject.toml` excludes other Python minor versions. Use the existing compatible interpreter when available; otherwise install Python with uv.

Install Gymnasium, Stable-Baselines3 and PyTorch as direct dependencies, with resolved versions recorded in `uv.lock`. On this Apple M2 Mac, use the default macOS ARM64 PyTorch build: CUDA requires an NVIDIA GPU and is unavailable here; MPS provides Apple GPU acceleration when available, and CPU execution is also supported. Verify imports, package versions, dependency compatibility and actual tensor calculations on available devices after installation. Keep local command outputs in `results/` and exclude those outputs and `.venv/` from Git.

Hardware observed during setup: macOS 26.5.1, ARM64, Apple M2 integrated GPU with 8 GPU cores, and approximately 32 GiB available disk space before installation. These are measured system reports, not simulation assumptions. Python 3.12 is the user's explicit requirement, not a suggested simulation value.

Installation references: [PyTorch](https://docs.pytorch.org/get-started/locally/), [Apple MPS support](https://developer.apple.com/metal/pytorch/), and [Stable-Baselines3](https://stable-baselines3.readthedocs.io/en/master/guide/install.html).

Verified setup: Python 3.12.13, Gymnasium 1.4.0, Stable-Baselines3 2.9.2 and PyTorch 2.15.0. Dependency compatibility, a Gymnasium reset/step and actual CPU and MPS calculations passed; CUDA is unavailable. Reports are saved in `results/install.log`, `results/dependency_check.log` and `results/environment_check.txt`. Approximately 31 GiB disk space remained after installation. The initial project metadata version in `pyproject.toml` is a labeled assumption, unrelated to simulation inputs. Run project commands with `uv run` to use this environment.

# 6 Change Log

Record the date, what changed, why, and the result of each project change.

| Date       | What Changed                                                       | Why                                                    | Result                                                                 |
| ---------- | ------------------------------------------------------------------ | ------------------------------------------------------ | ---------------------------------------------------------------------- |
| 2026-11-09 | Created the project design document outline.                       | Establish a reference for future design conversations. | Requested sections are ready to fill in.                               |
| 2026-11-09 | Added local Git version tracking for the project setup and skills. | Prepare the project for a GitHub repository.           | Initial project files prepared for commit; GitHub publication pending. |
| 2026-11-16 | Created the initial store definition and draft customer reaction rules, with draft assumptions marked. | Establish an initial store model for simulation design. | The draft store definition and reaction rules were saved in Git before later revision. |
| 2026-11-16 | Filled Section 1 with the confirmed Lavash House store definition and marked simulation assumptions. | Establish the agreed scope for optimizing daily chicken preparation. | Store definition recorded; no code added. |
| 2026-11-16 | Removed the earlier draft reaction rules and restored the Section 2 placeholder when saving the confirmed store definition. | Keep the confirmed store definition separate from the earlier draft reaction assumptions. | Section 2 temporarily returned to an outline before the confirmed reaction rules were added. |
| 2026-11-16 | Added the confirmed reaction rules for serving customers, lost orders, chicken age, reputation, external factors and daily chance, with assumptions marked. | Define how daily preparation affects sales and future conditions in the simulation. | Section 2 records the agreed rules and accumulating values; no code added. |
| 2026-11-16 | Made the Section 2 calculation-order note explicitly state the existing external-factor multipliers and daily demand range. | Clarify the numeric rules used before chicken availability limits sales. | The note includes the confirmed demand numbers and preserves the existing cost-counting rule; no new assumptions or code added. |
| 2026-11-16 | Rewrote Section 2 using the user-approved Rule, Cause, Result and Number table. | Make the cause, result and number explicit for every reaction rule, including the calculation-order and cost-counting statements. | All reaction rules use the approved format and existing confirmed simulation assumptions; no new numerical assumptions or code added. |
| 2026-11-16 | Applied the confirmed grilling-review decisions to Sections 1 and 2: explicit profit formula and exclusions; single-counted losses; preparation-limit rationale and peak-day comparison; batch quantities, bounds, aging and waste risk; reputation timing; daily demand rounding and schedule inputs; and episode-ending accounting. | Close gaps in accumulating effects, numerical rules, action limits and success-metric accounting after user confirmation. | The specification records the approved assumptions and derived values, defines the daily sequence, and prevents duplicate loss deductions; no code written. |
| 2026-11-16 | Appended the source CLAUDE.md word for word to AGENTS.md under Principles for Coding AI, with the requested precedence line and source citation. | Add the user-requested coding principles while preserving the existing project rules. | Existing rules remain unchanged; appended source text verified against the downloaded file. |
| 2026-11-16 | Added the uv project configuration, Python 3.12 selection, dependency lock file, Git exclusions and Python environment specification; installed the requested libraries and saved local verification reports. | Prepare the requested Python environment for this Apple M2 Mac with Gymnasium, Stable-Baselines3 and the default PyTorch build. | Reused Python 3.12.13; installed Gymnasium 1.4.0, Stable-Baselines3 2.9.2 and PyTorch 2.15.0. Dependency compatibility, Gymnasium reset/step and CPU/MPS calculations passed; CUDA unavailable as expected. |
| 2026-11-16 | Read Project Guide 2, checked incoming GitHub changes, installed DuckDB with uv, and recorded the confirmed adult/Jinju persona scope and individual-demand direction. | Continue the requested guide prompts using remote selected-column queries and explicit approvals for model changes. | No incoming changes on origin/main; DuckDB 2.0.0 installed and remote age/location/occupation query passed. Persona sampling and dependent model work remain pending. Local inspection outputs are in results/. |
| 2026-11-16 | Added the pinned remote persona extractor and config.py; recorded the confirmed seed, adult worker sample scope, opening hours, weather/vacation assumptions, training/evaluation dates, trait references and design card. | Implement the user-approved Guide 2 decisions without inventing missing model values. | Remote inspection found 1,643 city/age candidates and 1,045 eligible workers; no current students were confirmed. Data generation and model verification are in progress. |
| 2026-11-16 | Generated 100 sourced personas and quoted trait estimates; fetched historical external factors; added env.py, check.py, reward.py v1, simulation/replay export, run menu/history, training script and the local Canvas scene; installed openmeteo-requests, holidays and matplotlib with uv. | Carry out the approved Guide 2 simulation and initial-training prompts. | Data contains 3,653 dates; trait, stock conservation, profit, seeded replay and check_env checks passed. Two menu runs created separate archives. Stock-aware mean episode profit was 33,731,280 KRW versus maximum preparation 32,224,320 KRW. A missing plotting dependency and a JSON integer-type report error were corrected; the PPO trial then passed. Main training and final visual/GitHub checks are in progress. |
| 2026-11-16 | Added README.md, adjusted Git exclusions to retain synthetic logs/replay and exclude secrets/raw data, saved public-data provenance and source weather under data/, and corrected English summary articles. | Make the project usable on another computer and preserve reproducibility without relying on ignored inspection files. | Seeded sample, replay/log agreement, distinct repeatable archives, dependencies and Git exclusion checks passed. Local page/JSON responses and JavaScript syntax passed; screenshot and browser-console counts remain unverified because the browser-control host is unavailable. |
| 2026-11-16 | Standardized generated CSV line endings with .gitattributes and explicit writer settings; limited each evaluation archive to the logs actually generated by that run. | Resolve Git's CSV whitespace warnings, preserve checksums across clones, and avoid archiving stale policy logs. | Data values and model rules are unchanged; refreshed checksums, environment checks and staged-file verification passed. |
| 2026-11-16 | Pushed the simulation/replay setup; completed approved PPO v1 training and fixed-date evaluation; saved model, curve PNG/CSV and first 1,000 experiences; checked the training menu using a trial; adjusted scene positioning and clear-night icon. | Complete the guide's initial-training workflow and retain reviewable run evidence. | Main training completed 1,861,632 steps in 441.07 seconds. PPO mean episode profit was 35,701,920 KRW versus stock-aware 33,731,280 KRW. Environment, saved-model reload, complete replay rewards and first-1,000-experience checks passed; evaluated replay and summary are saved. Browser screenshot/console verification remains unavailable because the browser-control host cannot be reached. |
| 2026-11-16 | Verified the training-result push and clarified the README exit key outside the numbered Markdown list. | Keep the rendered README consistent with the actual run menu. | GitHub main matched the trained-result commit; menu tasks and exit key are documented. Final local self-check reports the unavailable browser visual QA separately. |
