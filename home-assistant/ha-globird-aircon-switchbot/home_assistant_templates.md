# Home Assistant templates (summer battery + aircon plan)

Replace every `UPPER_CASE` placeholder from the user's answers. Check each time window against the
user's own tariff documents; never assume them. Times below use the author's example:
priority zone 21:05-06:00, morning zone 06:00-12:00, free power 12:00-15:00, solar-surplus window
15:00-17:55 (SOC >= 95%), aircon off 17:55-21:05.

Minutes since midnight used in the policy template: 21:05 = 1265, 06:00 = 360, 12:00 = 720,
15:00 = 900, 17:55 = 1075, latest start before the off window = 1075 - run minutes = 1045.
Recompute these for the user's times.

Files: put `soc_planner.py` in `/config/scripts/`. HA must use the default SQLite recorder and the
battery SOC sensor must have `state_class: measurement` (so it has long-term statistics).

## 1. Helpers (`input_number.yaml`, then `input_number: !include input_number.yaml`)

```yaml
  summer_plan_margin_pct:
    name: Summer Plan Safety Margin
    unit_of_measurement: "%"
    min: 0
    max: 20
    step: 1
    initial: 10
  summer_plan_night_avg_kw:
    name: Summer Plan Priority Zone Average (night)
    unit_of_measurement: kW
    min: 0
    max: 6
    step: 0.1
    initial: 1.2        # CALIBRATE from the user's own summer history, do not guess
  summer_plan_night_kw:
    name: Summer Plan Priority Zone Load (running)
    unit_of_measurement: kW
    min: 0.5
    max: 8
    step: 0.1
    initial: 2.0
  summer_plan_day_kw:
    name: Summer Plan Morning Zone Load (running)
    unit_of_measurement: kW
    min: 0.5
    max: 12
    step: 0.1
    initial: 3.5
  summer_plan_min_run_minutes:
    name: Summer Plan Minimum Aircon Run
    unit_of_measurement: min
    min: 10
    max: 90
    step: 5
    initial: 30
```

`initial:` resets the value on restart; remove it once the user has tuned them in the UI.

## 2. Planner sensor (`configuration.yaml`, add to an existing `command_line:` list or create one)

```yaml
command_line:
  - sensor:
      name: Summer SOC Plan
      unique_id: summer_soc_plan
      command: >-
        python3 /config/scripts/soc_planner.py
        --soc {{ states('BATTERY_SOC_SENSOR') }}
        --soc-entity BATTERY_SOC_SENSOR
        --floor {{ states('BATTERY_MIN_SOC_SENSOR_OR_NUMBER') }}
        --cap USABLE_KWH
        --margin {{ states('input_number.summer_plan_margin_pct') }}
        --night-kw {{ states('input_number.summer_plan_night_kw') }}
        --night-avg-kw {{ states('input_number.summer_plan_night_avg_kw') }}
        --day-kw {{ states('input_number.summer_plan_day_kw') }}
        --run-min {{ states('input_number.summer_plan_min_run_minutes') }}
        --night-start 21:05 --morning-start 6 --free-start 12
        --tz Australia/Sydney
      command_timeout: 60
      scan_interval: 300
      unit_of_measurement: "%"
      value_template: >-
        {{ value_json.base_trough_pct if value_json.base_trough_pct is not none else 'unknown' }}
      json_attributes:
        - status
        - soc_now
        - target_now_pct
        - hard_now_pct
        - spare_now_pct
        - spare_now_kwh
        - plan_gap_pct
        - target_evening_pct
        - expected_evening_pct
        - night_can_start
        - day_can_start
        - must_stop
        - run_minutes
        - night_run_cost_pct
        - day_run_cost_pct
        - base_trough_pct
        - base_trough_time
        - plan_end_pct
        - night_planned_kwh
        - day_kwh
        - day_hours
        - day_from
        - horizon_end
        - slots
        - profile_days
        - updated
        - error
```

`slots` is the answer the user asked for: a list with `time`, `target_soc`, `hard_soc`,
`baseline_soc` (aircon off) and `plan_soc` (aircon uses the spare) every 30 minutes.

## 3. Advisory binary sensors (`template:`)

