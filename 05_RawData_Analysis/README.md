# 05 Raw data and analysis

| File | What |
|---|---|
| `raw/bench_log_2026-11-30.txt` | Serial log (~4 300 lines) from the bench/walking tests: voltage, current, tilt, distance. Unedited. |
| `raw/serial_log_2026-11-28.txt` | Earlier bring-up serial log. Unedited. |
| `calcs.py` → `calcs.json`, `figures/` | All report analyses: mass, ramp FBD and friction, joint torque, kinematics, gait diagram, static stability margin, supply sag fit, control diagram. `python calcs.py` |
| `analyze_trials.py` | Statistics for the validation trials: `python analyze_trials.py trials/trials.csv P1` (n, success, mean, SD, 95 % CI, delta % vs baseline, box plots). |
| `trials/` | Trial plan (alternated blocks) and empty templates. Put the `trials.csv` and `trial_N_log.csv` files downloaded from the robot (phone page → Trials tab, or `http://192.168.4.1/trials.csv` and `/log.csv`) in here **unchanged**. |

**Rule (brief hold point H3):** never edit raw files. A configuration change after validation needs new, labelled trials.
