#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT11
#define PIRPIN 3
#define BOTON 4
#define LED_R 5
#define LED_G 6
#define LED_B 7
#define LUZ A1
#define SONIDO_AO A2
#define AGUA A0
#define AGUA_VCC 27
#define TRIG 24
#define ECHO 25

DHT dht(DHTPIN, DHTTYPE);

const unsigned long INTERVALO = 2000;
const unsigned long REBOTE = 50;
const unsigned long VENTANA = 50;
const unsigned long PAUSA_SONIDO = 1000;
const int UMBRAL_SONIDO = 200;
const int AGUA_ALTA = 100;
const int AGUA_BAJA = 70;
const unsigned long CADA_DISTANCIA = 500;
const unsigned long ESPERA_ECO = 25000;
const float SIN_ECO = 999;
const char* NOMBRES[] = {"verde", "amarillo", "rojo"};
const char* NIVELES[] = {"oscuro", "normal", "fuerte"};

unsigned long ultimaLectura = 0;
unsigned long ultimoCambio = 0;
unsigned long ultimaLuz = 0;
int movAnterior = LOW;
int lecturaAnterior = HIGH;
int botonEstable = HIGH;
int estado = 0;

int luz = 0;
int nivelLuz = 1;
int candidato = 1;
int veces = 0;

bool hayAgua = false;
int vecesAgua = 0;

unsigned long ultimaDistancia = 0;
float tempAire = 25;
bool dhtFalla = false;
float distancias[3] = {SIN_ECO, SIN_ECO, SIN_ECO};
int turno = 0;

int sonMin = 1023;
int sonMax = 0;
int ruidoMax = 0;
unsigned long inicioVentana = 0;
unsigned long ultimoSonido = 0;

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
  analogRead(LUZ);
  for (int i = 0; i < 10; i++) {
    suma += analogRead(LUZ);
  }
  analogRead(SONIDO_AO);
  return suma / 10;
}

// El sensor de agua solo recibe corriente mientras se lee, para que no se corroa
int leerAgua() {
  digitalWrite(AGUA_VCC, HIGH);
  delay(10);
  analogRead(AGUA);
  long suma = 0;
  for (int i = 0; i < 5; i++) {
    suma += analogRead(AGUA);
  }
  digitalWrite(AGUA_VCC, LOW);
  analogRead(SONIDO_AO);
  return suma / 5;
}

// Manda un pitido que no se oye y mide cuanto tarda el eco en volver.
// El sonido viaja mas rapido con calor, por eso usa la temperatura del DHT11.
float leerDistancia() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(4);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long eco = pulseIn(ECHO, HIGH, ESPERA_ECO);
  if (eco == 0) return SIN_ECO;
  float cmPorMicro = 0.03313 + 0.0000606 * tempAire;
  return eco * cmPorMicro / 2;
}

// La del medio de las tres ultimas, para que una lectura loca no cuente
float distanciaMedia() {
  float a = distancias[0], b = distancias[1], c = distancias[2];
  return max(min(a, b), min(max(a, b), c));
}

// Cada corte tiene un margen, para que el nivel no brinque cuando la luz esta en el borde
int clasificarLuz(int valor, int actual) {
  int corteOscuro = (actual == 0) ? 880 : 920;
  int corteFuerte = (actual == 2) ? 340 : 300;
  if (valor > corteOscuro) return 0;
  if (valor < corteFuerte) return 2;
  return 1;
}

// Alarma: sube con dos lecturas mojadas seguidas y baja con dos por debajo del corte bajo
void revisarAgua(int valor) {
  bool cambia = hayAgua ? (valor < AGUA_BAJA) : (valor >= AGUA_ALTA);
  vecesAgua = cambia ? vecesAgua + 1 : 0;
  if (vecesAgua < 2) return;

  vecesAgua = 0;
  hayAgua = !hayAgua;
  if (hayAgua) {
    estado = 2;
    mostrarEstado();
  }
  Serial.print("{\"evento\":\"inundacion\",\"valor\":");
  Serial.print(hayAgua ? 1 : 0);
  Serial.println("}");
}

