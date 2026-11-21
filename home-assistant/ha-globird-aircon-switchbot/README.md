# Home Assistant GloBird Aircon and Battery Plan (SwitchBot, infrared or climate control)

A skill for an AI assistant (Claude or ChatGPT) that helps you set up **minimum battery SOC targets every 30 minutes** in Home Assistant. The targets make sure a solar battery reaches the free-power window without buying grid power, while the aircon keeps running when you want it.

It is built for households on a time-of-use plan such as GloBird ZeroHero, with a free-power window and an evening credit window where grid import has to stay near zero.

> **Summer mode only.** It reserves battery energy for overnight cooling. If you heat with radiators or heaters in winter, the overnight reservation is wrong. A winter mode is not written yet.

## The problem

You want the battery as empty as possible when free power starts, so the free window refills it. But if it runs out first, you pay for grid power. Aircon makes this hard because it is the biggest optional load, it needs to run overnight and from the morning, and you must keep it off through the evening credit window.

The skill answers one question: **what is the lowest SOC I can have at each half hour and still reach the free window on battery?**

## What it does

The assistant interviews you, then generates the Home Assistant configuration for your own battery, plan windows and aircon:

- A **planner sensor** that publishes a minimum SOC target every 30 minutes up to the free-power window.
- **Advisory binary sensors**: OK to start (priority zone), OK to start (morning zone), must stop, and aircon allowed now.
- **Notifications**: an evening summary, and a "turn aircon off" alert.
- Optionally, **aircon switching** for your control type, only if you ask for it.

By default nothing is switched. It tells you; you decide.

## The daily policy

This is the author's example. Your times come from your own plan documents.

```
21:05 ──────────── 06:00 ───────── 12:00 ─── 15:00 ───── 17:55 ──── 21:05
 priority zone       morning zone     FREE      solar       OFF
 (bedrooms)          (downstairs)     POWER     surplus     (credit
 target SOC rule     above minimum    aircon    SOC >= 95%  window)
                     SOC line         always on and exporting
```

| Window | Rule |
|---|---|
| Aircon restart to morning start | Priority zone (usually bedrooms). Allowed until SOC falls to the hard floor. |
| Morning start to free window | Other zone (usually downstairs). Allowed while SOC stays above the minimum line. |
| Free-power window | Aircon on regardless. |
| After the free window, to the off window | Only with excess solar and SOC at or above 95%. |
| Evening credit window | Aircon off. |

Every aircon run lasts at least **30 minutes**, wherever the clock is. A start is only offered if the spare SOC covers the whole run, and starts are blocked late enough that a run finishes before the off window.

## How it works

The planner reads your battery's SOC history from the Home Assistant recorder and learns how the SOC normally changes in each hour of the day on baseline (non-aircon) load, using a cautious percentile. Morning solar hours use an extra cautious percentile because the sun varies.

It then builds two lines at every :00 and :30:

| Line | Meaning |
|---|---|
| `hard_soc` | The SOC needed to arrive at the free window at **floor + margin** on baseline load only, worked backwards from that moment. Below it, optional aircon must stop or the battery will hit the grid. |
| `target_soc` | The minimum SOC to **have** at that time so the planned overnight aircon can run **and** the morning line is still met. This is the number to aim for in the evening, for example by topping the battery up before the credit window. |

From the morning start onwards the two lines are the same.

Live decisions (every 5 minutes) compare your SOC with the line at the **start of the current 30-minute slot**, so the answer changes twice an hour instead of flickering.

### Example output

A 42 kWh battery, 10% floor, 10% margin, aircon allowed from 21:05, free window at 12:00, and 1.2 kW planned average overnight draw:

| Time | Minimum target | Hard floor |
|---|---|---|
| 21:00 | 70% | 42% |
| 22:00 | 63% | 38% |
| 00:00 | 53% | 34% |
| 03:00 | 37% | 28% |
| 06:00 | 22% | 22% |
| 07:00 to 12:00 | 20% | 20% |

These are illustrations for one battery, not promises. Yours depend on your capacity, your load and your history.

## Install

### Claude

Copy this folder to your skills directory so that `SKILL.md` sits in a folder named `ha-globird-aircon-switchbot/`. The folder contains:

| File | Purpose |
|---|---|
| `SKILL.md` | The skill: when to use it, the interview, the method, what to deliver. |
| `soc_planner.py` | The planner script that runs inside Home Assistant. |
| `home_assistant_templates.md` | YAML to adapt: helpers, sensor, binary sensors, notifications, optional actuation. |

### ChatGPT

