# 03 Electronics and control

## Firmware: `firmware/GeckoBot/` (v6)
`GeckoBot.ino` (main loop, gait, IK, sensors, safety, web server), `config.h` (**all settings and pins**), `web_page.h` (phone UI).
Arduino IDE 2 → board **DOIT ESP32 DEVKIT V1** → library **ESP32Servo** → upload (115200; hold BOOT + tap EN if needed).

Changes in v6 vs v5:
* crawl footfall = lateral sequence `{0.5, 0.0, 0.75, 0.25}` (static margin ≥ 0, report §6.3);
* `USE_RELAY 0`: the relay is removed; Servos ON/OFF = PWM attach/detach.

| Mode | Meaning |
|---|---|
| OFF | servos limp (no PWM) |
| SIT | on the belly |
| STAND | standing |
| WALK | joystick / trial |
| CALIBRATE | per-joint TEST / FLIP / trim, SAVE |
| FREEZE | hold the pose |
| E-STOP | limp; POWER to restart |

Logs: `http://192.168.4.1/log.csv` (20 Hz, last trial) and `/trials.csv` (one row per trial).

## Tests: `tests/`
| Test | Checks |
|---|---|
| 01 Hello | board, upload, serial |
| 02 / 02b Relay | old relay build (historical) |
| 03 I2C scan / 03b Sensors live | finds 0x40 + 0x68; live tilt, V, I, distance |
| 04 MPU6050 | tilt, offset, gyro direction |
| 05 INA219 | battery voltage / current |
| 06 HC-SR04 | distance |
| 07 Servo centre | all servos to 1500 µs; type 0–8 to sweep one |
| 08 Servo order | wiggles each servo with its name |
| 09 Reset calibration + centre | wipes trims; centres from the same side (MG995 backlash) |
| 10 Voltmeter D33 | checks the XL4015 / L7805 outputs (3 equal resistors, ×3) |

## Wiring: `wiring/`
`Wiring_FINAL_XL4015.pdf`: power, pin map, connection table with tick boxes. `old_prototype_relay_MP1584/` holds the earlier relay + MP1584 layout (historical, for the iteration log).
