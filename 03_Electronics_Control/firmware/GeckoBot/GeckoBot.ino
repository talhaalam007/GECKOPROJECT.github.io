// =====================================================================
//  GeckoBot v2  -  ESP32 firmware
//  MEC482 L3 gecko-inspired adaptive-traction crawler
//
//  4x MG995 shoulders (swing), 4x SG90 elbows (lift), 1x SG90 tail
//  Sensors: MPU6050 (slope), INA219 (servo current/voltage/energy),
//           HC-SR04 (distance travelled -> speed and slip)
//  Control: phone web page (WiFi "GeckoBot", open 192.168.4.1)
//           optional PS4 controller (set USE_PS4 1 in config.h)
//  Servo power: XL4015 buck at 6.0 V, always live when the battery switch is on. "Servos OFF" = PWM detached (limp).
//  (Optional relay: set USE_RELAY 1 in config.h.)
// =====================================================================
#include <Arduino.h>
#include "esp_system.h"
#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <LittleFS.h>
#include <ESP32Servo.h>
#include "config.h"
#include "web_page.h"
#if USE_PS4
#include <Bluepad32.h>
#endif

// ------------------------------------------------------------------ state
enum Mode { M_OFF, M_SIT, M_STAND, M_WALK, M_CAL, M_FREEZE, M_ESTOP };
const char *MODE_NAME[] = {"OFF", "SIT", "STAND", "WALK", "CALIBRATE", "FREEZE", "E-STOP"};
Mode mode = M_OFF;

Servo servo[9];
float trimDeg[9] = {0};          // per-servo trim, saved
int8_t dirSign[9] = {-1, 1, 1, 1, -1, 1, 1, 1, 1};   // per-servo direction, saved (verify on Calibrate page)
float jointCmd[9] = {0};         // commanded joint angle (deg, 0 = neutral)
float jointNow[9] = {0};         // slew-limited angle actually sent
float calAngle[9] = {0};         // angles requested on the Calibrate page
float slewDegPerS = 60;
bool servosAttached = false;
bool relayOn = false;

// leg table: 0 FL, 1 FR, 2 RL, 3 RR
const int8_t LEG_SIDE[4] = {1, -1, 1, -1};     // +1 left, -1 right
const int8_t LEG_FRONT[4] = {1, 1, -1, -1};    // +1 front, -1 rear
const float TROT_OFF[4] = {0.0f, 0.5f, 0.5f, 0.0f};
const float CRAWL_OFF[4] = {0.5f, 0.0f, 0.75f, 0.25f};   // lateral-sequence walk LH -> LF -> RH -> RF (static margin >= 0, see report)

// commands
float cmdV = 0, cmdTurn = 0;     // -1..1
uint32_t lastCmdMs = 0;
bool autoTraction = true;
int gaitManual = -1;             // -1 auto, 0 trot, 1 crawl
bool tailOn = false;   // tail sway OFF by default - switch on with the TAIL button once the tail is straight and quiet
int padLabel = 0;                // 0 P0 hard, 1 P1 flat, 2 P2 lamellae, 3 P2-R reversed
const char *PAD_NAME[] = {"P0", "P1", "P2", "P2R"};
bool peelOn = true;              // release move at end of stance (ON/OFF experiment)
float speedScale = 1.0f;

// gait state
float phase = 0, blend = 0, amp = 0, dutyNow = DUTY_TROT;
float slipScale = 1.0f, slipPreload = 0.0f;
int slipHigh = 0, slipLow = 0;
uint32_t pauseUntil = 0;
bool climbMode = false;
float slopeT = 0;
uint32_t cycles = 0;

// sensors
float pitch = 0, roll = 0, pitchZero = 0, rollZero = 0, gyroBiasY = 0, gyroBiasX = 0;
float pitchSlow = 0;   // pitch averaged over ~1.5 s: used for climb decisions so walking vibration can't fake a slope
bool imuOk = false, inaOk = false;
float busV = 0, amps = 0, watts = 0, energyJ = 0, maxAmps = 0;
volatile uint32_t echoStart = 0, echoUs = 0; volatile bool echoNew = false;
float distMm = -1, distHist[5] = {-1, -1, -1, -1, -1};
int distIdx = 0;
float speedMms = 0, slipNow = 0, slipAvg = 0;
float distAtCycle = -1;
uint32_t stallSince = 0; int stallCount = 0; uint32_t lastStallMs = 0;
String msg = "Press POWER to switch on the servos";

// trial + logging
struct LogRow { uint32_t t; int16_t cmdV, cmdT, stride10, freq100, duty100, blend100, pitch10, roll10, slip100, mA, cV, dist; float energy; uint8_t mode, climb; };
LogRow *logBuf = nullptr; int logCount = 0;
bool trialOn = false; int trialNo = 0;
uint32_t trialStartMs = 0; float trialStartDist = -1, trialStartE = 0, trialSlipSum = 0, trialPitchSum = 0; int trialSlipN = 0, trialPitchN = 0, trialStalls = 0;
String lastSummary = "";

WebServer server(80);
Preferences prefs;

// ------------------------------------------------------------------ helpers
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
static inline float lerpf(float a, float b, float t) { return a + (b - a) * t; }
static inline float wrap01(float x) { x = fmodf(x, 1.0f); return x < 0 ? x + 1.0f : x; }
static inline float wrapHalf(float x) { x = wrap01(x + 0.5f) - 0.5f; return x; }

