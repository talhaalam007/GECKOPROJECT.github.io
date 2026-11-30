// Test 03b - ALL SENSORS LIVE: scan + tilt (MPU6050) + volts/amps (INA219) + distance (HC-SR04)
// Wiring: MPU6050 + INA219 share VCC->3V3, GND->GND, SDA->D21, SCL->D22.
//         HC-SR04 (optional): VCC->3V3, Gnd->GND, Trig->D25, Echo->D26.
// Serial Monitor at 115200. Keep the board STILL for the first 2 seconds (gyro zeroing).
#include <Wire.h>
#define MPU 0x68
#define INA 0x40
#define TRIG 25
#define ECHO 26

bool mpuOk = false, inaOk = false;
float gyroBias = 0, gyroOnly = 0, pitchFused = 0;
uint32_t tLast = 0, tPrint = 0;

void scanBus() {
  int n = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.printf("found 0x%02X%s\n", a, a == 0x40 ? " (INA219)" : a == 0x68 ? " (MPU6050)" : a == 0x69 ? " (MPU6050, AD0 is high)" : "");
      n++;
    }
  }
  Serial.printf("%d device(s)\n\n", n);
}

bool writeReg8(uint8_t dev, uint8_t reg, uint8_t val) {
  Wire.beginTransmission(dev); Wire.write(reg); Wire.write(val); return Wire.endTransmission() == 0;
}
bool writeReg16(uint8_t dev, uint8_t reg, uint16_t val) {
  Wire.beginTransmission(dev); Wire.write(reg); Wire.write((uint8_t)(val >> 8)); Wire.write((uint8_t)(val & 0xFF));
  return Wire.endTransmission() == 0;
}
uint16_t readReg16(uint8_t dev, uint8_t reg) {
  Wire.beginTransmission(dev); Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return 0;
  if (Wire.requestFrom(dev, (uint8_t)2) != 2) return 0;
  uint16_t hi = Wire.read();
  uint16_t lo = Wire.read();
  return (hi << 8) | lo;
}
bool readMPU(int16_t &ax, int16_t &ay, int16_t &az, int16_t &gy) {
  Wire.beginTransmission(MPU); Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)MPU, (uint8_t)14) != 14) return false;
  uint8_t b[14];
  for (int i = 0; i < 14; i++) b[i] = Wire.read();
  ax = (int16_t)((b[0] << 8) | b[1]);
  ay = (int16_t)((b[2] << 8) | b[3]);
  az = (int16_t)((b[4] << 8) | b[5]);
  gy = (int16_t)((b[10] << 8) | b[11]);
  return true;
}
float accelPitch(int16_t ax, int16_t ay, int16_t az) { return atan2f((float)ax, sqrtf((float)ay * ay + (float)az * az)) * 57.2958f; }

void setup() {
  Serial.begin(115200);
  delay(500);
  Wire.begin(21, 22);
  Serial.println("\n=== GeckoBot sensor test ===");
  scanBus();
  mpuOk = writeReg8(MPU, 0x6B, 0x00);                 // wake the MPU6050
  inaOk = writeReg16(INA, 0x00, 0x399F);              // INA219: 32 V range, +-320 mV shunt
  Serial.println(mpuOk ? "MPU6050 OK" : "MPU6050 NOT found - check its 4 wires");
  Serial.println(inaOk ? "INA219  OK" : "INA219  NOT found - check its 4 wires");
  pinMode(TRIG, OUTPUT); digitalWrite(TRIG, LOW); pinMode(ECHO, INPUT);
  if (mpuOk) {
    Serial.println("Keep still: zeroing the gyro...");
    delay(300);
    float s = 0; int16_t ax, ay, az, gy; int n = 0;
    for (int i = 0; i < 200; i++) { if (readMPU(ax, ay, az, gy)) { s += gy; n++; } delay(4); }
    gyroBias = n ? s / n : 0;
    if (readMPU(ax, ay, az, gy)) { pitchFused = gyroOnly = accelPitch(ax, ay, az); }
    Serial.println("done.\n");
  }
  tLast = micros();
}

void loop() {
  // ---- fast loop (100 Hz): tilt filter, same maths as the robot program
  uint32_t now = micros(); float dt = (now - tLast) * 1e-6f; tLast = now;
  float accP = 0, roll = 0;
  if (mpuOk) {
    int16_t ax, ay, az, gy;
    if (readMPU(ax, ay, az, gy)) {
      accP = accelPitch(ax, ay, az);
      roll = atan2f((float)ay, (float)az) * 57.2958f;
      float rate = -1.0f * (gy - gyroBias) / 131.0f;   // deg/s, same sign as IMU_GYRO_SIGN -1 in config.h
      gyroOnly += rate * dt;
      pitchFused = 0.98f * (pitchFused + rate * dt) + 0.02f * accP;
    }
  }
  // ---- print 10 times a second
  if (millis() - tPrint >= 100) {
    tPrint = millis();
    float volts = 0, mA = 0;
    if (inaOk) {
      uint16_t busRaw = readReg16(INA, 0x02);
      int16_t shuntRaw = (int16_t)readReg16(INA, 0x01);
      volts = (busRaw >> 3) * 0.004f;                  // 4 mV per bit
      mA = shuntRaw * 0.1f;                            // 10 uV per bit across 0.1 ohm
    }
    digitalWrite(TRIG, HIGH); delayMicroseconds(10); digitalWrite(TRIG, LOW);
    unsigned long us = pulseIn(ECHO, HIGH, 25000UL);
    Serial.printf("TILT pitch %6.1f (accel %6.1f | gyro-only %6.1f)  roll %6.1f  ||  BATTERY %5.2f V  %7.1f mA  %6.0f mW  ||  DIST ",
                  pitchFused, accP, gyroOnly, roll, volts, mA, volts * mA);
    if (us) Serial.printf("%4.0f mm\n", us * 0.1715f); else Serial.println("  -- ");
  }
  delay(10);
}
