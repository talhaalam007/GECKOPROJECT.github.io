// Test 03 - lists every I2C device on SDA=21, SCL=22.
// Expected: 0x40 = INA219 current sensor, 0x68 = MPU6050 tilt sensor.
#include <Wire.h>
void setup() { Serial.begin(115200); Wire.begin(21, 22); }
void loop() {
  int found = 0;
  for (int a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.printf("found 0x%02X %s\n", a, a == 0x40 ? "(INA219)" : a == 0x68 ? "(MPU6050)" : a == 0x69 ? "(MPU6050 with AD0 high - connect AD0 to GND)" : "");
      found++;
    }
  }
  Serial.printf("%d device(s)\n\n", found);
  delay(2000);
}