// ------------------------------------------------------------------ settings
void loadSettings() {
  prefs.begin("gecko", true);
  if (prefs.getBytesLength("trim") == sizeof(trimDeg)) prefs.getBytes("trim", trimDeg, sizeof(trimDeg));
  if (prefs.getBytesLength("dir") == sizeof(dirSign)) prefs.getBytes("dir", dirSign, sizeof(dirSign));
  pitchZero = prefs.getFloat("pz", 0); rollZero = prefs.getFloat("rz", 0);
  trialNo = prefs.getInt("trial", 0);
  prefs.end();
}
void saveSettings() {
  prefs.begin("gecko", false);
  prefs.putBytes("trim", trimDeg, sizeof(trimDeg)); prefs.putBytes("dir", dirSign, sizeof(dirSign));
  prefs.putFloat("pz", pitchZero); prefs.putFloat("rz", rollZero);
  prefs.putInt("trial", trialNo);
  prefs.end();
}

// ------------------------------------------------------------------ power + servos
void relaySet(bool on) {
  // Relay board powered from 3V3 (low-level trigger): LOW = ON, HIGH = OFF (tested on your board)
#if USE_RELAY
  pinMode(PIN_RELAY, OUTPUT); digitalWrite(PIN_RELAY, on ? LOW : HIGH);
  if (on != relayOn) Serial.println(on ? ">> RELAY ON (servo power connected)" : ">> RELAY OFF (servo power cut)");
#else
  if (on != relayOn) Serial.println(on ? ">> SERVOS ON (PWM attached)" : ">> SERVOS OFF (PWM detached - servos go limp)");
#endif
  relayOn = on;
}
void attachServos() {
  if (servosAttached) return;
  for (int i = 0; i < 9; i++) { servo[i].setPeriodHertz(50); servo[i].attach(SERVO_PIN[i], US_MIN, US_MAX); }
  servosAttached = true;
}
void detachServos() {
  if (!servosAttached) return;
  for (int i = 0; i < 9; i++) servo[i].detach();
  servosAttached = false;
}
void writeServo(int i, float deg) {
  float us = US_CENTER + dirSign[i] * (deg + trimDeg[i]) * US_PER_DEG;
  servo[i].writeMicroseconds((int)clampf(us, US_MIN, US_MAX));
}
float jointLimit(int i, float a) {
  if (i == 8) return clampf(a, -TAIL_LIMIT, TAIL_LIMIT);
  if (i % 2 == 0) return clampf(a, -PSI_LIMIT, PSI_LIMIT);
  return clampf(a, ALPHA_MIN, ALPHA_MAX);
}
void sitPose() { for (int l = 0; l < 4; l++) { jointCmd[2 * l] = 0; jointCmd[2 * l + 1] = ALPHA_SIT; } jointCmd[8] = 0; }

void powerOn() {
  if (relayOn) return;
  sitPose();
  for (int i = 0; i < 9; i++) jointNow[i] = jointCmd[i];
  relaySet(true);
  delay(50);
  for (int i = 0; i < 9; i++) {          // start the servos ONE AT A TIME: a small current spike each,
    servo[i].setPeriodHertz(50);          // instead of one huge spike that can restart the ESP32
    servo[i].attach(SERVO_PIN[i], US_MIN, US_MAX);
    writeServo(i, jointNow[i]);
    delay(250);
  }
  servosAttached = true;
  mode = M_SIT; slewDegPerS = 60; msg = "Servos ON - sitting. Press STAND.";
}
void powerOff(const char *why) {
  relaySet(false); delay(20); detachServos();
  mode = M_OFF; cmdV = cmdTurn = 0; amp = 0;
  if (trialOn) { trialOn = false; }
  msg = why;
}
void eStop(const char *why) { powerOff(why); mode = M_ESTOP; }

// ------------------------------------------------------------------ MPU6050 (raw registers, no library)
#define MPU 0x68
bool mpuWrite(uint8_t r, uint8_t v) { Wire.beginTransmission(MPU); Wire.write(r); Wire.write(v); return Wire.endTransmission() == 0; }
bool mpuRead(int16_t *ax, int16_t *ay, int16_t *az, int16_t *gx, int16_t *gy) {
  Wire.beginTransmission(MPU); Wire.write(0x3B); if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(MPU, 14) != 14) return false;
  uint8_t b[14]; for (int i = 0; i < 14; i++) b[i] = Wire.read();
  *ax = (b[0] << 8) | b[1]; *ay = (b[2] << 8) | b[3]; *az = (b[4] << 8) | b[5];
  *gx = (b[8] << 8) | b[9]; *gy = (b[10] << 8) | b[11];
  return true;
}
void imuBegin() {
  imuOk = mpuWrite(0x6B, 0x00) && mpuWrite(0x1A, 0x05) && mpuWrite(0x1B, 0x00) && mpuWrite(0x1C, 0x00);
  if (!imuOk) return;
  delay(100);
  float sx = 0, sy = 0; int n = 0; int16_t ax, ay, az, gx, gy;
  for (int i = 0; i < 200; i++) { if (mpuRead(&ax, &ay, &az, &gx, &gy)) { sx += gx; sy += gy; n++; } delay(3); }
  if (n) { gyroBiasX = sx / n; gyroBiasY = sy / n; }
  if (mpuRead(&ax, &ay, &az, &gx, &gy)) {
    pitch = atan2f(ax, sqrtf((float)ay * ay + (float)az * az)) * 57.2958f - pitchZero;
    roll = atan2f(ay, az) * 57.2958f - rollZero;
    pitchSlow = pitch;
  }
}
void imuUpdate(float dt) {
  if (!imuOk) return;
  int16_t ax, ay, az, gx, gy;
  if (!mpuRead(&ax, &ay, &az, &gx, &gy)) return;
  float pAcc = atan2f(ax, sqrtf((float)ay * ay + (float)az * az)) * 57.2958f - pitchZero;
  float rAcc = atan2f(ay, az) * 57.2958f - rollZero;
  float pRate = IMU_GYRO_SIGN * (gy - gyroBiasY) / 131.0f;      // deg/s
  float rRate = (gx - gyroBiasX) / 131.0f;
  pitch = 0.98f * (pitch + pRate * dt) + 0.02f * pAcc;
  float rPred = roll + rRate * dt;
  float dr = rAcc - rPred; while (dr > 180) dr -= 360; while (dr < -180) dr += 360;   // no jumps at +-180 deg
  roll = rPred + 0.02f * dr; while (roll > 180) roll -= 360; while (roll < -180) roll += 360;
  pitchSlow += (pitch - pitchSlow) * clampf(dt / 1.5f, 0, 1);
}

