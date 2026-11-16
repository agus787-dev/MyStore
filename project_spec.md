# 1 Store Definition

All values below are user-confirmed assumptions for the simulation, not verified store facts.

| Item | Definition |
| --- | --- |
| Store name and type | Lavash House · Uzbek fast food specializing in chicken lavash |
| Location and trade area | Jinju, Gajwa-dong, South Korea · nearby university students and residents |
| Repeated decision | How much chicken to thaw and marinate each morning, considering usable prepared chicken remaining |
| Action options | 0, 5, 10, or 15 kg of additional chicken per day (assumption) |
| Decision unit | Whole store |
| Gain and loss | Sales earn money; ingredients and spoiled chicken cost money; running out causes lost sales |
| Success metric | Maximize total sales revenue minus ingredient and spoilage costs over the episode |
| Decision cycle | Once per day, before opening (assumption) |
| Episode length | 90 days (assumption) |
| External factor candidates | Day of week, weather, university calendar, public holidays |
| Main customers | Students and young workers, mainly aged 18–35 (assumption) |
| Customer scale | Average 90 potential customers per day, before limits from available chicken (assumption) |
| Price and cost ratio | Average order 8,000 KRW; ingredient costs 40% of sales; chicken costs 8,000 KRW/kg, included in ingredient costs (assumptions) |

Unsold chicken's purchase cost is counted only once when calculating profit.

# 2 Reaction Rules

How customers and demand react to the manager's decision, including immediate effects, accumulating effects, and random factors.

# 3 Customer Traits

Define customer traits in session 2.

# 4 Design Card

Define state, action, and reward in session 2.

# 5 Reward

Record reward versions and reasons for each change, starting in session 2.

# 6 Change Log

Record the date, what changed, why, and the result of each project change.

| Date       | What Changed                                                       | Why                                                    | Result                                                                 |
| ---------- | ------------------------------------------------------------------ | ------------------------------------------------------ | ---------------------------------------------------------------------- |
| 2026-11-09 | Created the project design document outline.                       | Establish a reference for future design conversations. | Requested sections are ready to fill in.                               |
| 2026-11-09 | Added local Git version tracking for the project setup and skills. | Prepare the project for a GitHub repository.           | Initial project files prepared for commit; GitHub publication pending. |
| 2026-11-16 | Filled Section 1 with the confirmed Lavash House store definition and marked simulation assumptions. | Establish the agreed scope for optimizing daily chicken preparation. | Store definition recorded; no code added. |
