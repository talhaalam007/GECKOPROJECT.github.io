// Test 09 - RESET + EXACT CENTRE
// 1) wipes the saved calibration (all TRIMs -> 0, all FLIPs -> default; tilt zero kept)
// 2) puts ALL 9 servos at exactly 1500 us = the SAME zero the robot program uses (angle 0, trim 0)
//    Every servo comes to centre FROM THE SAME SIDE, so gear slack can't make one stop early.
// Serial Monitor (115200): type 0-8 = sweep that servo and return to centre;  c = re-centre all.
#include <ESP32Servo.h>
#include <Preferences.h>
const int PINS[9] = {13, 14, 16, 17, 18, 19, 23, 27, 32};
const char *NAMES[9] = {"FL-S", "FL-E", "FR-S", "FR-E", "RL-S", "RL-E", "RR-S", "RR-E", "TAIL"};
const int CENTRE_US = 1500;        // identical to US_CENTER in the robot program
const int US_PER_DEG = 11;         // ~11.1 us per degree, same as the robot program
Servo s[9];
Preferences prefs;

void moveSlow(int i, int fromUs, int toUs) {          // smooth move, 1 degree per 15 ms
  int step = toUs > fromUs ? US_PER_DEG : -US_PER_DEG;
  for (int us = fromUs; (step > 0 ? us < toUs : us > toUs); us += step) { s[i].writeMicroseconds(us); delay(15); }
  s[i].writeMicroseconds(toUs);
}
void centreFromSameSide(int i) {                       // always arrive at centre coming from -15 deg
  int below = CENTRE_US - 15 * US_PER_DEG;
  s[i].writeMicroseconds(below); delay(400);
  moveSlow(i, below, CENTRE_US); delay(300);
}
void setup() {
  Serial.begin(115200);
  delay(300);
  prefs.begin("gecko", false); prefs.remove("trim"); prefs.remove("dir"); prefs.end();
  Serial.println("\nSaved calibration WIPED (trims = 0, flips = default). Tilt zero kept.");
  pinMode(4, OUTPUT); digitalWrite(4, LOW);            // relay ON (harmless if bypassed)
  ESP32PWM::allocateTimer(0); ESP32PWM::allocateTimer(1); ESP32PWM::allocateTimer(2); ESP32PWM::allocateTimer(3);
  for (int i = 0; i < 9; i++) {                        // one servo at a time = no big current spike
    s[i].setPeriodHertz(50); s[i].attach(PINS[i], 500, 2500);
    centreFromSameSide(i);
    Serial.printf("%s at centre (1500 us)\n", NAMES[i]);
  }
  Serial.println("ALL 9 servos at exactly 1500 us. Fit arms straight now.  0-8 = sweep one, c = re-centre all.");
}
void loop() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n'); line.trim();
  if (line.length() == 0) return;
  if (line[0] == 'c' || line[0] == 'C') {
    for (int i = 0; i < 9; i++) centreFromSameSide(i);
    Serial.println("all re-centred (1500 us, from the same side)");
    return;
  }
  if (!isDigit(line[0])) return;
  int n = line.toInt();
  if (n < 0 || n > 8) return;
  Serial.printf("sweeping %s +-30 deg\n", NAMES[n]);
  moveSlow(n, CENTRE_US, CENTRE_US + 30 * US_PER_DEG);
  moveSlow(n, CENTRE_US + 30 * US_PER_DEG, CENTRE_US - 30 * US_PER_DEG);
  centreFromSameSide(n);
  Serial.printf("%s back at centre\n", NAMES[n]);
}