// ------------------------------------------------------------------ INA219 (raw registers, 0.1 ohm shunt)
#define INA 0x40
bool inaWrite16(uint8_t r, uint16_t v) { Wire.beginTransmission(INA); Wire.write(r); Wire.write(v >> 8); Wire.write(v & 0xFF); return Wire.endTransmission() == 0; }
bool inaRead16(uint8_t r, int16_t *v) {
  Wire.beginTransmission(INA); Wire.write(r); if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(INA, 2) != 2) return false;
  *v = (Wire.read() << 8) | Wire.read(); return true;
}
void inaBegin() { inaOk = inaWrite16(0x00, 0x399F); }
void inaUpdate(float dt) {
  if (!inaOk) return;
  int16_t sh, bus;
  if (!inaRead16(0x01, &sh) || !inaRead16(0x02, &bus)) return;
  amps = sh * 1e-4f;                                // 10 uV per bit / 0.1 ohm
  busV = ((uint16_t)bus >> 3) * 0.004f;
  watts = busV * fabsf(amps);
  energyJ += watts * dt;
  if (amps > maxAmps) maxAmps = amps;
}

// ------------------------------------------------------------------ HC-SR04 (interrupt timed)
void IRAM_ATTR echoIsr() {
  if (digitalRead(PIN_ECHO)) echoStart = micros();
  else { echoUs = micros() - echoStart; echoNew = true; }
}
void sonarTrigger() { digitalWrite(PIN_TRIG, HIGH); delayMicroseconds(10); digitalWrite(PIN_TRIG, LOW); }
void sonarUpdate() {
  if (!echoNew) return;
  echoNew = false;
  float d = echoUs * 0.1715f;                       // mm (speed of sound 343 m/s, there and back)
  if (d < 20 || d > 3000) return;
  distHist[distIdx] = d; distIdx = (distIdx + 1) % 5;
  float s[5]; int n = 0;
  for (int i = 0; i < 5; i++) if (distHist[i] > 0) s[n++] = distHist[i];
  for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (s[j] < s[i]) { float t = s[i]; s[i] = s[j]; s[j] = t; }
  if (n) distMm = s[n / 2];
}

// ------------------------------------------------------------------ kinematics
// foot forward position X (mm, relative to the shoulder axis) + elbow angle alpha -> shoulder swing psi (deg)
float footXoff(int leg) { return LEG_SIDE[leg] * X_OFF; }
float ikPsi(int leg, float X, float alphaDeg) {
  float r = L1 + L2 * sinf(alphaDeg / 57.2958f);
  float xo = footXoff(leg);
  float R = sqrtf(r * r + xo * xo);
  float s = clampf(X / R, -0.95f, 0.95f);
  return (asinf(s) - atan2f(xo, r)) * 57.2958f;
}