void setup() {
  Serial.begin(115200);
  pinMode(PIRPIN, INPUT);
  pinMode(BOTON, INPUT_PULLUP);
  pinMode(LED_R, OUTPUT);
  pinMode(LED_G, OUTPUT);
  pinMode(LED_B, OUTPUT);
  pinMode(AGUA_VCC, OUTPUT);
  digitalWrite(AGUA_VCC, LOW);
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  digitalWrite(TRIG, LOW);
  dht.begin();

  color(255, 0, 0); delay(700);
  color(0, 255, 0); delay(700);
  color(0, 0, 255); delay(700);
  mostrarEstado();

  luz = leerLuz();
  nivelLuz = clasificarLuz(luz, 1);
  candidato = nivelLuz;
  inicioVentana = millis();
}

void loop() {
  int s = analogRead(SONIDO_AO);
  if (s < sonMin) sonMin = s;
  if (s > sonMax) sonMax = s;

  if (millis() - inicioVentana >= VENTANA) {
    int golpe = sonMax - sonMin;
    if (golpe > ruidoMax) ruidoMax = golpe;
    if (golpe > UMBRAL_SONIDO && millis() - ultimoSonido > PAUSA_SONIDO) {
      ultimoSonido = millis();
      Serial.print("{\"evento\":\"sonido\",\"nivel\":");
      Serial.print(golpe);
      Serial.println("}");
    }
    sonMin = 1023;
    sonMax = 0;
    inicioVentana = millis();
  }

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

  if (millis() - ultimaLuz >= 200) {
    ultimaLuz = millis();
    luz = leerLuz();
    int nuevo = clasificarLuz(luz, nivelLuz);
    if (nuevo == candidato) {
      if (veces < 3) veces++;
    } else {
      candidato = nuevo;
      veces = 1;
    }
    if (veces >= 3 && candidato != nivelLuz) {
      nivelLuz = candidato;
      Serial.print("{\"evento\":\"luz\",\"nivel\":\"");
      Serial.print(NIVELES[nivelLuz]);
      Serial.println("\"}");
    }
  }

  if (millis() - ultimaDistancia >= CADA_DISTANCIA) {
    ultimaDistancia = millis();
    distancias[turno] = leerDistancia();
    turno = (turno + 1) % 3;
  }

  if (millis() - ultimaLectura >= INTERVALO) {
    ultimaLectura = millis();
    float h = dht.readHumidity();
    float t = dht.readTemperature();
    int agua = leerAgua();
    revisarAgua(agua);

    // Si el DHT11 falla, avisa una vez y los demas sensores siguen saliendo
    bool falla = isnan(h) || isnan(t);
    if (falla && !dhtFalla) Serial.println("{\"error\":\"dht11\"}");
    dhtFalla = falla;
    if (!falla) tempAire = t;
    float dist = distanciaMedia();

    Serial.print("{\"temp_c\":");
    if (falla) Serial.print("null"); else Serial.print(t, 1);
    Serial.print(",\"hum\":");
    if (falla) Serial.print("null"); else Serial.print(h, 1);
    Serial.print(",\"mov\":");
    Serial.print(mov);
    Serial.print(",\"luz\":\"");
    Serial.print(NIVELES[nivelLuz]);
    Serial.print("\",\"luz_n\":");
    Serial.print(luz);
    Serial.print(",\"ruido\":");
    Serial.print(ruidoMax);
    Serial.print(",\"agua\":");
    Serial.print(agua);
    Serial.print(",\"dist_cm\":");
    if (dist >= SIN_ECO) {
      Serial.print("null");
    } else {
      Serial.print(dist, 1);
    }
    Serial.print(",\"estado\":\"");
    Serial.print(NOMBRES[estado]);
    Serial.println("\"}");
    ruidoMax = 0;
  }
}
