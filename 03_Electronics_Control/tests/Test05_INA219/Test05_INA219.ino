// Test 05 - INA219 current sensor = your voltmeter and ammeter (you have no multimeter).
// "bus volts" = the servo supply voltage after the sensor. Use this to CHECK the bench supply
// shows ~6.0 V (or the AA pack ~4.8-5.6 V) BEFORE plugging any servo in.
#include <Wire.h>
#define INA 0x40
int16_t rd(uint8_t r) { Wire.beginTransmission(INA); Wire.write(r); Wire.endTransmission(false); Wire.requestFrom(INA, 2); return (Wire.read() << 8) | Wire.read(); }
void setup() {
  Serial.begin(115200); Wire.begin(21, 22);
  Wire.beginTransmission(INA); Wire.write(0x00); Wire.write(0x39); Wire.write(0x9F);
  Serial.println(Wire.endTransmission() == 0 ? "INA219 found" : "INA219 NOT found - check wires");
}
void loop() {
  float amps = rd(0x01) * 1e-4f;
  float volts = ((uint16_t)rd(0x02) >> 3) * 0.004f;
  Serial.printf("bus volts %5.2f V   current %6.3f A   power %5.2f W\n", volts, amps, volts * amps);
  delay(300);
}