// ------------------------------------------------------------------ gait engine
void gaitStep(float dt) {
  // --- slope -> traction schedule (the sensor-triggered traction adjustment)
  float p = imuOk ? pitchSlow : 0;
  slopeT = autoTraction ? clampf((p - SLOPE_START) / (SLOPE_FULL - SLOPE_START), 0, 1) : 0;
  if (autoTraction) { if (!climbMode && p > CLIMB_ON) climbMode = true; if (climbMode && p < CLIMB_OFF) climbMode = false; }
  else climbMode = false;
  float blendTarget = gaitManual >= 0 ? (float)gaitManual : (climbMode ? 1.0f : 0.0f);
  float db = clampf(blendTarget - blend, -0.3f * dt, 0.3f * dt); blend += db;
  dutyNow = lerpf(DUTY_TROT, DUTY_CRAWL, blend);
  float strideBase = lerpf(STRIDE_FLAT, STRIDE_CLIMB, slopeT) * slipScale;
  float freq = lerpf(FREQ_FLAT, FREQ_CLIMB, slopeT) * speedScale * (0.7f + 0.3f * slipScale);
  // --- command
  float v = cmdV, t = cmdTurn;
  bool moving = fabsf(v) > 0.05f || fabsf(t) > 0.05f;
  if (millis() < pauseUntil) moving = false;
  float ampTarget = moving ? 1.0f : 0.0f;
  amp += clampf(ampTarget - amp, -2.0f * dt, 2.0f * dt);
  float sL = strideBase * clampf(v + TURN_GAIN * t, -1, 1);
  float sR = strideBase * clampf(v - TURN_GAIN * t, -1, 1);
  if (!moving && amp > 0) { sL = sR = 0; }
  if (amp > 0.001f) {
    float before = phase;
    phase = wrap01(phase + freq * dt);
    if (phase < before) {           // one full cycle completed
      cycles++;
      float strideAvg = 0.5f * (fabsf(sL) + fabsf(sR)) * amp;
      if (distMm > 0 && distAtCycle > 0 && v > 0.1f && strideAvg > 5) {
        float adv = distAtCycle - distMm;          // robot walks toward the target board
        slipNow = clampf(1.0f - adv / strideAvg, -1, 1);
        slipAvg = 0.7f * slipAvg + 0.3f * slipNow;
        if (trialOn) { trialSlipSum += slipNow; trialSlipN++; }
        if (autoTraction && (climbMode || trialOn)) {   // slip feedback only on slopes / in trials (on flat ground it just shrank the steps)
          if (adv < -10) { pauseUntil = millis() + 1000; slipPreload = clampf(slipPreload + 2, 0, 6); msg = "Sliding back - anchoring"; }
          if (slipNow > SLIP_HIGH) { slipHigh++; slipLow = 0; } else if (slipNow < SLIP_LOW) { slipLow++; slipHigh = 0; } else { slipHigh = slipLow = 0; }
          if (slipHigh >= 2) { slipScale = clampf(slipScale * 0.8f, 0.5f, 1.0f); slipPreload = clampf(slipPreload + 1, 0, 6); slipHigh = 0; }
          if (slipLow >= 5) { slipScale = clampf(slipScale + 0.05f, 0.5f, 1.0f); slipPreload = clampf(slipPreload - 0.5f, 0, 6); slipLow = 0; }
        }
      }
      distAtCycle = distMm;
    }
  }
  if (!climbMode && !trialOn) { slipScale = 1.0f; slipPreload = 0; }   // flat walking: always full-size steps
  // --- legs
  for (int leg = 0; leg < 4; leg++) {
    float off = TROT_OFF[leg] + blend * wrapHalf(CRAWL_OFF[leg] - TROT_OFF[leg]);
    float ph = wrap01(phase + off);
    float S = (LEG_SIDE[leg] > 0 ? sL : sR) * amp;
    float x, a;
    float touch = ALPHA_TOUCH + slipPreload;
    if (ph < dutyNow) {                                   // stance: foot pushes backward
      float s = ph / dutyNow;
      x = S * 0.5f - S * s;
      if (s < ATTACH_FRAC) a = ALPHA_STANCE + touch * (1 - s / ATTACH_FRAC) * amp;            // land outward, pull inward (preload)
      else if (s > 1 - DETACH_FRAC) a = ALPHA_STANCE + (peelOn ? ALPHA_PEEL : 0) * ((s - (1 - DETACH_FRAC)) / DETACH_FRAC) * amp;  // release
      else a = ALPHA_STANCE;
    } else {                                              // swing: lift, carry forward, lower
      float u = (ph - dutyNow) / (1 - dutyNow);
      x = -S * 0.5f + S * (1 - cosf(PI * u)) * 0.5f;
      a = ALPHA_STANCE + lerpf(peelOn ? ALPHA_PEEL : 0, touch, u) * amp + (ALPHA_LIFT - ALPHA_STANCE) * sinf(PI * u) * amp;
    }
    float X0 = footXoff(leg) + LEG_FRONT[leg] * POSTURE_SHIFT * slopeT;
    jointCmd[2 * leg + 1] = a;
    jointCmd[2 * leg] = ikPsi(leg, X0 + x, a);
  }
  jointCmd[8] = tailOn ? TAIL_AMP * sinf(2 * PI * phase) * amp - 12.0f * t : 0;
}

void standPose() {
  for (int leg = 0; leg < 4; leg++) {
    jointCmd[2 * leg + 1] = ALPHA_STANCE;
    jointCmd[2 * leg] = ikPsi(leg, footXoff(leg) + LEG_FRONT[leg] * POSTURE_SHIFT * slopeT, ALPHA_STANCE);
  }
  jointCmd[8] = 0;
}

void servoUpdate(float dt) {
  if (!servosAttached) return;
  float step = slewDegPerS * dt;
  for (int i = 0; i < 9; i++) {
    float target = jointLimit(i, jointCmd[i]);
    jointNow[i] += clampf(target - jointNow[i], -step, step);
    writeServo(i, jointNow[i]);
  }
}

