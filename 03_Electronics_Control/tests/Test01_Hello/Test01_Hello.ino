// Test 01 - proves the ESP32 is alive and uploading works.
// Open Tools > Serial Monitor at 115200 baud. The blue LED blinks once per second.
void setup() { Serial.begin(115200); pinMode(2, OUTPUT); }
void loop() {
  digitalWrite(2, HIGH); delay(500); digitalWrite(2, LOW); delay(500);
  Serial.println("GeckoBot ESP32 alive");
}
