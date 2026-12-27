#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT11
#define PIRPIN 3

DHT dht(DHTPIN, DHTTYPE);

const unsigned long INTERVALO = 2000;
unsigned long ultimaLectura = 0;
int movAnterior = LOW;

void setup() {
  Serial.begin(115200);
  pinMode(PIRPIN, INPUT);
  dht.begin();
}

void loop() {
  int mov = digitalRead(PIRPIN);
  if (mov != movAnterior) {
    movAnterior = mov;
    Serial.print("{\"evento\":\"movimiento\",\"valor\":");
    Serial.print(mov);
    Serial.println("}");
  }

  if (millis() - ultimaLectura >= INTERVALO) {
    ultimaLectura = millis();
    float h = dht.readHumidity();
    float t = dht.readTemperature();

    if (isnan(h) || isnan(t)) {
      Serial.println("{\"error\":\"dht11\"}");
    } else {
      Serial.print("{\"temp_c\":");
      Serial.print(t, 1);
      Serial.print(",\"hum\":");
      Serial.print(h, 1);
      Serial.print(",\"mov\":");
      Serial.print(mov);
      Serial.println("}");
    }
  }
}