// ------------------------------------------------------------------ trials + log
void logRow() {
  if (!logBuf || logCount >= LOG_ROWS) return;
  LogRow &r = logBuf[logCount++];
  r.t = millis() - trialStartMs; r.cmdV = cmdV * 1000; r.cmdT = cmdTurn * 1000;
  r.stride10 = lerpf(STRIDE_FLAT, STRIDE_CLIMB, slopeT) * slipScale * 10; r.freq100 = lerpf(FREQ_FLAT, FREQ_CLIMB, slopeT) * 100;
  r.duty100 = dutyNow * 100; r.blend100 = blend * 100; r.pitch10 = pitch * 10; r.roll10 = roll * 10;
  r.slip100 = slipNow * 100; r.mA = amps * 1000; r.cV = busV * 100; r.dist = distMm; r.energy = energyJ - trialStartE;
  r.mode = mode; r.climb = climbMode;
}
void trialStart() {
  if (mode != M_STAND && mode != M_WALK) { msg = "Stand up first"; return; }
  trialNo++; saveSettings();
  logCount = 0; trialOn = true; trialStartMs = millis(); trialStartDist = distMm; trialStartE = energyJ;
  trialSlipSum = trialPitchSum = 0; trialSlipN = trialPitchN = 0; trialStalls = 0; maxAmps = 0;
  slipScale = 1; slipPreload = 0; distAtCycle = distMm;
  mode = M_WALK; msg = "Trial " + String(trialNo) + " running";
}
void trialStop(const char *why) {
  if (!trialOn) return;
  trialOn = false; cmdV = cmdTurn = 0;
  float tS = (millis() - trialStartMs) / 1000.0f;
  float dmm = (trialStartDist > 0 && distMm > 0) ? trialStartDist - distMm : -1;
  float E = energyJ - trialStartE;
  float spd = (dmm > 0 && tS > 0) ? dmm / tS : 0;
  float slip = trialSlipN ? trialSlipSum / trialSlipN : 0;
  float slope = trialPitchN ? trialPitchSum / trialPitchN : pitch;
  float epm = dmm > 10 ? E / (dmm / 1000.0f) : 0;
  bool ok = dmm >= TRIAL_DIST_MM;
  char line[220];
  snprintf(line, sizeof(line), "%d,%s,%d,%d,%d,%d,%.1f,%.1f,%.0f,%.1f,%.3f,%.1f,%.0f,%.2f,%d,%d,%s\n",
           trialNo, PAD_NAME[padLabel], peelOn, autoTraction, tailOn, gaitManual, slope, tS, dmm, spd, slip, E, epm, maxAmps, trialStalls, ok, why);
  lastSummary = String(line);
  bool newFile = !LittleFS.exists("/trials.csv");
  File f = LittleFS.open("/trials.csv", FILE_APPEND);
  if (f) {
    if (newFile) f.print("trial,pad,peel,auto_traction,tail,gait_manual,mean_pitch_deg,time_s,distance_mm,speed_mm_s,mean_slip,energy_J,energy_per_m_J,max_current_A,stalls,reached_0p5m,end_reason\n");
    f.print(line); f.close();
  }
  msg = String("Trial ") + trialNo + " done: " + (ok ? "reached 0.5 m" : "did not reach 0.5 m") + " (" + why + ")";
}
void trialCheck() {
  if (!trialOn) return;
  cmdV = 1.0f; cmdTurn = 0; lastCmdMs = millis();
  trialPitchSum += pitch; trialPitchN++;
  if (trialStartDist > 0 && distMm > 0 && trialStartDist - distMm >= TRIAL_DIST_MM) trialStop("distance");
  else if ((millis() - trialStartMs) / 1000.0f > TRIAL_MAX_S) trialStop("timeout");
}

// ------------------------------------------------------------------ safety
void safetyCheck() {
  if (!relayOn) return;
  if (inaOk && amps > STALL_AMPS) {
    if (!stallSince) stallSince = millis();
    if (millis() - stallSince > STALL_MS) {
      stallSince = 0; trialStalls++;
      stallCount = (millis() - lastStallMs < 10000) ? stallCount + 1 : 1; lastStallMs = millis();
      pauseUntil = millis() + 1000; slipScale = clampf(slipScale * 0.8f, 0.5f, 1.0f);
      msg = "Stall detected - pausing";
      if (stallCount >= 3) { trialStop("stall"); eStop("3 stalls in 10 s - power cut. Check for a jammed leg."); }
    }
  } else stallSince = 0;
  static uint32_t lowSince = 0;
  bool lowNow = (amps < 0.3f && busV < SUPPLY_MIN_V) || busV < SUPPLY_SAG_MIN_V;   // judge at rest; under load only a deep sag counts
  if (inaOk && busV > 0.5f && lowNow) {
    if (!lowSince) lowSince = millis();
    if (millis() - lowSince > SUPPLY_LOW_MS && (mode == M_WALK || mode == M_STAND)) {
      trialStop("battery low"); mode = M_SIT; cmdV = cmdTurn = 0; amp = 0; slewDegPerS = 60;
      msg = "Battery low (" + String(busV, 2) + " V) - recharge the batteries";
    }
  } else lowSince = 0;
  if (!trialOn && (mode == M_WALK) && millis() - lastCmdMs > LINK_TIMEOUT_MS) { cmdV = cmdTurn = 0; }
}