```yaml
template:
  - binary_sensor:
      - name: Summer Night Aircon OK to Start
        unique_id: summer_night_aircon_ok_to_start
        availability: "{{ states('sensor.summer_soc_plan') not in ['unknown', 'unavailable'] }}"
        state: "{{ state_attr('sensor.summer_soc_plan', 'night_can_start') | bool(false) }}"
      - name: Summer Morning Aircon OK to Start
        unique_id: summer_day_aircon_ok_to_start
        availability: "{{ states('sensor.summer_soc_plan') not in ['unknown', 'unavailable'] }}"
        state: "{{ state_attr('sensor.summer_soc_plan', 'day_can_start') | bool(false) }}"
      - name: Summer Aircon Must Stop
        unique_id: summer_aircon_must_stop
        device_class: problem
        availability: "{{ states('sensor.summer_soc_plan') not in ['unknown', 'unavailable'] }}"
        state: "{{ state_attr('sensor.summer_soc_plan', 'must_stop') | bool(false) }}"
      - name: Summer Aircon Allowed Now
        unique_id: summer_aircon_allowed_now
        state: >-
          {% set m = now().hour * 60 + now().minute %}
          {% set stop = state_attr('sensor.summer_soc_plan', 'must_stop') | bool(false) %}
          {% if m >= 1265 or m < 720 %}
            {{ not stop }}
          {% elif m < 900 %}
            true
          {% elif m < 1075 %}
            {{ states('BATTERY_SOC_SENSOR') | float(0) >= 95 and
               states('GRID_EXPORT_POWER_SENSOR_KW') | float(0) > 0.3 }}
          {% else %}
            false
          {% endif %}
        attributes:
          start_ok: >-
            {% set m = now().hour * 60 + now().minute %}
            {% if 1045 <= m < 1265 %}false{% else %}true{% endif %}
          window: >-
            {% set m = now().hour * 60 + now().minute %}
            {% if m >= 1265 or m < 360 %}night_priority
            {% elif m < 720 %}morning_min_soc
            {% elif m < 900 %}free_power
            {% elif m < 1075 %}solar_surplus
            {% else %}credit_window_off{% endif %}
```

Check the grid export sensor's unit (kW vs W) and adjust the 0.3 threshold.

## 4. Advisory notifications (`automations.yaml`)

```yaml
- id: summer_plan_evening_summary
  alias: Summer Plan - Evening Summary
  triggers:
    - trigger: time
      at: '21:00:00'
  actions:
    - action: homeassistant.update_entity
      target:
        entity_id: sensor.summer_soc_plan
    - delay: 00:00:15
    - action: notify.NOTIFY_SERVICE
      data:
        title: Overnight battery plan
        message: >-
          SOC {{ state_attr('sensor.summer_soc_plan', 'soc_now') }}%, target
          {{ state_attr('sensor.summer_soc_plan', 'target_now_pct') }}%, hard floor
          {{ state_attr('sensor.summer_soc_plan', 'hard_now_pct') }}%
          ({{ state_attr('sensor.summer_soc_plan', 'status') }}).
  mode: single
- id: summer_plan_must_stop
  alias: Summer Plan - Turn Aircon Off
  triggers:
    - trigger: state
      entity_id: binary_sensor.summer_aircon_must_stop
      to: 'on'
      for:
        minutes: 5
  actions:
    # a run lasts at least the minimum run: hold the alert until 30 minutes after the
    # "ok to start" sensors last changed (they flip off when a run starts and drains the spare)
    - wait_template: >-
        {{ is_state('binary_sensor.summer_aircon_must_stop', 'off') or
           ((now() - states.binary_sensor.summer_night_aircon_ok_to_start.last_changed).total_seconds() >= 1800 and
            (now() - states.binary_sensor.summer_morning_aircon_ok_to_start.last_changed).total_seconds() >= 1800) }}
      timeout: '00:35:00'
      continue_on_timeout: true
    - condition: state
      entity_id: binary_sensor.summer_aircon_must_stop
      state: 'on'
    - action: notify.NOTIFY_SERVICE
      data:
        title: Turn aircon off - battery below minimum
        message: >-
          SOC {{ state_attr('sensor.summer_soc_plan', 'soc_now') }}% is below the
          {{ state_attr('sensor.summer_soc_plan', 'hard_now_pct') }}% needed to reach the free-power window.
  mode: single
```

## 5. Optional: switching the aircon (only if the user asks, and confirm first)

The sensor above is advisory. Actuation depends on how the aircon is controlled:

| Control                                        | Pattern                                                                 | Watch out for                                                                                                                                                                                |
| ---------------------------------------------- | ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| SwitchBot arm pressing the remote              | `switch.turn_on` on the SwitchBot press entity                        | It is a momentary toggle with no feedback: keep an `input_boolean` tracking the assumed state and flip it on every press, otherwise on and off swap round. Verify with a power-draw check. |
| Infrared blaster (Broadlink, ESPHome, SmartIR) | `remote.send_command` or the SmartIR `climate` entity               | IR has no feedback either; same assumed-state helper.                                                                                                                                        |
| Native or cloud `climate` entity             | `climate.turn_on` / `climate.turn_off`, `climate.set_temperature` | Cloud integrations can lag; confirm with the entity state.                                                                                                                                   |
| Smart plug                                     | `switch.turn_on/off`                                                  | Only valid if the unit restarts in the right mode after power loss.                                                                                                                          |

Rules for any actuating automation:

- Never start unless `binary_sensor.summer_*_ok_to_start` is on and `start_ok` is true.
- Once on, keep it on for the minimum run (`delay` of the run length) before any stop.
- Force off at the start of the credit/off window (17:55 in the example), even though starts are
  blocked from 1045 minutes so a minimum run always finishes first.
- Provide a manual override that the user controls (for example, an input_boolean that disables the
  automation). Do not remove the user's existing automations.
- Back up `automations.yaml` and `configuration.yaml` before editing, and tell the user to run
  Developer Tools > Check Configuration, then restart.
