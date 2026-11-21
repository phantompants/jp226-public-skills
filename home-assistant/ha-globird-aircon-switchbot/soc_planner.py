#!/usr/bin/env python3
"""Summer battery planner for Home Assistant: minimum SOC targets every 30 minutes
from the evening to the start of the free-power window.

SUMMER MODE ONLY.  It reserves energy for overnight aircon; in winter (heaters,
radiators) the reservation is wrong and a separate winter mode is needed.

Daily policy it supports (aircon itself is controlled by you, or by your own automations):
  night-start .. morning-start   priority zone(s), usually bedrooms
  morning-start .. free-start    other zone(s), allowed while SOC stays above the minimum line
  free-start .. free-end         free power: aircon on regardless
  free-end .. off-end            only with excess solar and SOC >= surplus-soc
  off-start .. night-start       aircon off (e.g. a GloBird ZeroHero style credit window)
Every aircon run lasts at least --run-min minutes: a start is only offered when the
spare SOC covers the whole run, wherever the clock is.

Two lines per :00/:30 up to free-start:
  hard_soc    SOC needed to reach free-start at floor + margin on BASELINE load only.
              Below it, optional aircon must go off or the battery will hit the grid.
  target_soc  Minimum SOC to HAVE at that time so the planned overnight aircon can run
              and you still reach morning-start on the morning line.  From
              morning-start it equals hard_soc.

Reads hourly long-term statistics (mean/min/max) of your battery SOC sensor from the
Home Assistant SQLite recorder.  MariaDB/PostgreSQL users must adapt build_profile().

Prints one JSON object (for a Home Assistant command_line sensor).
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

SLOT_S = 1800
MIN_SAMPLES = 5
CACHE_MAX_AGE_S = 6 * 3600
CACHE_VERSION = 1
FULL_SOC = 99.0
START_BUFFER_PCT = 0.5
PCT_DEFAULT = 0.30     # lower percentile = more conservative
PCT_SOLAR = 0.25       # morning solar hours: sun varies, so be extra careful


# ----------------------------------------------------------------- profile --
def percentile(values, q):
    values = sorted(values)
    pos = q * (len(values) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


def build_profile(db_path, entity, tz, days, solar_hours):
    start = (datetime.now(tz) - timedelta(days=days)).astimezone(timezone.utc).timestamp()
    rows = None
    attempts = 6
    for attempt in range(attempts):          # the recorder DB is busy now and then
        con = None
        try:
            con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=20)
            row = con.execute("SELECT id FROM statistics_meta WHERE statistic_id = ?",
                              (entity,)).fetchone()
            if row is None:
                raise RuntimeError(f"{entity} has no long-term statistics (needs state_class: measurement)")
            rows = con.execute(
                "SELECT start_ts, mean, min, max FROM statistics WHERE metadata_id = ? "
                "AND start_ts >= ? AND mean IS NOT NULL AND min IS NOT NULL AND max IS NOT NULL "
                "ORDER BY start_ts", (row[0], start)).fetchall()
            break
        except sqlite3.DatabaseError:
            if attempt == attempts - 1:
                raise
            time.sleep(3)
        finally:
            if con is not None:
                con.close()

    stat = {int(ts): (float(m), float(lo), float(hi)) for ts, m, lo, hi in rows}
    deltas = {h: [] for h in range(24)}
    seen_days = set()
    for t, (_, lo, hi) in stat.items():
        before, after = stat.get(t - 3600), stat.get(t + 3600)
        if before is None or after is None or max(before[2], hi, after[2]) >= FULL_SOC:
            continue                          # full battery: change is capped, uninformative
        size = hi - lo                        # within-hour change; direction from neighbours
        delta = size if after[0] > before[0] else -size
        local = datetime.fromtimestamp(t, tz)
        deltas[local.hour].append(delta)
        seen_days.add(local.date().isoformat())

    night = [percentile(v, PCT_DEFAULT) for h, v in deltas.items()
             if len(v) >= MIN_SAMPLES and (h >= 21 or h <= 5)]
    fallback = sum(night) / len(night) if night else -2.0
    profile = {}
    for h in range(24):
        if len(deltas[h]) >= MIN_SAMPLES:
            profile[str(h)] = round(percentile(deltas[h], PCT_SOLAR if h in solar_hours else PCT_DEFAULT), 3)
        else:
            profile[str(h)] = round(fallback if (h >= 18 or h <= 6) else 0.0, 3)
    return {"v": CACHE_VERSION, "built": time.time(), "days": len(seen_days), "delta": profile}


def load_profile(cache, db_path, entity, tz, days, solar_hours, refresh):
    cached = None
    if cache.exists():
        try:
            cached = json.loads(cache.read_text())
        except (OSError, ValueError):
            cached = None
        if cached and cached.get("v") != CACHE_VERSION:
            cached = None
    if cached and not refresh and time.time() - cached.get("built", 0) < CACHE_MAX_AGE_S:
        return cached
    try:
        fresh = build_profile(db_path, entity, tz, days, solar_hours)
        cache.write_text(json.dumps(fresh))
        return fresh
    except Exception:
        if cached:
            return cached                     # stale beats nothing
        raise


# -------------------------------------------------------------------- plan --
def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            f = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + f * (ys[i] - ys[i - 1])
    return ys[-1]


def make_plan(c, now_ts, soc_now, delta):
    tz = c["tz"]
    wall = lambda d, h, m=0: datetime(d.year, d.month, d.day, h, m, tzinfo=tz).timestamp()
    hhmm = lambda ts: datetime.fromtimestamp(ts, tz).strftime("%H:%M")
    now = datetime.fromtimestamp(now_ts, tz)

    free_h, morning_h = c["free_start"], c["morning_start"]
    on_h, on_m = c["night_h"], c["night_m"]
    today_free = wall(now.date(), free_h)
    end_ts = today_free if now_ts < today_free else wall(now.date() + timedelta(days=1), free_h)
    end_date = datetime.fromtimestamp(end_ts, tz).date()
    low = min(c["floor"] + c["margin"], 100.0)
    ppk = 100.0 / (c["cap"] * c["eff"])                    # SOC % per kWh of extra load

    evening = end_date - timedelta(days=1)
    t_grid = wall(evening, on_h)                           # targets start on the hour
    t_on = wall(evening, on_h, on_m)                       # aircon allowed from here
    t_morning = wall(end_date, morning_h)
    night_start, morning_start = max(now_ts, t_on), max(now_ts, t_morning)

    slot0 = (now_ts // SLOT_S) * SLOT_S
    t, bounds = min(slot0, t_grid), []
    while t < end_ts:
        bounds.append(t)
        t += SLOT_S
    bounds.append(end_ts)
    i0 = bounds.index(slot0)

    d_slot = lambda a: delta[str(datetime.fromtimestamp(a, tz).hour)] * SLOT_S / 3600.0

    def night_cost(a):                                     # planned priority-zone SOC in the slot
        overlap = max(0.0, min(a + SLOT_S, t_morning) - max(a, t_on))
        return c["night_avg_kw"] * (overlap / 3600.0) * ppk

    hard, target = [low] * len(bounds), [low] * len(bounds)
    for i in range(len(bounds) - 2, -1, -1):
        hard[i] = clamp(hard[i + 1] - d_slot(bounds[i]), low, 100.0)
        target[i] = clamp(target[i + 1] - d_slot(bounds[i]) + night_cost(bounds[i]), low, 100.0)

    pts = [now_ts] + [b for b in bounds if b > now_ts]
    base = [clamp(soc_now, 0.0, 100.0)]
    for a, b in zip(pts, pts[1:]):
        base.append(clamp(base[-1] + d_slot(a) * (b - a) / SLOT_S, 0.0, 100.0))
    slack = lambda t: interp(pts, base, t) - low

    hard_slot, target_slot = hard[i0], target[i0]
    spare = soc_now - hard_slot
    plan_gap = soc_now - target_slot
    cost = lambda kw: kw * (c["run_min"] / 60.0) * ppk     # full minimum run, always

    # predicted trajectory if the spare is used: priority zone first, then the morning zone
    hours_night = max(0.0, (t_morning - night_start) / 3600.0)
    s1 = 0.0
    if hours_night > 0:
        probe = [night_start] + [b for b in bounds if b > night_start]
        s1 = min(max(0.0, min(slack(t) for t in probe)), c["night_avg_kw"] * hours_night * ppk)
    g = [morning_start] + [b for b in bounds if b > morning_start]
    suffix, run = [], float("inf")
    for t in reversed(g):
        run = min(run, slack(t) - s1)
        suffix.append(max(0.0, run))
    suffix.reverse()

    def spend1(t):
        if s1 <= 0 or t_morning <= night_start:
            return 0.0
        return s1 * clamp((t - night_start) / (t_morning - night_start), 0.0, 1.0)

    def spend2(t):
        if t <= morning_start:
            return 0.0
        return min(interp(g, suffix, t), c["day_kw"] * (t - morning_start) / 3600.0 * ppk)

    plan_pts = [base[i] - spend1(t) - spend2(t) for i, t in enumerate(pts)]

    rate, day_from = c["day_kw"] * ppk / 3600.0, None
    for s in g[:-1]:
        if s > morning_start and (s % SLOT_S):
            continue
        if all(s1 + rate * (t - s) <= slack(t) + 1e-9 for t in g if t >= s):
            day_from = s
            break

    night_window = now.hour >= on_h or now.hour < morning_h
    morning_window = morning_h <= now.hour < free_h
    in_window = night_window or morning_window
    aircon_night = night_window and (now_ts >= t_on or now.hour < morning_h)
    night_cost_pct, day_cost_pct = cost(c["night_kw"]), cost(c["day_kw"])
    night_ok = aircon_night and spare >= night_cost_pct + START_BUFFER_PCT
    day_ok = morning_window and spare >= day_cost_pct + START_BUFFER_PCT
    must_stop = (aircon_night or morning_window) and spare < 0

    if not in_window:
        status = "preview"        # afternoon/evening: free-window charging isn't modelled
    elif spare < 0:
        status = "short"
    elif night_window and plan_gap < 0:
        status = "squeezed"       # night aircon fine, but the morning share will shrink
    elif spare < max(night_cost_pct, day_cost_pct):
        status = "tight"
    else:
        status = "ok"

    exp_grid = round(interp(pts, base, t_grid), 1) if t_grid - 4 * 3600 <= now_ts < t_grid else None
    target_grid = round(target[bounds.index(t_grid)], 1) if t_grid in bounds else None
    trough = min(range(len(base)), key=lambda i: base[i])
    at = lambda xs, ys, b: round(interp(xs, ys, b), 1) if b >= slot0 else None
    slots = [{"time": hhmm(b), "target_soc": round(target[i], 1), "hard_soc": round(hard[i], 1),
              "baseline_soc": at(pts, base, b), "plan_soc": at(pts, plan_pts, b)}
             for i, b in enumerate(bounds)]
    day_kwh = spend2(end_ts) / ppk

    return {
        "status": status, "soc_now": round(soc_now, 1),
        "target_now_pct": round(target_slot, 1), "hard_now_pct": round(hard_slot, 1),
        "spare_now_pct": round(spare, 1), "spare_now_kwh": round(spare / ppk, 1),
        "plan_gap_pct": round(plan_gap, 1),
        "target_evening_pct": target_grid, "expected_evening_pct": exp_grid,
        "night_can_start": bool(night_ok), "day_can_start": bool(day_ok),
        "must_stop": bool(must_stop), "run_minutes": c["run_min"],
        "night_run_cost_pct": round(night_cost_pct, 1), "day_run_cost_pct": round(day_cost_pct, 1),
        "base_trough_pct": round(base[trough], 1),
        "base_trough_time": "now" if trough == 0 else hhmm(pts[trough]),
        "plan_end_pct": round(plan_pts[-1], 1),
        "night_planned_kwh": round(c["night_avg_kw"] * hours_night, 1),
        "day_kwh": round(day_kwh, 1),
        "day_hours": round(day_kwh / c["day_kw"], 1) if c["day_kw"] > 0 else 0.0,
        "day_from": hhmm(day_from) if day_from is not None else None,
        "horizon_end": hhmm(end_ts), "slots": slots,
    }


# --------------------------------------------------------------------- cli --
def num(text, default):
    try:
        v = float(text)
        return v if v == v else default
    except (TypeError, ValueError):
        return default


def hm(text, default):
    m = re.fullmatch(r"(\d{1,2}):?(\d{2})?", text or "")
    return (int(m.group(1)), int(m.group(2) or 0)) if m else default


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--soc", default="", help="live battery SOC %%")
    ap.add_argument("--soc-entity", default="sensor.battery_soc", help="SOC entity with long-term statistics")
    ap.add_argument("--floor", default="10", help="battery minimum SOC when on grid, %%")
    ap.add_argument("--margin", default="10", help="safety margin above the floor, %%")
    ap.add_argument("--cap", default="10", help="usable battery capacity, kWh")
    ap.add_argument("--eff", default="0.92", help="battery+inverter round trip factor")
    ap.add_argument("--night-start", default="21:05", help="aircon allowed again after the off window")
    ap.add_argument("--morning-start", default="6", help="hour the morning zone starts")
    ap.add_argument("--free-start", default="12", help="hour the free-power window starts")
    ap.add_argument("--night-kw", default="2.0", help="priority zone load while running, kW")
    ap.add_argument("--night-avg-kw", default="1.2", help="planned AVERAGE priority-zone draw overnight, kW (calibrate!)")
    ap.add_argument("--day-kw", default="3.5", help="morning zone load while running, kW")
    ap.add_argument("--run-min", default="30", help="minimum aircon run, minutes")
    ap.add_argument("--tz", default="Australia/Sydney")
    ap.add_argument("--days", default="21", help="days of history to learn from")
    ap.add_argument("--db", default="/config/home-assistant_v2.db")
    ap.add_argument("--cache-dir", default=str(Path(__file__).resolve().parent))
    ap.add_argument("--now", default="", help="ISO local time, for testing")
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()

    tz = ZoneInfo(a.tz)
    soc = num(a.soc, float("nan"))
    if soc != soc:
        print(json.dumps({"status": "no_soc", "base_trough_pct": None}))
        return
    night_h, night_m = hm(a.night_start, (21, 5))
    c = {
        "tz": tz, "floor": num(a.floor, 10.0), "margin": num(a.margin, 10.0),
        "cap": num(a.cap, 10.0), "eff": num(a.eff, 0.92),
        "night_h": night_h, "night_m": night_m,
        "morning_start": int(num(a.morning_start, 6)), "free_start": int(num(a.free_start, 12)),
        "night_kw": num(a.night_kw, 2.0), "night_avg_kw": num(a.night_avg_kw, 1.2),
        "day_kw": num(a.day_kw, 3.5), "run_min": num(a.run_min, 30.0),
    }
    now_ts = datetime.fromisoformat(a.now).replace(tzinfo=tz).timestamp() if a.now else time.time()
    cache = Path(a.cache_dir) / ("soc_profile_" + re.sub(r"\W", "_", a.soc_entity) + ".json")
    try:
        profile = load_profile(cache, Path(a.db), a.soc_entity, tz, int(num(a.days, 21)),
                               range(c["morning_start"], c["free_start"]), a.refresh)
    except Exception as exc:  # noqa: BLE001 - tell HA instead of crashing
        print(json.dumps({"status": "no_profile", "error": str(exc)[:200], "base_trough_pct": None}))
        return
    result = make_plan(c, now_ts, soc, profile["delta"])
    result["profile_days"] = profile["days"]
    result["updated"] = datetime.fromtimestamp(now_ts, tz).strftime("%Y-%m-%d %H:%M")
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
