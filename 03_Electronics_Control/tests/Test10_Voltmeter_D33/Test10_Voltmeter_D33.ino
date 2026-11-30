// Test 10 - simple voltmeter on D33 (checks the XL4015 / L7805 output without a multimeter)
// Divider: 3 equal resistors in series from the voltage to test down to GND.
//          D33 connects to the joint between the BOTTOM resistor and the one above it -> D33 sees 1/3 of the voltage.
//          ESP32 GND must be connected to the GND of the thing you measure.
// Max safe input: about 9 V (D33 must stay below 3.3 V).
// Serial Monitor 115200.
const int PIN_V = 33;
const float RATIO = 3.0f;      // 3 equal resistors
const float CAL = 1.00f;       // if a multimeter disagrees, CAL = meter / this reading

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetPinAttenuation(PIN_V, ADC_11db);
  Serial.println("Test10 voltmeter on D33 (x3 divider)");
}

void loop() {
  uint32_t mv = 0;
  for (int i = 0; i < 32; i++) mv += analogReadMilliVolts(PIN_V);   // uses the factory ADC calibration
  float v = (mv / 32.0f) / 1000.0f * RATIO * CAL;
  Serial.printf("pin %.3f V  ->  measured %.2f V%s\n", v / RATIO, v, v < 0.7f ? "   (about 0 V: nothing connected / no power)" : "");
  delay(500);
}
