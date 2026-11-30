// Test 02 - relay module on GPIO4. Relay VCC -> ESP32 3V3 (not VIN!), GND -> GND, IN -> D4.
// It should CLICK on and off every 2 s and the GREEN LED should follow. No servo power connected yet.
#define PIN_RELAY 4
void setup() { Serial.begin(115200); pinMode(PIN_RELAY, OUTPUT); digitalWrite(PIN_RELAY, HIGH); }
void loop() {
  digitalWrite(PIN_RELAY, LOW);  Serial.println("relay ON  (servo power would be connected)"); delay(2000);
  digitalWrite(PIN_RELAY, HIGH); Serial.println("relay OFF (servo power cut)"); delay(2000);
}