1. Create a custom GPT.
2. Paste the body of `SKILL.md` (everything after the frontmatter) into the Instructions box. It is about 6,500 characters, under ChatGPT's 8,000 character limit for custom GPT instructions.
3. Upload `soc_planner.py` and `home_assistant_templates.md` as Knowledge.

### Then

Start a chat and say something like:

- "Set up a summer battery plan for my Home Assistant."
- "What are my minimum SOC values from 21:00?"
- "Plan my aircon around the battery so it reaches my free-power window."

## Requirements

- Home Assistant with the default **SQLite** recorder. MariaDB and PostgreSQL users need to adapt `build_profile()`.
- A battery SOC sensor with `state_class: measurement`, so it has long-term statistics.
- `python3` available to Home Assistant's `command_line` integration.
- A few days of SOC history at least; around three weeks is better.
- Optional: a grid export sensor (for the afternoon solar-surplus rule) and a notification service.

## Running the planner by hand

```bash
python3 soc_planner.py --soc 71 --soc-entity sensor.my_battery_soc --cap 42 \
  --now 2026-11-22T21:10 --db /config/home-assistant_v2.db
```

| Option | Default | Meaning |
|---|---|---|
| `--soc` | required | Live battery SOC, % |
| `--soc-entity` | `sensor.battery_soc` | SOC entity with long-term statistics |
| `--floor` | 10 | Inverter minimum SOC on grid, % |
| `--margin` | 10 | Safety margin above the floor, % |
| `--cap` | 10 | Usable battery capacity, kWh |
| `--eff` | 0.92 | Battery plus inverter round-trip factor |
| `--night-start` | 21:05 | When aircon may restart after the off window |
| `--morning-start` | 6 | Hour the morning zone starts |
| `--free-start` | 12 | Hour the free-power window starts |
| `--night-kw` | 2.0 | Priority zone load while running, kW |
| `--night-avg-kw` | 1.2 | **Planned average** priority-zone draw overnight, kW |
| `--day-kw` | 3.5 | Morning zone load while running, kW |
| `--run-min` | 30 | Minimum aircon run, minutes |
| `--tz` | Australia/Sydney | Time zone |
| `--days` | 21 | Days of history to learn from |
| `--db` | `/config/home-assistant_v2.db` | Recorder database |
| `--now` | now | ISO local time, for testing |
| `--refresh` | off | Rebuild the learned profile now |

The output is one JSON line. The `slots` list holds `time`, `target_soc`, `hard_soc`, `baseline_soc` (aircon off) and `plan_soc` (aircon uses the spare) for every 30 minutes.

## Calibrate it

**The planned overnight average draw is the biggest lever, and the 1.2 kW default is only a placeholder.** To estimate yours, take your average overnight load on a hot night and subtract your average overnight load on a mild night. The assistant will walk you through it.

The learned profile improves with more summer data, and a run of hot nights will lift the targets.

## Limitations

- **Summer only.** There is no winter or heating mode yet.
- **Advisory by default.** The sensors never switch anything. The skill writes aircon automations only if you ask.
- **Aircon start is inferred.** If you switch aircon by hand, the planner cannot see when it started. The "turn aircon off" alert waits until 30 minutes after the "ok to start" sensors last changed, so it should not cut a run short, but it is a heuristic.
- **Afternoon and evening are previews.** Free-window charging is not modelled before the evening, so outputs between the free window and about 21:00 are indicative only.
- **Momentary controllers have no feedback.** SwitchBot arms and infrared blasters need an assumed-state helper, and a wrong assumption swaps on and off.
- **Not tested in your house.** It was tested against one real battery history, and the assistant's behaviour in ChatGPT or Claude has not been tested with other users.
- **Tariff details are yours to check.** The skill is told not to state GloBird windows, credits or prices from memory. Plans and distributors differ, so read your own plan documents.

## Safety

- Never paste passwords, API keys or tokens into a chat. Use `!secret` in Home Assistant.
- Back up `configuration.yaml` and `automations.yaml` before editing.
- Run **Developer Tools, Check Configuration** before you restart Home Assistant.
- Keep a manual way to override any automation that switches aircon.

## Referral link

The author is a GloBird customer. If you are not with GloBird yet, this is their referral link, and they may receive a credit if you sign up:

[Get a GloBird quote (author's referral link)](https://quote.globirdenergy.com.au/quote?pcode=refer&ref=OG3DNB)

Read the offer on GloBird's page, and compare plans and availability for your area before switching. The skill never requires the link, and the assistant only mentions it to people who are not with GloBird or ask how to join.

## Licence

No licence has been chosen yet. Add one before you publish this publicly.
