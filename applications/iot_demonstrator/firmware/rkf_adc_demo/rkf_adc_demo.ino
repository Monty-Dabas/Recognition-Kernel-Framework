// Public illustrative USB-only acquisition for original ESP32-DevKitC V4.
// ADC raw counts, not calibrated voltage; no networking or actuators.
#include <Arduino.h>
constexpr int INPUT_PIN = 34;  // ADC1_CH6 on original ESP32
uint32_t sequence = 0;
void setup() {
  Serial.begin(115200);
  pinMode(INPUT_PIN, INPUT);
  analogReadResolution(12);
}
void loop() {
  const unsigned int sample = analogRead(INPUT_PIN);
  Serial.printf("RKF1,%lu,%u\n", static_cast<unsigned long>(sequence), sample);
  ++sequence;
  delay(250);
}
