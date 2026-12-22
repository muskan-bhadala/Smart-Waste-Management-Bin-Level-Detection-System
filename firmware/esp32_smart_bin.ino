/*
  Smart Waste Bin ESP32 firmware starter
  HC-SR04: TRIG GPIO5, ECHO GPIO18 (ECHO MUST use 5V-to-3.3V voltage divider)
  Set Wi-Fi credentials and MQTT broker before flashing.
  Demo broker: broker.hivemq.com (public, insecure; use only for test payloads).
*/
#include <WiFi.h>
#include <PubSubClient.h>

#define TRIG_PIN 5
#define ECHO_PIN 18
const float BIN_DEPTH_CM = 30.0;
const float ALERT_THRESHOLD = 80.0;

const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* MQTT_HOST = "broker.hivemq.com";
const int MQTT_PORT = 1883;
const char* BIN_ID = "BIN-001";

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

float readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW); delayMicroseconds(3);
  digitalWrite(TRIG_PIN, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long duration = pulseIn(ECHO_PIN, HIGH, 30000UL);
  if (duration == 0) return -1.0; // timeout/invalid echo
  return (duration * 0.0343f) / 2.0f;
}
float calcLevel(float distanceCm) {
  float pct = 100.0f * (BIN_DEPTH_CM - distanceCm) / BIN_DEPTH_CM;
  if (pct < 0) pct = 0;
  if (pct > 100) pct = 100;
  return pct;
}
void reconnectMqtt() {
  while (!mqtt.connected()) {
    String clientId = String("smartbin-") + BIN_ID + "-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    if (mqtt.connect(clientId.c_str())) break;
    delay(2000);
  }
}
void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT); pinMode(ECHO_PIN, INPUT);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.println("\nWi-Fi connected");
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
}
void loop() {
  if (!mqtt.connected()) reconnectMqtt();
  mqtt.loop();
  float distance = readDistanceCm();
  if (distance < 0) { Serial.println("Invalid ultrasonic echo"); delay(5000); return; }
  float level = calcLevel(distance);
  char payload[160];
  snprintf(payload, sizeof(payload), "{\"bin_id\":\"%s\",\"distance_cm\":%.1f,\"level\":%.1f}",
           BIN_ID, distance, level);
  String topic = String("smartbin/") + BIN_ID + "/data";
  mqtt.publish(topic.c_str(), payload);
  if (level >= ALERT_THRESHOLD) {
    String alertTopic = String("smartbin/") + BIN_ID + "/alert";
    mqtt.publish(alertTopic.c_str(), "ALMOST_FULL");
  }
  Serial.println(payload);
  delay(5000);
}