// ------------------------------------------------------------------ web server
String jsonState() {
  String s = "{";
  s += "\"mode\":\"" + String(MODE_NAME[mode]) + "\",\"power\":" + String(relayOn ? 1 : 0);
  s += ",\"pitch\":" + String(pitch, 1) + ",\"roll\":" + String(roll, 1);
  s += ",\"dist\":" + String(distMm, 0) + ",\"speed\":" + String(speedMms, 1) + ",\"slip\":" + String(slipAvg * 100, 0);
  s += ",\"V\":" + String(busV, 2) + ",\"I\":" + String(amps, 2) + ",\"P\":" + String(watts, 1) + ",\"E\":" + String(energyJ, 0);
  s += ",\"climb\":" + String(climbMode ? 1 : 0) + ",\"t\":" + String(slopeT, 2) + ",\"blend\":" + String(blend, 2) + ",\"duty\":" + String(dutyNow, 2);
  s += ",\"stride\":" + String(lerpf(STRIDE_FLAT, STRIDE_CLIMB, slopeT) * slipScale, 0);
  s += ",\"auto\":" + String(autoTraction ? 1 : 0) + ",\"gait\":" + String(gaitManual) + ",\"tail\":" + String(tailOn ? 1 : 0);
  s += ",\"pad\":\"" + String(PAD_NAME[padLabel]) + "\",\"peel\":" + String(peelOn ? 1 : 0) + ",\"speedScale\":" + String(speedScale, 2);
  s += ",\"trial\":" + String(trialOn ? 1 : 0) + ",\"trialNo\":" + String(trialNo) + ",\"rows\":" + String(logCount);
  s += ",\"imu\":" + String(imuOk ? 1 : 0) + ",\"ina\":" + String(inaOk ? 1 : 0);
  s += ",\"msg\":\"" + msg + "\",\"summary\":\"" + lastSummary.substring(0, lastSummary.length() > 0 ? lastSummary.length() - 1 : 0) + "\"";
  s += ",\"trim\":["; for (int i = 0; i < 9; i++) { s += String(trimDeg[i], 1); if (i < 8) s += ","; }
  s += "],\"dir\":["; for (int i = 0; i < 9; i++) { s += String(dirSign[i]); if (i < 8) s += ","; }
  s += "],\"joint\":["; for (int i = 0; i < 9; i++) { s += String(jointNow[i], 1); if (i < 8) s += ","; }
  s += "]}";
  return s;
}
void handleState() { server.send(200, "application/json", jsonState()); }
void handleCmd() {
  if (server.hasArg("v")) cmdV = clampf(server.arg("v").toFloat(), -1, 1);
  if (server.hasArg("t")) cmdTurn = clampf(server.arg("t").toFloat(), -1, 1);
  lastCmdMs = millis();
  if ((fabsf(cmdV) > 0.05f || fabsf(cmdTurn) > 0.05f) && mode == M_STAND) mode = M_WALK;
  server.send(200, "text/plain", "ok");
}
void doAction(const String &a, const String &val) {
  Serial.printf(">> BUTTON received: %s %s\n", a.c_str(), val.c_str());
  if (a == "power") { if (relayOn) powerOff("Servos OFF"); else powerOn(); }
  else if (a == "estop") { trialStop("e-stop"); eStop("EMERGENCY STOP - press POWER to restart"); }
  else if (a == "stand") { if (relayOn) { mode = M_STAND; slewDegPerS = 60; cmdV = cmdTurn = 0; amp = 0; msg = "Standing"; } }
  else if (a == "sit") { if (relayOn) { trialStop("sit"); mode = M_SIT; slewDegPerS = 60; cmdV = cmdTurn = 0; amp = 0; msg = "Sitting"; } }
  else if (a == "freeze") { if (relayOn) { trialStop("freeze"); mode = M_FREEZE; msg = "Frozen - holding pose"; } }
  else if (a == "trial") { if (trialOn) trialStop("user stop"); else trialStart(); }
  else if (a == "auto") { autoTraction = !autoTraction; msg = autoTraction ? "Auto traction ON" : "Auto traction OFF"; }
  else if (a == "gait") { gaitManual = val.toInt(); }
  else if (a == "tail") { tailOn = !tailOn; }
  else if (a == "pad") { padLabel = constrain(val.toInt(), 0, 3); }
  else if (a == "peel") { peelOn = !peelOn; }
  else if (a == "speed") { speedScale = clampf(val.toFloat(), 0.3f, 1.3f); }
  else if (a == "zero") { pitchZero += pitch; rollZero += roll; pitch = roll = pitchSlow = 0; saveSettings(); msg = "Tilt sensor zeroed"; }
  else if (a == "cal") { if (relayOn) { mode = M_CAL; slewDegPerS = 90; for (int i = 0; i < 9; i++) calAngle[i] = 0; msg = "Calibrate mode"; } }
  else if (a == "clearlog") { LittleFS.remove("/trials.csv"); msg = "Trial summary file cleared"; }
}
void handleAct() { doAction(server.arg("a"), server.arg("v")); server.send(200, "text/plain", "ok"); }
void handleCal() {
  int ch = server.arg("ch").toInt();
  if (ch < 0 || ch > 8) { server.send(400, "text/plain", "bad channel"); return; }
  if (server.hasArg("trim")) trimDeg[ch] = clampf(server.arg("trim").toFloat(), -30, 30);
  if (server.hasArg("dir")) dirSign[ch] = server.arg("dir").toInt() < 0 ? -1 : 1;
  if (server.hasArg("ang")) calAngle[ch] = server.arg("ang").toFloat();
  server.send(200, "text/plain", "ok");
}
void handleSave() { saveSettings(); msg = "Calibration saved"; server.send(200, "text/plain", "saved"); }
void handleLog() {
  server.sendHeader("Content-Disposition", "attachment; filename=trial_" + String(trialNo) + "_log.csv");
  server.setContentLength(CONTENT_LENGTH_UNKNOWN);
  server.send(200, "text/csv", "");
  server.sendContent("t_ms,trial,pad,peel,auto,mode,climb,cmd_speed,cmd_turn,stride_mm,freq_hz,duty,gait_blend,pitch_deg,roll_deg,distance_mm,slip,current_A,voltage_V,energy_J\n");
  String chunk; char line[180];
  for (int i = 0; i < logCount; i++) {
    LogRow &r = logBuf[i];
    snprintf(line, sizeof(line), "%lu,%d,%s,%d,%d,%s,%d,%.3f,%.3f,%.1f,%.2f,%.2f,%.2f,%.1f,%.1f,%d,%.2f,%.3f,%.2f,%.2f\n",
             (unsigned long)r.t, trialNo, PAD_NAME[padLabel], peelOn, autoTraction, MODE_NAME[r.mode], r.climb, r.cmdV / 1000.0, r.cmdT / 1000.0,
             r.stride10 / 10.0, r.freq100 / 100.0, r.duty100 / 100.0, r.blend100 / 100.0, r.pitch10 / 10.0, r.roll10 / 10.0, r.dist, r.slip100 / 100.0,
             r.mA / 1000.0, r.cV / 100.0, r.energy);
    chunk += line;
    if (chunk.length() > 2000) { server.sendContent(chunk); chunk = ""; }
  }
  if (chunk.length()) server.sendContent(chunk);
  server.sendContent("");
}
void handleTrials() {
  if (!LittleFS.exists("/trials.csv")) { server.send(200, "text/csv", "no trials yet\n"); return; }
  File f = LittleFS.open("/trials.csv", "r");
  server.sendHeader("Content-Disposition", "attachment; filename=trials_summary.csv");
  server.streamFile(f, "text/csv"); f.close();
}
void handleRoot() { server.send_P(200, "text/html", PAGE); }

