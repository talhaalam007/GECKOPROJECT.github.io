// =====================================================================
//  GeckoBot v2 - configuration.  Change numbers HERE, not in the code.
//  Everything you can tune on the robot itself (trims, directions) is
//  done from the phone page (Calibrate tab) and saved automatically.
// =====================================================================
#pragma once

// ---------- Optional PS4 controller (needs the Bluepad32 board package) ----------
// 0 = phone only (works with the normal ESP32 board package)  1 = PS4 + phone
#define USE_PS4 0

// ---------- WiFi access point the robot creates ----------
#define WIFI_NAME "GeckoBot"
#define WIFI_PASS ""                   // empty = open network (no password). Or 8+ characters.

// ---------- Pins (ESP32 DevKit, ESP-WROOM-32) ----------
// servo order everywhere: 0 FL shoulder, 1 FL elbow, 2 FR shoulder, 3 FR elbow,
//                         4 RL shoulder, 5 RL elbow, 6 RR shoulder, 7 RR elbow, 8 tail
static const int SERVO_PIN[9] = {13, 14, 16, 17, 18, 19, 23, 27, 32};
#define PIN_SDA 21
#define PIN_SCL 22
#define PIN_TRIG 25
#define PIN_ECHO 26
#define USE_RELAY 0        // FINAL build: no relay. "Servos ON/OFF" = PWM attached/detached; battery switch = hard power cut.
#define PIN_RELAY 4        // only if USE_RELAY 1: relay IN (low-level trigger), relay VCC -> ESP32 3V3: LOW = on, HIGH = off
#define PIN_LED 2          // on-board blue LED

// ---------- Tilt sensor ----------
// Mount the MPU6050 flat, chip side up, with its printed X arrow pointing FORWARD.
// If the slope reading lags or overshoots when you tilt the robot nose-up, change -1 to 1.
#define IMU_GYRO_SIGN -1.0f

// ---------- Servo pulse range ----------
#define US_PER_DEG 11.11f  // 2000 us over 180 deg
#define US_CENTER 1500     // pulse at 90 deg
#define US_MIN 500
#define US_MAX 2500

// ---------- Leg geometry (mm) - must match the CAD ----------
#define L1 58.0f           // shoulder axis -> elbow axis
#define L2 34.0f           // elbow axis -> ankle pin (foot sits flat right under the pin)
#define X_OFF 12.05f       // forearm / foot centre offset from the shoulder line

// ---------- Joint limits (deg) ----------
#define PSI_LIMIT 35.0f    // shoulder swing either way from straight out
#define ALPHA_MIN -5.0f    // elbow: foot inward
#define ALPHA_MAX 62.0f    // elbow: foot fully lifted / sitting
#define TAIL_LIMIT 30.0f
#define MAX_DEG_PER_S 300.0f   // speed cap - protects gears

// ---------- Posture ----------
#define ALPHA_STANCE 8.0f      // elbow angle while standing: small = less load on the SG90 elbows
#define ALPHA_SIT 60.0f        // elbow angle when sitting on the belly
#define ALPHA_LIFT 48.0f       // elbow angle at top of a step (~10 mm foot clearance)
#define ALPHA_PEEL 6.0f        // end of stance: foot unloads and slides outward before lifting (release)
#define ALPHA_TOUCH 3.0f       // land slightly outward, then pull inward (gecko preload)

// ---------- Gait (flat ground -> steep slope) ----------
#define STRIDE_FLAT 64.0f      // mm per cycle (shoulders swing about +-30 deg; CAD collision-checked to +-40)
#define STRIDE_CLIMB 36.0f
#define FREQ_FLAT 0.80f        // cycles per second
#define FREQ_CLIMB 0.45f
#define DUTY_TROT 0.55f
#define DUTY_CRAWL 0.75f
#define ATTACH_FRAC 0.13f      // first 13% of stance = attach + inward pull (Autumn et al. 2006)
#define DETACH_FRAC 0.25f      // last 25% of stance = peel
#define SLOPE_START 5.0f       // deg: traction adjustment starts
#define SLOPE_FULL 25.0f       // deg: full climbing settings
#define CLIMB_ON 8.0f          // climb mode switches on above this pitch
#define CLIMB_OFF 5.0f         // ...and off below this
#define POSTURE_SHIFT 6.0f     // mm: on slopes, front feet reach further forward, rear further back
#define TURN_GAIN 0.6f
#define TAIL_AMP 20.0f         // deg tail sway while walking (0 = off)

// ---------- Feedback thresholds ----------
#define SLIP_HIGH 0.25f        // slip above this for 2 cycles -> shorter stride
#define SLIP_LOW 0.10f         // slip below this for 5 cycles -> restore
#define STALL_AMPS 3.0f        // INA219 current meaning a jammed joint
#define STALL_MS 300
#define SUPPLY_MIN_V 6.6f      // 2 x 18650 pack (INA219 on the battery side): below this for 5 s -> sit down. (4xAA NiMH: use 4.4f)
#define SUPPLY_SAG_MIN_V 5.6f  // while servos pull current the pack sags; only below this counts as empty
#define SUPPLY_LOW_MS 5000     // must stay low this long (ignores short sags when servos pull hard)
#define LINK_TIMEOUT_MS 700    // no command from phone/controller -> stop walking
#define TRIAL_DIST_MM 500.0f   // a ramp trial ends after 0.5 m ...
#define TRIAL_MAX_S 60.0f      // ... or 60 s

// ---------- Logging ----------
#define LOG_HZ 20
#define LOG_ROWS 1800          // 90 s at 20 Hz
