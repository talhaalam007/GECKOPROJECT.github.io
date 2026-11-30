// Test 08 - servo order check: wiggles each servo in turn and prints its name.
// Needs: ESP32Servo library. Servo power from the XL4015 (6.0 V). Serial Monitor 115200.
// Type a number 0-8 + Enter to wiggle just that servo, or 'a' to run through all of them.
#include <ESP32Servo.h>
const int PIN[9] = {13, 14, 16, 17, 18, 19, 23, 27, 32};
const char *NAME[9] = {"FL shoulder (D13)", "FL elbow (D14)", "FR shoulder (RX2)", "FR elbow (TX2)",
                       "RL shoulder (D18)", "RL elbow (D19)", "RR shoulder (D23)", "RR elbow (D27)", "TAIL (D32)"};
Servo s[9];

void wiggle(int i) {
  Serial.printf(">> servo %d = %s\n", i, NAME[i]);
  s[i].attach(PIN[i], 500, 2500);
  for (int k = 0; k < 2; k++) { s[i].writeMicroseconds(1300); delay(400); s[i].writeMicroseconds(1700); delay(400); }
  s[i].writeMicroseconds(1500); delay(400);
  s[i].detach();
}

void setup() {
  Serial.begin(115200); delay(500);
  for (int i = 0; i < 9; i++) s[i].setPeriodHertz(50);
  Serial.println("Test08: type 0-8 or a");
}

void loop() {
  if (!Serial.available()) return;
  String t = Serial.readStringUntil('\n'); t.trim();
  if (t == "a") { for (int i = 0; i < 9; i++) { wiggle(i); delay(600); } }
  else if (t.length()) { int i = t.toInt(); if (i >= 0 && i < 9) wiggle(i); }
}