// ------------------------------------------------------------------ optional PS4
#if USE_PS4
ControllerPtr pad = nullptr;
uint16_t lastButtons = 0; uint8_t lastMisc = 0, lastDpad = 0; uint32_t padSeenMs = 0;
void onConnected(ControllerPtr c) {
  if (!pad) { pad = c; msg = "PS4 controller connected"; Serial.println(msg);
    BP32.enableNewBluetoothConnections(false); }   // stop Bluetooth searching -> frees the radio for the WiFi hotspot
}
void onDisconnected(ControllerPtr c) {
  if (pad == c) { pad = nullptr; cmdV = cmdTurn = 0; msg = "PS4 controller lost - stopped"; Serial.println(msg);
    BP32.enableNewBluetoothConnections(true); }    // search again so it can reconnect
}
void ps4Update() {
  BP32.update();
  if (!pad || !pad->isConnected()) return;
  float ly = -pad->axisY() / 512.0f, lx = pad->axisX() / 512.0f, rx = pad->axisRX() / 512.0f;
  if (fabsf(ly) < 0.12f) ly = 0;
  if (fabsf(lx) < 0.12f) lx = 0;
  if (fabsf(rx) < 0.12f) rx = 0;
  float r2 = pad->throttle() / 1023.0f;
  if (!trialOn) {
    if (fabsf(rx) > 0) { cmdV = 0; cmdTurn = rx; } else { cmdV = ly * (0.5f + 0.5f * r2); cmdTurn = lx; }
    lastCmdMs = millis();
    if ((fabsf(cmdV) > 0.05f || fabsf(cmdTurn) > 0.05f) && mode == M_STAND) mode = M_WALK;
  }
  uint16_t b = pad->buttons(); uint16_t pressed = b & ~lastButtons; lastButtons = b;
  uint8_t m = pad->miscButtons(); uint8_t mp = m & ~lastMisc; lastMisc = m;
  uint8_t d = pad->dpad(); uint8_t dp = d & ~lastDpad; lastDpad = d;
  if (pressed & 0x0001) doAction(mode == M_SIT || mode == M_OFF ? "stand" : "sit", "");   // Cross
  if (pressed & 0x0002) doAction("freeze", "");                                           // Circle
  if (pressed & 0x0004) doAction("trial", "");                                            // Square
  if (pressed & 0x0008) doAction("auto", "");                                             // Triangle
  if (pressed & 0x0010) gaitManual = 0;                                                   // L1 = trot
  if (pressed & 0x0020) gaitManual = 1;                                                   // R1 = crawl
  if (mp & 0x04) doAction("estop", "");                                                   // OPTIONS
  if (mp & 0x02) doAction("zero", "");                                                    // SHARE
  if (mp & 0x01) doAction("power", "");                                                   // PS button
  if (dp & 0x01) speedScale = clampf(speedScale + 0.1f, 0.3f, 1.3f);
  if (dp & 0x02) speedScale = clampf(speedScale - 0.1f, 0.3f, 1.3f);
  if (dp & 0x04) padLabel = (padLabel + 1) % 4;
  if (dp & 0x08) doAction("tail", "");
  static Mode shown = M_OFF; static bool shownClimb = false;
  if (mode != shown || climbMode != shownClimb) {
    shown = mode; shownClimb = climbMode;
    if (mode == M_ESTOP || mode == M_OFF) pad->setColorLED(255, 0, 0);
    else if (climbMode) pad->setColorLED(255, 120, 0);
    else pad->setColorLED(0, 255, 0);
  }
  static float lastSlip = 0;
  if (slipNow > SLIP_HIGH && lastSlip <= SLIP_HIGH) pad->playDualRumble(0, 200, 0x80, 0x40);
  lastSlip = slipNow;
}
#endif

