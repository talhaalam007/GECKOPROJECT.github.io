// Test 02b - finds out how YOUR relay board wants to be driven.
// It repeats 3 steps, 4 seconds each. For each step, write down: relay LED ON or OFF?
#define PIN_RELAY 4
void setup() { Serial.begin(115200); }
void loop() {
  pinMode(PIN_RELAY, OUTPUT); digitalWrite(PIN_RELAY, LOW);  Serial.println("STEP A: pin LOW   -> LED on or off?"); delay(4000);
  pinMode(PIN_RELAY, OUTPUT); digitalWrite(PIN_RELAY, HIGH); Serial.println("STEP B: pin HIGH  -> LED on or off?"); delay(4000);
  pinMode(PIN_RELAY, INPUT);                                 Serial.println("STEP C: pin FREE  -> LED on or off?"); delay(4000);
}
