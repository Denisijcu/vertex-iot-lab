#include <DHT.h>
#include <LiquidCrystal.h>

#define DHTPIN 2
#define DHTTYPE DHT11
#define PIRPIN 3
#define BOTON 4
#define LED_R 5
#define LED_G 6
#define LED_B 7
#define BOCINA 8
#define LUZ A1
#define SONIDO_AO A2
#define AGUA A0
#define AGUA_VCC 27
#define TRIG 24
#define ECHO 25

DHT dht(DHTPIN, DHTTYPE);
LiquidCrystal lcd(30, 31, 32, 33, 34, 35);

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
bool alarma = false;
bool tonoAgudo = false;
unsigned long ultimoTono = 0;
const unsigned long CADA_TONO = 350;
int vecesAgua = 0;

unsigned long ultimaDistancia = 0;
float tempAire = 25;
bool dhtFalla = false;
float distancias[3] = {SIN_ECO, SIN_ECO, SIN_ECO};
int turno = 0;

const unsigned long CADA_PANTALLA = 250;
unsigned long ultimaPantalla = 0;
const unsigned long REPARAR_PANTALLA = 5000;
unsigned long ultimaReparacion = 0;
float tempUltima = NAN;
float humUltima = NAN;
char fila0[17] = "";
char fila1[17] = "";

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

// Escribe una fila de 16 letras, solo si cambio, para que la pantalla no parpadee
void escribirFila(int fila, const char* texto, char* anterior) {
  char nueva[17];
  snprintf(nueva, sizeof(nueva), "%-16s", texto);
  if (strcmp(nueva, anterior) == 0) return;
  strcpy(anterior, nueva);
  lcd.setCursor(0, fila);
  lcd.print(nueva);
}

// Si un falso contacto revuelve las letras, esto las recupera solo
void repararPantalla() {
  lcd.begin(16, 2);
  fila0[0] = 0;
  fila1[0] = 0;
}

void mostrarPantalla(int mov) {
  char texto[40];
  char numero[12];

  if (isnan(tempUltima)) {
    snprintf(texto, sizeof(texto), "--.-C --%% MOV %s", mov ? "SI" : "NO");
  } else {
    dtostrf(tempUltima, 4, 1, numero);
    snprintf(texto, sizeof(texto), "%sC %d%% MOV %s", numero, (int)humUltima, mov ? "SI" : "NO");
  }
  escribirFila(0, texto, fila0);

  float dist = distanciaMedia();
  if (hayAgua) {
    snprintf(texto, sizeof(texto), "!! HAY AGUA !!");
  } else if (dist >= SIN_ECO) {
    snprintf(texto, sizeof(texto), "---cm %s", NOMBRES[estado]);
  } else {
    dtostrf(dist, 1, 1, numero);
    snprintf(texto, sizeof(texto), "%scm %s", numero, NOMBRES[estado]);
  }
  escribirFila(1, texto, fila1);
}

// Cada corte tiene un margen, para que el nivel no brinque cuando la luz esta en el borde
int clasificarLuz(int valor, int actual) {
  int corteOscuro = (actual == 0) ? 880 : 920;
  int corteFuerte = (actual == 2) ? 340 : 300;
  if (valor > corteOscuro) return 0;
  if (valor < corteFuerte) return 2;
  return 1;
}

void encenderAlarma() {
  alarma = true;
  ultimoTono = millis() - CADA_TONO;
  Serial.println("{\"evento\":\"alarma\",\"valor\":1}");
}

void apagarAlarma() {
  alarma = false;
  noTone(BOCINA);
  Serial.println("{\"evento\":\"alarma\",\"valor\":0}");
}

// Alterna dos tonos sin delay(), para que los sensores sigan leyendo
void sonarAlarma() {
  if (!alarma || millis() - ultimoTono < CADA_TONO) return;
  ultimoTono = millis();
  tonoAgudo = !tonoAgudo;
  tone(BOCINA, tonoAgudo ? 2400 : 1800);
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
    encenderAlarma();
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
  pinMode(BOCINA, OUTPUT);
  pinMode(AGUA_VCC, OUTPUT);
  digitalWrite(AGUA_VCC, LOW);
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  digitalWrite(TRIG, LOW);
  dht.begin();
  lcd.begin(16, 2);
  lcd.print("Vertex Guardian");
  lcd.setCursor(0, 1);
  lcd.print("Arrancando...");

  tone(BOCINA, 2000, 150);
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
  sonarAlarma();

  int s = analogRead(SONIDO_AO);
  if (s < sonMin) sonMin = s;
  if (s > sonMax) sonMax = s;

  if (millis() - inicioVentana >= VENTANA) {
    int golpe = sonMax - sonMin;
    if (golpe > ruidoMax) ruidoMax = golpe;
    // Con la alarma sonando no avisa ruidos, porque se oiria a si misma
    if (!alarma && golpe > UMBRAL_SONIDO && millis() - ultimoSonido > PAUSA_SONIDO) {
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
      if (alarma) {
        apagarAlarma();
        estado = 0;
      } else {
        estado = (estado + 1) % 3;
      }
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
    tempUltima = t;
    humUltima = h;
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
    Serial.print(",\"alarma\":");
    Serial.print(alarma ? 1 : 0);
    Serial.print(",\"estado\":\"");
    Serial.print(NOMBRES[estado]);
    Serial.println("\"}");
    ruidoMax = 0;
  }

  if (millis() - ultimaReparacion >= REPARAR_PANTALLA) {
    ultimaReparacion = millis();
    repararPantalla();
    mostrarPantalla(mov);
  }

  if (millis() - ultimaPantalla >= CADA_PANTALLA) {
    ultimaPantalla = millis();
    mostrarPantalla(mov);
  }
}
