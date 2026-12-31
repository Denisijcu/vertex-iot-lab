// Lab 24: un sensor en otro cuarto. NodeMCU o HiLetgo (ESP8266) por WiFi y MQTT con clave.
// Copia secretos.ejemplo.h como secretos.h y pon tus datos ahi. Ese archivo no va al repositorio.
#include <ESP8266WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>
#include "secretos.h"

#define PIR D5
#define DHTPIN D2

const unsigned long CADA_ENVIO = 5000;
const unsigned long CADA_INTENTO = 5000;

WiFiClient red;
PubSubClient mqtt(red);
DHT dht(DHTPIN, DHT11);
char tema[60];
int movAnterior = -1;
unsigned long ultimoEnvio = 0;
unsigned long ultimoIntento = 0;

void enviar(int mov) {
  float t = dht.readTemperature();
  float h = dht.readHumidity();
  char temp[8] = "null", hum[8] = "null", texto[160];
  if (!isnan(t)) dtostrf(t, 1, 1, temp);
  if (!isnan(h)) dtostrf(h, 1, 0, hum);
  snprintf(texto, sizeof(texto), "{\"mov\":%d,\"temp_c\":%s,\"hum\":%s,\"rssi\":%d,\"segundos\":%lu}",
           mov, temp, hum, (int)WiFi.RSSI(), millis() / 1000);
  bool bien = mqtt.publish(tema, texto);
  Serial.println(bien ? texto : "{\"error\":\"no_se_envio\"}");
  ultimoEnvio = millis();
}

// Intenta cada 5 segundos y sigue: el sensor nunca se queda trabado esperando la red
void conectar() {
  if (millis() - ultimoIntento < CADA_INTENTO) return;
  ultimoIntento = millis();
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("{\"evento\":\"wifi\",\"valor\":\"buscando\"}");
    return;
  }
  if (mqtt.connect("guardian-nodo-" NODO, MQTT_USUARIO, MQTT_CLAVE)) {
    Serial.println("{\"evento\":\"mqtt\",\"valor\":\"conectado\"}");
    movAnterior = -1;
  } else {
    // 4 y 5: usuario o clave mala. -2: no llega a la PC (direccion o firewall)
    Serial.print("{\"error\":\"mqtt\",\"codigo\":");
    Serial.print(mqtt.state());
    Serial.println("}");
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIR, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  dht.begin();
  snprintf(tema, sizeof(tema), "guardian/nodo/%s", NODO);
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_NOMBRE, WIFI_CLAVE);
  mqtt.setServer(MQTT_HOST, MQTT_PUERTO);
  mqtt.setSocketTimeout(3);
}

void loop() {
  bool listo = mqtt.connected();
  // En esta placa la luz prende con LOW
  digitalWrite(LED_BUILTIN, listo ? LOW : HIGH);
  if (!listo) { conectar(); return; }
  mqtt.loop();
  int mov = digitalRead(PIR);
  if (mov != movAnterior || millis() - ultimoEnvio >= CADA_ENVIO) {
    movAnterior = mov;
    enviar(mov);
  }
}
