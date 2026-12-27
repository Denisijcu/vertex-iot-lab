#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT11

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(115200);
  dht.begin();
}

void loop() {
  delay(2000);
  float h = dht.readHumidity();
  float t = dht.readTemperature();

  if (isnan(h) || isnan(t)) {
    Serial.println("{\"error\":\"dht11\"}");
    return;
  }

  Serial.print("{\"temp_c\":");
  Serial.print(t, 1);
  Serial.print(",\"hum\":");
  Serial.print(h, 1);
  Serial.println("}");
}
