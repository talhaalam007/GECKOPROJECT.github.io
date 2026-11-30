// Test 04 - MPU6050 slope check. Mount it flat, chip up, X arrow pointing FORWARD.
// Tilt the robot nose-UP: "accel pitch" must go POSITIVE.
// "gyro pitch" is the gyro on its own; it must move the SAME way as accel pitch.
// If it moves the opposite way, set IMU_GYRO_SIGN to 1.0f in config.h of the main sketch.
#include <Wire.h>
#define MPU 0x68
float gyroPitch = 0, bias = 0;
bool rd(int16_t *ax, int16_t *ay, int16_t *az, int16_t *gy) {
  Wire.beginTransmission(MPU); Wire.write(0x3B); if (Wire.endTransmission(false)) return false;
  if (Wire.requestFrom(MPU, 14) != 14) return false;
  uint8_t b[14]; for (int i = 0; i < 14; i++) b[i] = Wire.read();
  *ax = (b[0] << 8) | b[1]; *ay = (b[2] << 8) | b[3]; *az = (b[4] << 8) | b[5]; *gy = (b[10] << 8) | b[11]; return true;
}
void setup() {
  Serial.begin(115200); Wire.begin(21, 22);
  Wire.beginTransmission(MPU); Wire.write(0x6B); Wire.write(0); Serial.println(Wire.endTransmission() == 0 ? "MPU6050 found" : "MPU6050 NOT found - check wires");
  int16_t ax, ay, az, gy; float s = 0;
  for (int i = 0; i < 200; i++) { rd(&ax, &ay, &az, &gy); s += gy; delay(3); }
  bias = s / 200;
  rd(&ax, &ay, &az, &gy); gyroPitch = atan2f(ax, sqrtf((float)ay * ay + (float)az * az)) * 57.3f;
}
void loop() {
  int16_t ax, ay, az, gy;
  if (!rd(&ax, &ay, &az, &gy)) { Serial.println("read failed"); delay(500); return; }
  float accP = atan2f(ax, sqrtf((float)ay * ay + (float)az * az)) * 57.3f;
  float accR = atan2f(ay, az) * 57.3f;
  gyroPitch += -1.0f * (gy - bias) / 131.0f * 0.02f;     // same sign as IMU_GYRO_SIGN -1
  Serial.printf("accel pitch %6.1f   gyro pitch %6.1f   roll %6.1f\n", accP, gyroPitch, accR);
  delay(20);
}
