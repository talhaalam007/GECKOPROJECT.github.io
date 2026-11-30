// Test 07 - turns the relay ON and holds ALL 9 servos at their centre (90 deg / 1500 us).
// Do this BEFORE fitting horns: shoulder horns go on so the arm points straight out sideways,
// elbow horns so the forearm hangs straight down, tail horn so the tail points straight back.
// Type a servo number 0-8 in the Serial Monitor and press Enter: that servo slowly sweeps
// +-30 deg once so you can see which one it is. Servo power: 18650 pack -> MP1584 (5.5 V) -> servo + / GND, GND joined to ESP32 GND.
// Order: 0 FL shoulder,1 FL elbow,2 FR shoulder,3 FR elbow,4 RL shoulder,5 RL elbow,6 RR shoulder,7 RR elbow,8 tail
#include <ESP32Servo.h>
const int PINS[9] = {13, 14, 16, 17, 18, 19, 23, 27, 32};
Servo s[9];
void setup() {
  Serial.begin(115200);
  ESP32PWM::allocateTimer(0); ESP32PWM::allocateTimer(1); ESP32PWM::allocateTimer(2); ESP32PWM::allocateTimer(3);
  for (int i = 0; i < 9; i++) { s[i].setPeriodHertz(50); s[i].attach(PINS[i], 500, 2500); s[i].writeMicroseconds(1500); }
  delay(100);
  pinMode(4, OUTPUT); digitalWrite(4, LOW);       // relay ON
  Serial.println("All servos at centre. Type 0-8 to sweep one.");
}
void loop() {
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n'); line.trim();        // works with any line-ending setting
    if (line.length() == 0 || !isDigit(line[0])) return;
    int n = line.toInt();
    if (n >= 0 && n <= 8) {
      Serial.printf("sweeping servo %d (pin %d)\n", n, PINS[n]);
      for (int a = 0; a <= 30; a++) { s[n].writeMicroseconds(1500 + a * 11); delay(25); }
      for (int a = 30; a >= -30; a--) { s[n].writeMicroseconds(1500 + a * 11); delay(25); }
      for (int a = -30; a <= 0; a++) { s[n].writeMicroseconds(1500 + a * 11); delay(25); }
      Serial.println("back at centre");
    }
  }
}
