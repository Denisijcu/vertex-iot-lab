#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT11
#define PIRPIN 3
#define BOTON 4
#define LED_R 5
#define LED_G 6
#define LED_B 7
#define LUZ A1

DHT dht(DHTPIN, DHTTYPE);

const unsigned long INTERVALO = 2000;
const unsigned long REBOTE = 50;
const char* NOMBRES[] = {"verde", "amarillo", "rojo"};

unsigned long ultimaLectura = 0;
unsigned long ultimoCambio = 0;
int movAnterior = LOW;
int lecturaAnterior = HIGH;
int botonEstable = HIGH;
int estado = 0;

void color(int r, int g, int b) {
  analogWrite(LED_R, r);
  analogWrite(LED_G, g);
  analogWrite(LED_B, b);
}

void mostrarEstado() {
  if (estado == 0) color(0, 255, 0);
  if (estado == 1) color(255, 90, 0);
  if (estado == 2) color(255, 0, 0);
}

int leerLuz() {
  long suma = 0;
  for (int i = 0; i < 10; i++) {
    suma += analogRead(LUZ);
  }
  return suma / 10;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIRPIN, INPUT);
  pinMode(BOTON, INPUT_PULLUP);
  pinMode(LED_R, OUTPUT);
  pinMode(LED_G, OUTPUT);
  pinMode(LED_B, OUTPUT);
  dht.begin();

  color(255, 0, 0); delay(700);
  color(0, 255, 0); delay(700);
  color(0, 0, 255); delay(700);
  mostrarEstado();
}

void loop() {
  int lectura = digitalRead(BOTON);
  if (lectura != lecturaAnterior) {
    ultimoCambio = millis();
    lecturaAnterior = lectura;
  }
  if (millis() - ultimoCambio > REBOTE && lectura != botonEstable) {
    botonEstable = lectura;
    if (botonEstable == LOW) {
      estado = (estado + 1) % 3;
      mostrarEstado();
      Serial.print("{\"evento\":\"boton\",\"estado\":\"");
      Serial.print(NOMBRES[estado]);
      Serial.println("\"}");
    }
  }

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
    int luz = leerLuz();

    if (isnan(h) || isnan(t)) {
      Serial.println("{\"error\":\"dht11\"}");
    } else {
      Serial.print("{\"temp_c\":");
      Serial.print(t, 1);
      Serial.print(",\"hum\":");
      Serial.print(h, 1);
      Serial.print(",\"mov\":");
      Serial.print(mov);
      Serial.print(",\"luz\":");
      Serial.print(luz);
      Serial.print(",\"estado\":\"");
      Serial.print(NOMBRES[estado]);
      Serial.println("\"}");
    }
  }
}
