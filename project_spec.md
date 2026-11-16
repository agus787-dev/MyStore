# Project Specification — Uzbek Lavash Fast Food in Jinju

All numbers marked (A) are assumptions, not real store data.

## 1 Store Definition

| Item                               | Value                                                                                                                                      |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Store name · type                  | Lavash House (A) · Uzbek fast food (lavash, shawarma) · eat-in, takeout and delivery                                                       |
| Location · trade area              | Jinju, Gyeongsangnam-do, South Korea · near Gyeongsang National University (A) · university and residential area                           |
| Main customers                     | University students (20s), young workers, Uzbek and Central Asian workers, Korean customers who like fast food                             |
| Customer scale                     | About 90 daily customers on weekdays (A), 60% eat-in and takeout, 40% delivery (A) · whole-store decision                                  |
| Repeated decision · action options | How much frozen chicken to thaw and marinate every morning · 0 / 5 / 10 / 15 kg · frozen chicken is bought in bulk and always in stock (A) |
| Decision unit                      | Whole store                                                                                                                                |
| Gain and loss                      | More marinated chicken → more sales, but unsold marinated chicken spoils · too little → lost customers and lower reputation                |
| Decision cycle                     | One day (thaw and marinate every morning before opening)                                                                                   |
| Episode length                     | 90 days                                                                                                                                    |
| Success metric (draft)             | 90-day profit, with 5 or fewer stockout days                                                                                               |
| External factor candidates         | Weather · day of week · university calendar (exam period, vacation) · holidays (Seollal, Chuseok, Ramazon Hayit, Qurbon Hayit)             |
| Price · cost ratio                 | Average bill 8,000 KRW (A) · frozen chicken 8,000 KRW/kg (A) · 0.12 kg chicken per lavash (A) · total ingredient cost ratio 40% (A)        |

## 2 Reaction Rules

1. **Immediate effect — stockout:** chicken runs out during the day → customers who want lavash or shawarma (80% of customers, A) leave without buying → lost sales.
2. **Accumulating effect — marinated chicken stock and spoilage:** unsold marinated chicken stays in the fridge for the next day → marinated chicken older than 2 days (A) is thrown away → full cost lost. Frozen chicken keeps for months and is not part of the decision (A). Marinated stock range 0–30 kg; risky at 10 kg or more of 2-day-old chicken.
3. **Accumulating effect — reputation:** reputation 0–100, starts at 70 (A) → −8 on each stockout day, +1 on each normal day (A) → at 50 or below, daily customers ×0.85 and delivery app rating lower (A).
4. **Random factor — day of week and university calendar:** Friday ×1.2, Saturday ×1.3, Sunday ×1.1 (A) · exam period ×1.2 (late-night orders, A) · university vacation ×0.7 (A).
5. **Random factor — weather and holidays:** rain 1 mm or more → eat-in and takeout ×0.7 but delivery ×1.4 (A) · snow → eat-in and takeout ×0.6, delivery ×1.3 (A) · Seollal and Chuseok ×0.6 (students go home, A) · Ramazon Hayit and Qurbon Hayit ×1.5 (A). Source: Open-Meteo historical weather (Jinju), public holiday calendars.
6. **Random factor — chance:** daily customer number varies randomly around the expected value (Poisson distribution, A) · chicken per customer 0.10–0.15 kg (A).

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
| 2026-11-16 | Defined the store and customer reaction rules, including draft assumptions. | Establish the store model for the simulation design. | Store definition and reaction rules are documented for further design. |