// ------------------------------------------------------------------ setup / loop
void setup() {
  relaySet(false);                       // servo power OFF first thing
  Serial.begin(115200);
  delay(200);
  {
    esp_reset_reason_t r = esp_reset_reason();
    const char *why = r == ESP_RST_POWERON ? "power on" : r == ESP_RST_SW ? "software restart" : r == ESP_RST_PANIC ? "CRASH (panic)" :
                      r == ESP_RST_INT_WDT || r == ESP_RST_TASK_WDT || r == ESP_RST_WDT ? "WATCHDOG (program froze)" :
                      r == ESP_RST_BROWNOUT ? "BROWNOUT (ESP32 supply voltage dropped!)" : r == ESP_RST_EXT ? "EN button" : "other";
    Serial.printf("\n\n======== ESP32 STARTED. Reason: %s ========\n", why);
  }
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_TRIG, OUTPUT); digitalWrite(PIN_TRIG, LOW);
  pinMode(PIN_ECHO, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_ECHO), echoIsr, CHANGE);
  ESP32PWM::allocateTimer(0); ESP32PWM::allocateTimer(1); ESP32PWM::allocateTimer(2); ESP32PWM::allocateTimer(3);
  loadSettings();
  Wire.begin(PIN_SDA, PIN_SCL); Wire.setClock(400000);
  imuBegin(); inaBegin();
  if (!LittleFS.begin(true)) Serial.println("LittleFS failed");
  logBuf = (LogRow *)malloc(sizeof(LogRow) * LOG_ROWS);
  WiFi.mode(WIFI_AP);
  bool apOk = strlen(WIFI_PASS) ? WiFi.softAP(WIFI_NAME, WIFI_PASS) : WiFi.softAP(WIFI_NAME);
  Serial.println(apOk ? "WiFi started" : "WiFi FAILED to start");
  server.on("/", handleRoot); server.on("/state", handleState); server.on("/cmd", handleCmd);
  server.on("/act", handleAct); server.on("/cal", handleCal); server.on("/save", handleSave);
  server.on("/log.csv", handleLog); server.on("/trials.csv", handleTrials);
  server.begin();
#if USE_PS4
  BP32.setup(&onConnected, &onDisconnected);
#endif
  Serial.printf("GeckoBot ready. WiFi %s / %s  ->  http://%s  IMU:%d INA219:%d\n", WIFI_NAME, WIFI_PASS, WiFi.softAPIP().toString().c_str(), imuOk, inaOk);
  if (!imuOk) msg = "Tilt sensor (MPU6050) not found - check wiring";
  else if (!inaOk) msg = "Current sensor (INA219) not found - check wiring";
}

uint32_t lastCtrlUs = 0, lastSonarMs = 0, lastLogMs = 0, lastPrintMs = 0, lastSpeedMs = 0;
float lastSpeedDist = -1;

void loop() {
  static Mode printedMode = M_OFF; static String printedMsg = "";
  if (mode != printedMode || msg != printedMsg) { Serial.printf(">> MODE: %s   (%s)\n", MODE_NAME[mode], msg.c_str()); printedMode = mode; printedMsg = msg; }
  server.handleClient();
#if USE_PS4
  ps4Update();
#endif
  uint32_t nowUs = micros();
  if (nowUs - lastCtrlUs < 10000) return;            // 100 Hz control loop
  float dt = (nowUs - lastCtrlUs) / 1e6f; if (dt > 0.05f) dt = 0.05f;
  lastCtrlUs = nowUs;

  imuUpdate(dt); inaUpdate(dt);
  if (millis() - lastSonarMs >= 50) { lastSonarMs = millis(); sonarTrigger(); }
  sonarUpdate();
  if (millis() - lastSpeedMs >= 500) {
    if (distMm > 0 && lastSpeedDist > 0) speedMms = 0.6f * speedMms + 0.4f * (lastSpeedDist - distMm) / ((millis() - lastSpeedMs) / 1000.0f);
    lastSpeedDist = distMm; lastSpeedMs = millis();
  }
  trialCheck();
  safetyCheck();

  switch (mode) {
    case M_OFF: case M_ESTOP: break;
    case M_SIT: slewDegPerS = 60; sitPose(); break;
    case M_STAND:
      standPose();
      if (fabsf(jointNow[1] - ALPHA_STANCE) < 1) slewDegPerS = MAX_DEG_PER_S;
      break;
    case M_WALK:
      slewDegPerS = MAX_DEG_PER_S;
      gaitStep(dt);
      if (!trialOn && amp < 0.001f && fabsf(cmdV) < 0.05f && fabsf(cmdTurn) < 0.05f) mode = M_STAND;
      break;
    case M_CAL:
      for (int i = 0; i < 9; i++) jointCmd[i] = calAngle[i];
      break;
    case M_FREEZE: break;                             // keep last targets
  }
  servoUpdate(dt);
  if (trialOn && millis() - lastLogMs >= 1000 / LOG_HZ) { lastLogMs = millis(); logRow(); }
  digitalWrite(PIN_LED, relayOn ? HIGH : ((millis() / 500) % 2));
  if (millis() - lastPrintMs > 500) {
    lastPrintMs = millis();
    Serial.printf("%s pitch %.1f roll %.1f dist %.0f slip %.2f V %.2f I %.2f climb %d\n", MODE_NAME[mode], pitch, roll, distMm, slipAvg, busV, amps, climbMode);
  }
}
