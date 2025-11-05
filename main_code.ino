#include <WiFi.h>
#include <PubSubClient.h>

// --------------------
// Wi-Fi Credentials
// --------------------
const char* ssid = "Gupta";        // 🔹 Change this
const char* password = "gupta7750"; // 🔹 Change this

// --------------------
// MQTT Configuration
// --------------------
const char* mqtt_server = "broker.hivemq.com";
const int mqtt_port = 1883;
const char* mqtt_topic = "esp32/sensor/data";  // Same topic as Python script

WiFiClient espClient;
PubSubClient client(espClient);

unsigned long lastMsg = 0;

// --------------------
// Reconnect to MQTT
// --------------------
void reconnect() {
  while (!client.connected()) {
    Serial.print("Attempting MQTT connection...");
    if (client.connect("ESP32_Simulator")) {
      Serial.println("connected ✅");
    } else {
      Serial.print("failed, rc=");
      Serial.print(client.state());
      Serial.println(" → retrying in 5 seconds");
      delay(5000);
    }
  }
}

// --------------------
// Setup
// --------------------
void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\nConnecting to Wi-Fi...");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\n✅ Wi-Fi connected!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());

  client.setServer(mqtt_server, mqtt_port);
  reconnect();
}

// --------------------
// Main Loop
// --------------------
void loop() {
  if (!client.connected()) reconnect();
  client.loop();

  unsigned long now = millis();
  if (now - lastMsg > 2000) {  // Every 2 seconds
    lastMsg = now;

    // Generate simulated data
    float fakeTemp = random(200, 350) / 10.0;   // 20.0 - 35.0 °C
    float fakeSpeed = random(0, 250) / 10.0;    // 0 - 25.0 m/s
    int fakeBattery = random(30, 100);          // 30% - 100%
    int fakeFuel = random(10, 100);             // 10% - 100%

    // Generate fake status message
    String status;
    if (fakeTemp > 33) status = "OVERHEAT";
    else if (fakeBattery < 35) status = "LOW_BATTERY";
    else if (fakeFuel < 20) status = "LOW_FUEL";
    else status = "NORMAL";

    // Create JSON payload
    char msg[200];
    sprintf(
      msg,
      "{\"temperature_c\":%.2f,\"speed_m_s\":%.2f,\"battery\":%d,\"fuel\":%d,\"status\":\"%s\"}",
      fakeTemp, fakeSpeed, fakeBattery, fakeFuel, status.c_str()
    );

    // Print to Serial and publish
    Serial.print("Publishing → ");
    Serial.println(msg);
    client.publish(mqtt_topic, msg);
  }
}
