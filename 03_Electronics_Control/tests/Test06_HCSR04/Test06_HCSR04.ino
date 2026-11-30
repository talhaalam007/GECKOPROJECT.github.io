// Test 06 - HC-SR04 distance. TRIG = GPIO25, ECHO = GPIO26.
// FIRST try with the sensor VCC on the ESP32 3V3 pin (no resistors needed).
// Hold a book in front of it: the distance should change smoothly.
// If you only get "no echo", move VCC to the 5V line AND put the 3-resistor divider on ECHO (see guide).
#define TRIG 25
#define ECHO 26
void setup() { Serial.begin(115200); pinMode(TRIG, OUTPUT); pinMode(ECHO, INPUT); }
void loop() {
  digitalWrite(TRIG, LOW); delayMicroseconds(3); digitalWrite(TRIG, HIGH); delayMicroseconds(10); digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 30000);
  if (us == 0) Serial.println("no echo");
  else Serial.printf("distance %.0f mm\n", us * 0.1715f);
  delay(100);
}
