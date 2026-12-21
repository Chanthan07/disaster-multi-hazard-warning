/*
 * Disaster Management - Multi-Hazard Early Warning & Detection Station (Wokwi ESP32)
 * Sensors: Water Level (GPIO34), Rainfall Intensity (GPIO35), Earthquake Vibration (GPIO32)
 * Alert Outputs: Flood/Hazard Siren Buzzer (GPIO4), Evacuation LED (GPIO2)
 * Transport: MQTT -> disaster/station01/telemetry
 */

#include <WiFi.h>
#include <PubSubClient.h>

#define WATER_PIN 34
#define RAIN_PIN 35
#define SEISMIC_PIN 32
#define SIREN_LED 2
#define BUZZER_PIN 4

const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASS = "";
const char* MQTT_BROKER = "broker.hivemq.com";
const char* MQTT_TOPIC = "disaster/station01/telemetry";

WiFiClient espClient;
PubSubClient mqtt(espClient);
unsigned long lastTx = 0;

void setup() {
  Serial.begin(115200);
  pinMode(SIREN_LED, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(300);
  mqtt.setServer(MQTT_BROKER, 1883);
}

void loop() {
  if (!mqtt.connected()) {
    mqtt.connect(("disaster-esp32-" + String(random(1000, 9999))).c_str());
  }
  mqtt.loop();

  if (millis() - lastTx >= 2000) {
    lastTx = millis();
    float waterCm = (analogRead(WATER_PIN) / 4095.0) * 500.0;
    float rainMmHr = (analogRead(RAIN_PIN) / 4095.0) * 200.0;
    float seismicMag = (analogRead(SEISMIC_PIN) / 4095.0) * 8.5;

    bool alarm = (waterCm >= 320.0 || rainMmHr >= 100.0 || seismicMag >= 4.5);
    digitalWrite(SIREN_LED, alarm ? HIGH : LOW);
    if (alarm) tone(BUZZER_PIN, 1500, 300);

    char msg[256];
    snprintf(
      msg,
      sizeof(msg),
      "{\"station_id\":\"TN-DIS-01\",\"water_level_cm\":%.1f,\"rainfall_mm_hr\":%.1f,\"vibration_mag\":%.2f,\"alarm\":%s}",
      waterCm, rainMmHr, seismicMag, alarm ? "true" : "false"
    );
    mqtt.publish(MQTT_TOPIC, msg);
    Serial.println(msg);
  }
}
