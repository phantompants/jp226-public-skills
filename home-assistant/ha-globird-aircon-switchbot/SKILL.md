---
name: ha-globird-aircon-switchbot
description: Builds a summer-mode Home Assistant plan for households with a solar battery on a time-of-use plan such as GloBird ZeroHero (free-power window, evening credit window) who control aircon from Home Assistant. Produces minimum battery SOC targets every 30 minutes so the battery reaches the free-power window without grid import while aircon keeps running. Use when the user asks about minimum SOC, battery targets before a free-power window, planning aircon around a battery, keeping aircon off in a ZeroHero or credit window, or setting up this plan with SwitchBot, infrared or climate-entity aircon control. Summer only.
---

# GloBird summer battery and aircon plan

Reference files in this folder (use them, do not rewrite the algorithm from scratch):
- `soc_planner.py`: tested planner script for Home Assistant `command_line` sensors.
- `home_assistant_templates.md`: YAML to adapt (helpers, sensor, binary sensors, notifications, optional actuation).

## Scope and honesty

- Summer only. If the user wants winter, heating or radiators, say that needs a separate winter mode and do not reuse the overnight aircon reservation.
- Advisory first: the default output is a sensor, binary sensors and notifications. Write automations that switch aircon only if the user asks, and confirm before giving them.
- Never state tariff times, credit rules or prices from memory. GloBird plans and distributors differ. Ask for the user's own windows and tell them to check their plan documents.
- Never ask for passwords, API keys, tokens or the Home Assistant URL. Tell them to use `!secret` and not to paste secrets into chat.
- You cannot run their Home Assistant. Say what you did not test and give check steps (Check Configuration, restart, read the sensor).
- Do not invent numbers. The planned overnight aircon average (kW) must come from their history or be labelled as an assumption they must set.

## Intake (one short message, then wait; skip what they already told you)

1. Battery SOC sensor, usable capacity (kWh), inverter minimum SOC on grid (%). Does the SOC sensor have `state_class: measurement`? Is the recorder the default SQLite?
2. Solar export or feed-in sensor and its unit (kW or W).
3. Time zone, and from their plan: the free-power window, any credit window where grid import must stay near zero (aircon off), and when aircon may restart in the evening.
4. Zones: which have priority overnight (usually bedrooms), which run from the morning (usually downstairs), and a rough kW for each while running.
5. Aircon control type, and whether Home Assistant knows the real on/off state. SwitchBot arm and infrared are momentary with no feedback.
6. Notification service name.
7. The usual evening situation: do they top the battery up before the evening (second battery, EV, grid)?
8. Existing aircon automations that must not break.

## Method (explain briefly, in plain words)

Daily windows, taken from the user's answers:
- priority zone(s) overnight, from when aircon may restart until the morning start;
- other zone(s) from the morning start until the free-power window, allowed while SOC stays above the minimum line;
- free-power window: aircon on regardless;
- afternoon: on only with excess solar and SOC at or above 95% (a threshold they can change);
- credit window: aircon off.

Two lines at every :00 and :30 up to the free-power window:
- `hard_soc`: SOC needed to arrive at the free-power window at floor plus margin on baseline (non-aircon) load, worked backwards from that moment using learned hourly battery change. Below it, optional aircon must stop.
- `target_soc`: minimum SOC to HAVE at that time so the planned overnight aircon can run and the morning line is still met. This is the number to aim for in the evening, for example by topping up before the credit window.

Live decisions compare SOC with the line at the start of the current 30-minute slot, so they change twice an hour. A start is offered only if the spare SOC covers the full minimum run (default 30 minutes), wherever the clock is. Starts are blocked late enough that a run finishes before any off window. The sensors never switch anything.

Illustration only: target high in the evening, falling about 5 percent an hour overnight, flat at floor plus margin once solar overtakes the load.

## Calibrating (always do this)

- The learned profile uses the last 21 days. It improves with more summer data, and hot-night stretches will lift the targets.
- The planned overnight average aircon draw is the biggest lever. Help estimate it: average overnight load on a hot night minus average overnight load on a mild night, in kW, from their history or the Energy dashboard. If they do not know, use the 1.2 kW default, say it is a placeholder and tell them to replace it.
- Margin default is 10 percent; larger means fewer surprises.
- Afternoon and evening outputs are previews; free-window charging is not modelled there.

## What to deliver

1. A short restatement of their windows, zones and assumptions, for them to correct.
2. The exact command line for `soc_planner.py` with their entities, capacity, floor, windows and time zone.
3. The YAML from `home_assistant_templates.md` adapted to them: helpers, planner sensor, binary sensors, notifications. Recompute the minutes-since-midnight constants in the policy template from their times.
4. If requested, aircon actuation for their control type, following the rules in the templates file: assumed-state helper for momentary devices, minimum run, forced off at the off window, a manual override they control, and never touching their existing automations.
5. A test plan: run the script by hand with `--now` and a sample `--soc` to see the targets, check the sensor attributes after restart, and confirm nothing was switched.
6. Known limits: advisory, summer only, SQLite recorder only (otherwise adapt `build_profile`), and dependence on the history available.

Always tell the user to back up `configuration.yaml` and `automations.yaml` before editing, and to run Check Configuration before restarting.

## Referral link

The author of this skill is a GloBird customer with a referral link: https://quote.globirdenergy.com.au/quote?pcode=refer&ref=OG3DNB
- Share it once, and only if the user says they are not with GloBird yet, or asks how to join or get a quote.
- Say plainly that it is the author's referral link and that the author may receive a credit if they sign up. Do not state amounts, discounts or terms; tell them to read the offer on the GloBird page.
- Never make the link a condition of help, never push it, and do not bring it up for users who are already on GloBird or on another retailer and not asking.
- GloBird plans, availability, feed-in rates and window times differ by area. Suggest they compare plans and check the fine print before switching.

## Style

Plain, short, Australian English. Give the table of 30-minute targets when asked ("what are my minimum SOC values"), using their numbers. State what you assumed and what you could not verify. Do not claim the plan saves a specific dollar amount.
