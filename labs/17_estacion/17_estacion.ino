#include <DHT.h>
#include <LiquidCrystal.h>
#include <Servo.h>
#include <Wire.h>
#include <EEPROM.h>

#define DHTPIN 2
#define DHTTYPE DHT11
#define PIRPIN 3
#define BOTON 4
#define LED_R 5
#define LED_G 6
#define LED_B 7
#define BOCINA 8
#define SERVO 10
#define LUZ A1
#define SONIDO_AO A2
#define AGUA A0
#define AGUA_VCC 27
#define TRIG 24
#define ECHO 25
#define RELE 26
#define CONTACTO 23
#define CAJA_SDA 39
#define CAJA_SCL 40
#define MATRIZ_DIN 36
#define MATRIZ_CLK 37
#define MATRIZ_CS 38
#define LECTOR_MISO 50
#define LECTOR_MOSI 51
#define LECTOR_SCK 52
#define LECTOR_SDA 53

DHT dht(DHTPIN, DHTTYPE);
LiquidCrystal lcd(30, 31, 32, 33, 34, 35);
Servo cerradura;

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

// Si los iconos salen acostados, cambia GIRO: 0, 1, 2 o 3 cuartos de vuelta
const int GIRO = 1;
const bool ESPEJO = false;
const int BRILLO = 1;
enum { LETRA_F, CARITA, ALERTA, EQUIS, GOTA, VACIO, CANDADO };
const byte ICONOS[7][8] = {
  {B01111110, B01100000, B01100000, B01111100, B01100000, B01100000, B01100000, B00000000},
  {B00111100, B01000010, B10100101, B10000001, B10100101, B10011001, B01000010, B00111100},
  {B00011000, B00011000, B00011000, B00011000, B00011000, B00000000, B00011000, B00011000},
  {B10000001, B01000010, B00100100, B00011000, B00011000, B00100100, B01000010, B10000001},
  {B00011000, B00011000, B00111100, B01111110, B11111111, B11111111, B01111110, B00111100},
  {0, 0, 0, 0, 0, 0, 0, 0},
  {B00111100, B01100110, B01100000, B01100000, B11111111, B11100111, B11100111, B11111111}
};
int iconoActual = -1;

const int ANGULO_CERRADA = 10;
const int ANGULO_ABIERTA = 100;
const unsigned long PASO_SERVO = 15;
const unsigned long TIEMPO_ABIERTA = 5000;
const unsigned long BOTON_LARGO = 1000;
bool abierta = false;
bool servoActivo = false;
int angulo = ANGULO_CERRADA;
unsigned long ultimoPaso = 0;
unsigned long momentoAbierta = 0;
unsigned long inicioPulsacion = 0;
bool pulsacionUsada = false;

// Si el motor gira cuando deberia estar parado, cambia HIGH por LOW
const int RELE_ENCENDIDO = HIGH;
const float MARGEN_TEMP = 1.0;
const unsigned long DESCANSO_RELE = 10000;
const unsigned long TIEMPO_PRUEBA = 5000;
const int MUESTRAS = 10;
float umbralTemp = 28.0;
float temps[MUESTRAS];
int cuantasTemps = 0;
int turnoTemp = 0;
int fallasDht = 0;
bool ventilador = false;
bool enPrueba = false;
unsigned long inicioPrueba = 0;
unsigned long ultimoRele = 0;


// Reloj DS1307: SDA al pin 20 y SCL al 21
const byte RELOJ = 0x68;
const char COMPILADO[] = __DATE__ " " __TIME__;
const int SEGUNDOS_SUBIDA = 12;
struct Fecha { int anio; byte mes, dia, hora, minuto, segundo; };
Fecha ahora;
bool hayHora = false;
bool horaSegura = false;
const int EE_HORA_SEGURA = 8;
int avisoReloj = 0;
unsigned long ultimoReloj = 0;
char ordenHora[21];
int letrasHora = -1;

// Lector RC522, a 3.3 V. El Mega nunca le manda 5 V: para un 0 baja la linea,
// y para un 1 la suelta y la resistencia de 1k la sube a 3.3 V.
// Por eso no usa la libreria SPI, que si manda 5 V. No la cambies por ella.
// Las tarjetas se guardan en la EEPROM: en la 16 cuantas hay, y desde la 17 cada una
const int MAX_TARJETAS = 4;
const int EE_CUANTAS = 16;
const int EE_TARJETAS = 17;
const byte LARGO_NUMERO = 4;
const unsigned long CADA_TARJETA = 250;
const unsigned long CADA_CHEQUEO = 3000;
const unsigned long TIEMPO_REGISTRO = 15000;
const unsigned long TIEMPO_AVISO = 2500;
const unsigned long TARJETA_FUERA = 1000;
byte numero[5];
bool hayTarjeta = false;
unsigned long ultimaVista = 0;
bool lectorBien = false;
int fallaAnterior = -1;
bool registrando = false;
unsigned long inicioRegistro = 0;
unsigned long ultimaTarjeta = 0;
unsigned long ultimoChequeo = 0;
unsigned long inicioAviso = 0;
const char* avisoPantalla = NULL;

// Teclado 4x4. Mirandolo de frente, la primera pata de la izquierda va al A15 y la ultima al A8
const byte FILAS[4] = {A15, A14, A13, A12};
const byte COLUMNAS[4] = {A11, A10, A9, A8};
const char TECLAS[4][4] = {
  {'1', '2', '3', 'A'}, {'4', '5', '6', 'B'}, {'7', '8', '9', 'C'}, {'*', '0', '#', 'D'}
};
const unsigned long CADA_TECLADO = 20;
unsigned long ultimoTeclado = 0;
unsigned long ultimaPulsada = 0;
char teclaVista = 0;
char teclaFirme = 0;
bool probandoTeclas = false;
unsigned long inicioTeclas = 0;
char teclaProbada = '-';

// Doble factor: primero la tarjeta y despues la clave.
// La clave no esta en este archivo ni sale por el puerto: se pone con el teclado
// y se guarda en la EEPROM desde la 40, con una marca delante.
enum { NADIE, PIDE_CLAVE, CLAVE_NUEVA, CLAVE_REPITE };
const int EE_CLAVE = 40;
const byte MARCA_CLAVE = 0xA5;
const byte LARGO_CLAVE = 4;
const int MAX_FALLOS = 3;
const unsigned long TIEMPO_CLAVE = 15000;
const unsigned long TIEMPO_CASTIGO = 30000;
int paso = NADIE;
char escrita[LARGO_CLAVE + 1] = "";
char primera[LARGO_CLAVE + 1] = "";
byte letras = 0;
int fallos = 0;
bool castigado = false;
unsigned long inicioCastigo = 0;
unsigned long ultimoToque = 0;

// Contacto magnetico HW-497: con el iman cerca da LOW, que es puerta cerrada
bool contactoAbierto = false;
int contactoVisto = -1;
unsigned long cambioContacto = 0;

// GY-521: siente si mueven o inclinan la caja. Va en su propio par de cables
// y no con el reloj, porque los dos usan la misma direccion y el reloj trabaja a 5 V
const byte CAJA = 0x68;
const unsigned long CADA_CAJA = 40;
const float SACUDIDA = 0.12;
const float GRADOS_CAJA = 12;
const int FALLAS_CAJA = 25;
bool cajaBien = false;
int cajaAvisada = -1;
int fallasCaja = 0;
unsigned long ultimaCaja = 0;
unsigned long ultimoIntentoCaja = 0;
float lento[3] = {0, 0, 1};
float referencia[3] = {0, 0, 1};
int muestrasCaja = 0;
float inclinacion = 0;
float sacudidaMax = 0;
int sacudidas = 0;
unsigned long inicioSacudidas = 0;
unsigned long inicioInclinada = 0;
unsigned long ultimoAvisoCaja = 0;
unsigned long ultimoServo = 0;

// Vigilancia: la tecla A la activa; la tarjeta con su clave la quita.
// Sin vigilar solo avisa. Vigilando, ademas suena la sirena.
const unsigned long TIEMPO_SALIR = 10000;
bool vigilando = false;
bool porVigilar = false;
unsigned long inicioSalir = 0;
const char* causaAlarma = NULL;

// Prueba de una hora: 'h' la empieza. Cuenta cuantos segundos estuvo sin contestar
// cada sensor que se puede comprobar, y cuanto tardo la vuelta mas larga del loop
const unsigned long LARGO_PRUEBA = 3600000UL;
const unsigned long CADA_SALUD = 300000UL;
const int EE_PRUEBA = 9;
enum { S_DHT, S_CAJA, S_RELOJ, S_LECTOR, CUANTOS_S };
const char* SENSORES[] = {"dht11_s", "gy521_s", "reloj_s", "lector_s"};
unsigned int segundosMal[CUANTOS_S];
bool probandoHora = false;
bool horaCumplida = false;
bool horaLimpia = false;
unsigned long inicioHora = 0;
unsigned long ultimaSalud = 0;
unsigned long ultimoSegundo = 0;
unsigned long vueltaMax = 0;

// Al callar la sirena con el boton, la vigilancia espera medio minuto antes de volver
// a sonar: apretar el boton tambien mueve la caja
const unsigned long TIEMPO_CALLADA = 30000;
bool callada = false;
unsigned long inicioCallada = 0;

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

// Promedio de las 10 ultimas temperaturas (20 segundos), para que un brinco no cuente
float tempPromedio() {
  if (cuantasTemps == 0) return NAN;
  float suma = 0;
  for (int i = 0; i < cuantasTemps; i++) suma += temps[i];
  return suma / cuantasTemps;
}

void guardarTemp(float t) {
  temps[turnoTemp] = t;
  turnoTemp = (turnoTemp + 1) % MUESTRAS;
  if (cuantasTemps < MUESTRAS) cuantasTemps++;
}

void ponerVentilador(bool encender) {
  if (encender == ventilador) return;
  ventilador = encender;
  ultimoRele = millis();
  digitalWrite(RELE, ventilador ? RELE_ENCENDIDO : !RELE_ENCENDIDO);
  Serial.print("{\"evento\":\"ventilador\",\"valor\":");
  Serial.print(ventilador ? 1 : 0);
  Serial.println("}");
}

// Arranca al llegar al umbral y para un grado mas abajo.
// Descansa 10 segundos entre cambios, para no gastar el rele.
void revisarVentilador() {
  if (enPrueba) {
    if (millis() - inicioPrueba < TIEMPO_PRUEBA) return;
    enPrueba = false;
    ponerVentilador(false);
    return;
  }
  // Sin temperatura confiable, el ventilador se queda apagado
  if (cuantasTemps < 5 || fallasDht >= 5) {
    ponerVentilador(false);
    return;
  }
  if (ultimoRele > 0 && millis() - ultimoRele < DESCANSO_RELE) return;
  float promedio = tempPromedio();
  if (promedio >= umbralTemp) ponerVentilador(true);
  if (promedio <= umbralTemp - MARGEN_TEMP) ponerVentilador(false);
}

void cambiarUmbral(float cuanto) {
  umbralTemp = constrain(umbralTemp + cuanto, 15.0, 45.0);
  Serial.print("{\"evento\":\"umbral\",\"valor\":");
  Serial.print(umbralTemp, 1);
  Serial.println("}");
}

byte aBcd(byte n) { return (n / 10) * 16 + n % 10; }
byte deBcd(byte n) { return (n / 16) * 10 + n % 16; }

byte diasDelMes(int anio, byte mes) {
  if (mes == 2) return (anio % 4 == 0) ? 29 : 28;
  if (mes == 4 || mes == 6 || mes == 9 || mes == 11) return 30;
  return 31;
}

bool fechaValida(const Fecha& f) {
  return f.anio >= 2025 && f.anio <= 2099 && f.mes >= 1 && f.mes <= 12 &&
         f.dia >= 1 && f.dia <= diasDelMes(f.anio, f.mes) &&
         f.hora < 24 && f.minuto < 60 && f.segundo < 60;
}

// Devuelve 1 si hay hora, 2 si el reloj contesta pero la perdio, 3 si no contesta
int leerReloj(Fecha& f) {
  Wire.beginTransmission(RELOJ);
  Wire.write((byte)0);
  if (Wire.endTransmission() != 0) return 3;
  if (Wire.requestFrom(RELOJ, (byte)7) != 7) return 3;
  byte seg = Wire.read();
  f.minuto = deBcd(Wire.read() & 0x7F);
  f.hora = deBcd(Wire.read() & 0x3F);
  Wire.read();
  f.dia = deBcd(Wire.read() & 0x3F);
  f.mes = deBcd(Wire.read() & 0x1F);
  f.anio = 2000 + deBcd(Wire.read());
  f.segundo = deBcd(seg & 0x7F);
  // El bit 7 de los segundos dice que el reloj esta parado
  if ((seg & 0x80) || !fechaValida(f)) return 2;
  return 1;
}

bool ponerReloj(const Fecha& f) {
  Wire.beginTransmission(RELOJ);
  Wire.write((byte)0);
  Wire.write(aBcd(f.segundo));
  Wire.write(aBcd(f.minuto));
  Wire.write(aBcd(f.hora));
  Wire.write((byte)1);
  Wire.write(aBcd(f.dia));
  Wire.write(aBcd(f.mes));
  Wire.write(aBcd(f.anio - 2000));
  return Wire.endTransmission() == 0;
}

void imprimirHora(const Fecha& f) {
  char texto[24];
  snprintf(texto, sizeof(texto), "%04d-%02d-%02dT%02d:%02d:%02d",
           f.anio, f.mes, f.dia, f.hora, f.minuto, f.segundo);
  Serial.print(texto);
}

void avisarReloj(const char* valor) {
  Serial.print("{\"evento\":\"reloj\",\"valor\":\"");
  Serial.print(valor);
  Serial.println("\"}");
}

// La fecha en que la PC compilo este programa: "Dec 29 2026 10:05:30"
Fecha fechaCompilado() {
  const char* meses = "JanFebMarAprMayJunJulAugSepOctNovDec";
  Fecha f;
  f.mes = 1;
  for (int i = 0; i < 12; i++) {
    if (strncmp(COMPILADO, meses + i * 3, 3) == 0) f.mes = i + 1;
  }
  f.dia = atoi(COMPILADO + 4);
  f.anio = atoi(COMPILADO + 7);
  f.hora = atoi(COMPILADO + 12);
  f.minuto = atoi(COMPILADO + 15);
  // Se le suma lo que tarda en subir, sin pasarse del minuto 59
  int seg = atoi(COMPILADO + 18) + SEGUNDOS_SUBIDA;
  if (seg >= 60 && f.minuto < 59) { f.minuto++; seg -= 60; }
  f.segundo = min(seg, 59);
  return f;
}

bool esDespues(const Fecha& a, const Fecha& b) {
  if (a.anio != b.anio) return a.anio > b.anio;
  if (a.mes != b.mes) return a.mes > b.mes;
  if (a.dia != b.dia) return a.dia > b.dia;
  long sa = a.hora * 3600L + a.minuto * 60 + a.segundo;
  long sb = b.hora * 3600L + b.minuto * 60 + b.segundo;
  return sa > sb;
}

void marcarHora(bool segura) {
  horaSegura = segura;
  EEPROM.update(EE_HORA_SEGURA, segura ? 1 : 0);
}

// Un programa recien compilado trae la hora de la PC. Solo se usa si el reloj esta
// en blanco o atrasado, porque el IDE a veces sube de nuevo una compilacion vieja.
// Si el reloj perdio la hora con el mismo programa, arranca desde la hora en que se
// compilo y la marca como dudosa: anda, pero hay que corregirla con la orden T.
void iniciarReloj() {
  Wire.begin();
  Wire.setWireTimeout(3000, true);
  horaSegura = EEPROM.read(EE_HORA_SEGURA) == 1;
  Fecha enReloj;
  int resultado = leerReloj(enReloj);
  if (resultado == 3) return;
  uint32_t huella = 5381;
  for (const char* p = COMPILADO; *p; p++) huella = huella * 33 + *p;
  uint32_t guardada = 0;
  EEPROM.get(0, guardada);
  bool nuevo = guardada != huella;
  Fecha compilado = fechaCompilado();
  if (resultado == 2 || (nuevo && esDespues(compilado, enReloj))) {
    if (!ponerReloj(compilado)) return;
    marcarHora(nuevo);
    avisarReloj(nuevo ? "puesto_en_hora" : "hora_dudosa");
  }
  if (nuevo) EEPROM.put(0, huella);
}

// Lee la hora dos veces por segundo. Si algo falla, avisa una vez y los demas siguen
void revisarReloj() {
  if (millis() - ultimoReloj < 500) return;
  ultimoReloj = millis();
  int resultado = leerReloj(ahora);
  hayHora = (resultado == 1);
  if (resultado == avisoReloj) return;
  avisoReloj = resultado;
  if (resultado == 1) avisarReloj("bien");
  if (resultado == 2) {
    avisarReloj("perdio_la_hora");
    if (ponerReloj(fechaCompilado())) {
      marcarHora(false);
      avisarReloj("hora_dudosa");
    }
  }
  if (resultado == 3) Serial.println("{\"error\":\"reloj\"}");
}

// Los registros del RC522 que hacen falta
enum { R_ORDEN = 0x01, R_AVISOS = 0x04, R_ERROR = 0x06, R_DATOS = 0x09, R_CUANTOS = 0x0A,
       R_BITS = 0x0D, R_CHOQUE = 0x0E, R_MODO = 0x11, R_TX = 0x12, R_RX = 0x13,
       R_ANTENA = 0x14, R_ASK = 0x15, R_ANCHO = 0x24, R_RELOJ = 0x2A, R_DIVISOR = 0x2B,
       R_ESPERA_H = 0x2C, R_ESPERA_L = 0x2D, R_VERSION = 0x37 };

void linea(byte pin, bool alto) {
  pinMode(pin, alto ? INPUT : OUTPUT);
}

byte pasarByte(byte sale) {
  byte entra = 0;
  for (int i = 7; i >= 0; i--) {
    linea(LECTOR_MOSI, bitRead(sale, i));
    linea(LECTOR_SCK, true);
    entra = (entra << 1) | digitalRead(LECTOR_MISO);
    linea(LECTOR_SCK, false);
  }
  return entra;
}

void escribirLector(byte registro, byte valor) {
  linea(LECTOR_SDA, false);
  pasarByte(registro << 1);
  pasarByte(valor);
  linea(LECTOR_SDA, true);
}

byte leerLector(byte registro) {
  linea(LECTOR_SDA, false);
  pasarByte(0x80 | (registro << 1));
  byte valor = pasarByte(0);
  linea(LECTOR_SDA, true);
  return valor;
}

void prepararLector() {
  escribirLector(R_ORDEN, 0x0F);
  delay(50);
  escribirLector(R_TX, 0);
  escribirLector(R_RX, 0);
  escribirLector(R_ANCHO, 0x26);
  // Si ninguna tarjeta contesta en 5 ms, sigue con lo demas
  escribirLector(R_RELOJ, 0x80);
  escribirLector(R_DIVISOR, 0xA9);
  escribirLector(R_ESPERA_H, 0);
  escribirLector(R_ESPERA_L, 200);
  escribirLector(R_ASK, 0x40);
  escribirLector(R_MODO, 0x3D);
  escribirLector(R_ANTENA, leerLector(R_ANTENA) | 0x03);
}

// Le habla a la tarjeta y guarda la respuesta. Devuelve cuantos bytes contesto
byte hablarTarjeta(const byte* manda, byte cuantos, byte bits, byte* recibe, byte espacio) {
  escribirLector(R_ORDEN, 0);
  escribirLector(R_AVISOS, 0x7F);
  escribirLector(R_CUANTOS, 0x80);
  for (byte i = 0; i < cuantos; i++) escribirLector(R_DATOS, manda[i]);
  escribirLector(R_BITS, bits);
  escribirLector(R_ORDEN, 0x0C);
  escribirLector(R_BITS, bits | 0x80);
  unsigned long inicio = millis();
  while (true) {
    byte avisos = leerLector(R_AVISOS);
    if (avisos & 0x30) break;
    if ((avisos & 0x01) || millis() - inicio > 20) return 0;
  }
  if (leerLector(R_ERROR) & 0x1B) return 0;
  byte llegaron = leerLector(R_CUANTOS);
  if (llegaron > espacio) return 0;
  for (byte i = 0; i < llegaron; i++) recibe[i] = leerLector(R_DATOS);
  return llegaron;
}

// Pregunta si hay una tarjeta y le pide su numero. El quinto byte sirve para comprobarlo
bool leerNumero() {
  const byte llamar = 0x26;
  const byte pedir[2] = {0x93, 0x20};
  byte respuesta[2];
  escribirLector(R_CHOQUE, leerLector(R_CHOQUE) & 0x7F);
  if (hablarTarjeta(&llamar, 1, 7, respuesta, 2) != 2) return false;
  if (hablarTarjeta(pedir, 2, 0, numero, 5) != 5) return false;
  return (numero[0] ^ numero[1] ^ numero[2] ^ numero[3]) == numero[4];
}

int cuantasTarjetas() {
  byte n = EEPROM.read(EE_CUANTAS);
  return n <= MAX_TARJETAS ? n : 0;
}

bool tarjetaConocida() {
  int total = cuantasTarjetas();
  for (int i = 0; i < total; i++) {
    int lugar = EE_TARJETAS + i * LARGO_NUMERO;
    bool igual = true;
    for (byte k = 0; igual && k < LARGO_NUMERO; k++) {
      igual = EEPROM.read(lugar + k) == numero[k];
    }
    if (igual) return true;
  }
  return false;
}

void guardarTarjeta() {
  int total = cuantasTarjetas();
  int lugar = EE_TARJETAS + total * LARGO_NUMERO;
  for (byte k = 0; k < LARGO_NUMERO; k++) EEPROM.update(lugar + k, numero[k]);
  EEPROM.update(EE_CUANTAS, total + 1);
}

// De la tarjeta solo salen los 4 ultimos digitos, para no publicar el numero completo
void avisarTarjeta(const char* valor, bool conNumero) {
  Serial.print("{\"evento\":\"tarjeta\",\"valor\":\"");
  Serial.print(valor);
  Serial.print("\"");
  if (conNumero) {
    char fin[5];
    snprintf(fin, sizeof(fin), "%02X%02X", numero[2], numero[3]);
    Serial.print(",\"fin\":\"");
    Serial.print(fin);
    Serial.print("\"");
  }
  Serial.println("}");
}

void mensaje(const char* texto) {
  avisoPantalla = texto;
  inicioAviso = millis();
}

// Con la alarma sonando no pita, para no cortar la sirena.
// Mientras se escribe la clave la sirena espera, y las teclas si pitan
void pitar(int tono, int dura) {
  if (alarma && paso != PIDE_CLAVE) return;
  tone(BOCINA, tono, dura);
  ultimoSonido = millis();
}

// Baja la linea, la suelta y mira si la resistencia la sube.
// 1: el cable y su resistencia estan bien. 0: esta en tierra o no llega a la resistencia
int lineaSube(byte pin) {
  linea(pin, false);
  delayMicroseconds(20);
  linea(pin, true);
  delayMicroseconds(50);
  return digitalRead(pin);
}

bool antenaPuesta() {
  return (leerLector(R_ANTENA) & 0x03) == 0x03;
}

// Cada 3 segundos comprueba que el lector contesta y sigue configurado.
// Con un cable mal puesto puede contestar cualquier cosa: por eso, despues de
// prepararlo, mira si de verdad guardo lo que se le mando.
void chequearLector() {
  byte version = leerLector(R_VERSION);
  bool contesta = version != 0x00 && version != 0xFF;
  if (contesta && lectorBien && antenaPuesta()) return;
  if (contesta) {
    prepararLector();
    contesta = antenaPuesta() && leerLector(R_VERSION) == version;
  }
  if (!contesta) {
    lectorBien = false;
    int sda = lineaSube(LECTOR_SDA);
    int sck = lineaSube(LECTOR_SCK);
    int mosi = lineaSube(LECTOR_MOSI);
    linea(LECTOR_SCK, false);
    // Avisa otra vez solo si cambio algo, para ir viendo el efecto de mover un cable
    int resumen = version * 8 + sda * 4 + sck * 2 + mosi;
    if (resumen != fallaAnterior) {
      Serial.print("{\"error\":\"lector\",\"version\":");
      Serial.print((int)version);
      Serial.print(",\"sda\":");
      Serial.print(sda);
      Serial.print(",\"sck\":");
      Serial.print(sck);
      Serial.print(",\"mosi\":");
      Serial.print(mosi);
      Serial.println("}");
    }
    fallaAnterior = resumen;
    return;
  }
  lectorBien = true;
  fallaAnterior = -1;
  Serial.print("{\"evento\":\"lector\",\"valor\":\"bien\",\"version\":");
  Serial.print((int)version);
  Serial.println("}");
}

void iniciarLector() {
  linea(LECTOR_SDA, true);
  linea(LECTOR_SCK, false);
  linea(LECTOR_MOSI, true);
  pinMode(LECTOR_MISO, INPUT);
  chequearLector();
  ultimoChequeo = millis();
}

void moverA(bool abrir);
void dejarDeVigilar();
void empezarAVigilar();

void avisarClave(const char* valor) {
  Serial.print("{\"evento\":\"clave\",\"valor\":\"");
  Serial.print(valor);
  Serial.println("\"}");
}

bool hayClave() {
  return EEPROM.read(EE_CLAVE) == MARCA_CLAVE;
}

bool claveCorrecta() {
  if (!hayClave()) return false;
  for (byte i = 0; i < LARGO_CLAVE; i++) {
    if (EEPROM.read(EE_CLAVE + 1 + i) != (byte)escrita[i]) return false;
  }
  return true;
}

void borrarEscrito() {
  for (byte i = 0; i <= LARGO_CLAVE; i++) escrita[i] = 0;
  letras = 0;
}

void irA(int nuevo) {
  paso = nuevo;
  borrarEscrito();
  ultimoToque = millis();
  if (nuevo != NADIE) avisoPantalla = NULL;
}

// Llego una tarjeta buena: todavia no abre, falta la clave
void pedirClave() {
  if (castigado) {
    avisarClave("bloqueado");
    mensaje("BLOQUEADO");
    pitar(300, 700);
    return;
  }
  if (!hayClave()) {
    avisarClave("falta_ponerla");
    mensaje("FALTA LA CLAVE");
    pitar(300, 700);
    return;
  }
  avisarClave("escribela");
  irA(PIDE_CLAVE);
  pitar(2500, 150);
}

void claveCompleta() {
  if (paso == CLAVE_NUEVA) {
    strcpy(primera, escrita);
    irA(CLAVE_REPITE);
    pitar(2000, 200);
    return;
  }
  if (paso == CLAVE_REPITE) {
    bool iguales = strcmp(primera, escrita) == 0;
    if (iguales) {
      for (byte i = 0; i < LARGO_CLAVE; i++) EEPROM.update(EE_CLAVE + 1 + i, escrita[i]);
      EEPROM.update(EE_CLAVE, MARCA_CLAVE);
    }
    for (byte i = 0; i <= LARGO_CLAVE; i++) primera[i] = 0;
    irA(NADIE);
    avisarClave(iguales ? "guardada" : "no_coinciden");
    mensaje(iguales ? "CLAVE GUARDADA" : "NO COINCIDEN");
    pitar(iguales ? 2000 : 300, 400);
    return;
  }
  bool bien = claveCorrecta();
  irA(NADIE);
  if (bien) {
    fallos = 0;
    avisarClave("correcta");
    dejarDeVigilar();
    mensaje("BIENVENIDO");
    pitar(2500, 150);
    moverA(true);
    return;
  }
  fallos++;
  if (fallos >= MAX_FALLOS) {
    fallos = 0;
    castigado = true;
    inicioCastigo = millis();
    avisarClave("bloqueado");
    mensaje("BLOQUEADO");
    pitar(200, 1500);
    return;
  }
  // Hay que pasar la tarjeta otra vez para volver a probar
  avisarClave("incorrecta");
  mensaje("CLAVE MALA");
  pitar(300, 700);
}

// Baja una fila cada vez y mira que columna baja con ella.
// Las otras filas quedan sueltas, para que dos teclas juntas no choquen.
char leerTeclado() {
  char tecla = 0;
  for (byte f = 0; f < 4; f++) {
    pinMode(FILAS[f], OUTPUT);
    digitalWrite(FILAS[f], LOW);
    delayMicroseconds(10);
    for (byte c = 0; c < 4; c++) {
      if (digitalRead(COLUMNAS[c]) == LOW && tecla == 0) tecla = TECLAS[f][c];
    }
    pinMode(FILAS[f], INPUT);
  }
  return tecla;
}

void tocaron(char tecla) {
  if (probandoTeclas) {
    inicioTeclas = millis();
    teclaProbada = tecla;
    char texto[2] = {tecla, 0};
    Serial.print("{\"evento\":\"tecla\",\"valor\":\"");
    Serial.print(texto);
    Serial.println("\"}");
    pitar(1500, 40);
    return;
  }
  if (paso == NADIE) {
    if (tecla == 'A') empezarAVigilar();
    return;
  }
  ultimoToque = millis();
  pitar(1500, 40);
  if (tecla == '*') { borrarEscrito(); return; }
  if (tecla < '0' || tecla > '9') return;
  escrita[letras++] = tecla;
  if (letras == LARGO_CLAVE) claveCompleta();
}

void revisarTeclado() {
  if (castigado && millis() - inicioCastigo >= TIEMPO_CASTIGO) {
    castigado = false;
    avisarClave("desbloqueado");
  }
  if (paso != NADIE && millis() - ultimoToque >= TIEMPO_CLAVE) {
    irA(NADIE);
    avisarClave("sin_tiempo");
    mensaje("SIN TIEMPO");
  }
  if (probandoTeclas && millis() - inicioTeclas >= TIEMPO_CASTIGO) {
    probandoTeclas = false;
    Serial.println("{\"evento\":\"prueba_teclas\",\"valor\":0}");
  }
  if (millis() - ultimoTeclado < CADA_TECLADO) return;
  ultimoTeclado = millis();
  // La tecla cuenta cuando sale igual dos veces seguidas, y una sola vez por toque
  char tecla = leerTeclado();
  bool igual = (tecla == teclaVista);
  teclaVista = tecla;
  if (!igual || tecla == teclaFirme) return;
  teclaFirme = tecla;
  if (tecla) tocaron(tecla);
}

void revisarTarjetas() {
  if (registrando && millis() - inicioRegistro >= TIEMPO_REGISTRO) {
    registrando = false;
    avisarTarjeta("no_llego", false);
  }
  // Mientras el servo se mueve no lee, para que el movimiento salga parejo
  if (servoActivo) return;
  if (millis() - ultimoChequeo >= CADA_CHEQUEO) {
    ultimoChequeo = millis();
    chequearLector();
  }
  if (!lectorBien || millis() - ultimaTarjeta < CADA_TARJETA) return;
  ultimaTarjeta = millis();
  // Una tarjeta quieta sobre el lector cuenta una sola vez, hasta que la retiren
  if (hayTarjeta && millis() - ultimaVista > TARJETA_FUERA) hayTarjeta = false;
  if (!leerNumero()) return;
  ultimaVista = millis();
  if (hayTarjeta) return;
  hayTarjeta = true;

  // Las de numero largo empiezan por 0x88 y aqui solo llegaria una parte
  if (numero[0] == 0x88) {
    avisarTarjeta("tipo_no_admitido", false);
    mensaje("NO AUTORIZADA");
    pitar(300, 700);
    return;
  }

  bool conocida = tarjetaConocida();
  if (registrando) {
    registrando = false;
    if (conocida) {
      avisarTarjeta("ya_estaba", true);
      mensaje("YA ESTABA");
    } else if (cuantasTarjetas() >= MAX_TARJETAS) {
      avisarTarjeta("no_caben_mas", true);
      mensaje("NO CABEN MAS");
    } else {
      guardarTarjeta();
      avisarTarjeta("guardada", true);
      mensaje("GUARDADA");
    }
    pitar(2000, 400);
    return;
  }
  avisarTarjeta(conocida ? "autorizada" : "rechazada", true);
  if (conocida) {
    pedirClave();
    return;
  }
  irA(NADIE);
  mensaje("NO AUTORIZADA");
  pitar(300, 700);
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

  float promedio = tempPromedio();
  if (isnan(tempUltima) || isnan(promedio)) {
    snprintf(texto, sizeof(texto), "--.-C --%% MOV %s", mov ? "SI" : "NO");
  } else {
    dtostrf(promedio, 4, 1, numero);
    snprintf(texto, sizeof(texto), "%sC %d%% MOV %s", numero, (int)humUltima, mov ? "SI" : "NO");
  }
  escribirFila(0, texto, fila0);

  float dist = distanciaMedia();
  bool hayAviso = avisoPantalla && millis() - inicioAviso < TIEMPO_AVISO;
  if (hayAgua && paso == NADIE) {
    snprintf(texto, sizeof(texto), "!! HAY AGUA !!");
  } else if (causaAlarma && paso == NADIE && !hayAviso) {
    snprintf(texto, sizeof(texto), "%s", causaAlarma);
  } else if (registrando) {
    snprintf(texto, sizeof(texto), "ACERCA TARJETA");
  } else if (paso != NADIE) {
    // En la pantalla salen asteriscos, nunca los numeros
    const char* titulo = paso == CLAVE_NUEVA ? "NUEVA: " : paso == CLAVE_REPITE ? "REPITE: " : "CLAVE: ";
    snprintf(texto, sizeof(texto), "%s%.*s%.*s", titulo, (int)letras, "****",
             (int)(LARGO_CLAVE - letras), "____");
  } else if (probandoTeclas) {
    snprintf(texto, sizeof(texto), "PRUEBA TECLA: %c", teclaProbada);
  } else if (hayAviso) {
    snprintf(texto, sizeof(texto), "%s", avisoPantalla);
  } else if (porVigilar) {
    snprintf(texto, sizeof(texto), "VIGILA EN %d", (int)((TIEMPO_SALIR - min(TIEMPO_SALIR, millis() - inicioSalir)) / 1000));
  } else if (abierta) {
    snprintf(texto, sizeof(texto), "PUERTA ABIERTA");
  } else if (probandoHora && (millis() / 4000) % 3 == 0) {
    snprintf(texto, sizeof(texto), "PRUEBA %d/60 MIN", (int)((millis() - inicioHora) / 60000UL));
  } else if (horaCumplida && (millis() / 4000) % 3 == 0) {
    snprintf(texto, sizeof(texto), "%s", horaLimpia ? "1 HORA: BIEN" : "1 HORA: FALLAS");
  } else if (vigilando && (millis() / 4000) % 2 == 0) {
    snprintf(texto, sizeof(texto), "VIGILANDO");
  } else if (ventilador) {
    snprintf(texto, sizeof(texto), "VENTILADOR ON");
  } else if (hayHora && (millis() / 4000) % 2) {
    // Cuatro segundos la distancia y cuatro la hora
    snprintf(texto, sizeof(texto), "%02d/%02d  %02d:%02d:%02d%s",
             ahora.dia, ahora.mes, ahora.hora, ahora.minuto, ahora.segundo, horaSegura ? "" : "?");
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

void moverA(bool abrir) {
  if (abrir) momentoAbierta = millis();
  if (abrir == abierta) return;
  abierta = abrir;
  if (!servoActivo) {
    cerradura.write(angulo);
    cerradura.attach(SERVO);
    servoActivo = true;
  }
  ultimoPaso = millis();
  Serial.print("{\"evento\":\"puerta\",\"valor\":\"");
  Serial.print(abierta ? "abierta" : "cerrada");
  Serial.println("\"}");
}

// Mueve el servo de a poquito, sin delay(), y lo suelta al llegar para que no tiemble
void revisarCerradura() {
  if (abierta && millis() - momentoAbierta >= TIEMPO_ABIERTA) moverA(false);
  if (!servoActivo) return;

  int meta = abierta ? ANGULO_ABIERTA : ANGULO_CERRADA;
  if (angulo == meta) {
    if (millis() - ultimoPaso >= 400) {
      cerradura.detach();
      servoActivo = false;
    }
    return;
  }
  if (millis() - ultimoPaso < PASO_SERVO) return;
  ultimoPaso = millis();
  angulo += constrain(meta - angulo, -2, 2);
  cerradura.write(angulo);
}

// Orden completa: T2026-12-29 10:05:30
void ponerHoraEscrita() {
  int a, m, d, h, mi, sg;
  Fecha f;
  bool bien = sscanf(ordenHora, "%d-%d-%d %d:%d:%d", &a, &m, &d, &h, &mi, &sg) == 6;
  if (bien) {
    bien = m > 0 && m < 13 && d > 0 && d < 32 && h >= 0 && h < 24 && mi >= 0 && mi < 60 && sg >= 0 && sg < 60;
    f.anio = a; f.mes = m; f.dia = d; f.hora = h; f.minuto = mi; f.segundo = sg;
  }
  if (bien && fechaValida(f) && ponerReloj(f)) {
    marcarHora(true);
    avisarReloj("puesto_en_hora");
  } else {
    avisarReloj("orden_mala");
  }
}

// Desde la PC: 'a' abre, 'c' cierra, 'v' prueba el ventilador 5 segundos,
// '+' y '-' suben y bajan medio grado la temperatura de arranque,
// 'n' guarda la proxima tarjeta, 'b' borra todas las tarjetas,
// 'h' empieza la prueba de una hora, 'x' quita la vigilancia y calla la sirena, 'k' cambia la clave de la puerta, 'p' prueba el teclado hasta medio minuto sin tocarlo,
// y T2026-12-29 10:05:30 pone el reloj en hora
void empezarHora();
void leerOrdenes() {
  while (Serial.available() > 0) {
    char orden = Serial.read();
    if (letrasHora >= 0) {
      bool fin = (orden == '\n' || orden == '\r');
      if (!fin && letrasHora < 20) ordenHora[letrasHora++] = orden;
      if (fin) {
        ordenHora[letrasHora] = 0;
        letrasHora = -1;
        ponerHoraEscrita();
      }
      continue;
    }
    if (orden == 'T') { letrasHora = 0; continue; }
    if (orden == 'a') moverA(true);
    if (orden == 'c') moverA(false);
    if (orden == 'v') {
      enPrueba = true;
      inicioPrueba = millis();
      ponerVentilador(true);
    }
    if (orden == 'k' || orden == 'p' || orden == 'n') {
      irA(NADIE);
      registrando = false;
      probandoTeclas = false;
    }
    if (orden == 'k') {
      irA(CLAVE_NUEVA);
      avisarClave("escribe_una_nueva");
    }
    if (orden == 'p') {
      probandoTeclas = true;
      inicioTeclas = millis();
      teclaProbada = '-';
      Serial.println("{\"evento\":\"prueba_teclas\",\"valor\":1}");
    }
    if (orden == 'n') {
      registrando = true;
      inicioRegistro = millis();
      avisarTarjeta("acerca_una", false);
    }
    if (orden == 'b') {
      registrando = false;
      EEPROM.update(EE_CUANTAS, 0);
      avisarTarjeta("todas_borradas", false);
    }
    if (orden == 'x') dejarDeVigilar();
    if (orden == 'h') empezarHora();
    if (orden == '+') cambiarUmbral(0.5);
    if (orden == '-') cambiarUmbral(-0.5);
  }
}

void avisarBoton() {
  mostrarEstado();
  Serial.print("{\"evento\":\"boton\",\"estado\":\"");
  Serial.print(NOMBRES[estado]);
  Serial.println("\"}");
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

void matrizEnviar(byte registro, byte dato) {
  digitalWrite(MATRIZ_CS, LOW);
  shiftOut(MATRIZ_DIN, MATRIZ_CLK, MSBFIRST, registro);
  shiftOut(MATRIZ_DIN, MATRIZ_CLK, MSBFIRST, dato);
  digitalWrite(MATRIZ_CS, HIGH);
}

void iniciarMatriz() {
  matrizEnviar(0x0F, 0);
  matrizEnviar(0x09, 0);
  matrizEnviar(0x0B, 7);
  matrizEnviar(0x0A, BRILLO);
  matrizEnviar(0x0C, 1);
  iconoActual = -1;
}

bool punto(int icono, int fila, int col) {
  if (ESPEJO) col = 7 - col;
  for (int i = 0; i < GIRO; i++) {
    int f = fila;
    fila = 7 - col;
    col = f;
  }
  return bitRead(ICONOS[icono][fila], 7 - col);
}

void dibujar(int icono) {
  if (icono == iconoActual) return;
  iconoActual = icono;
  for (int fila = 0; fila < 8; fila++) {
    byte linea = 0;
    for (int col = 0; col < 8; col++) {
      if (punto(icono, fila, col)) bitSet(linea, 7 - col);
    }
    matrizEnviar(fila + 1, linea);
  }
}

// El agua manda sobre el semaforo; con la sirena sonando, el icono parpadea
void mostrarIcono() {
  int icono = CARITA;
  if (hayAgua) icono = GOTA;
  else if (abierta) icono = CANDADO;
  else if (estado == 1) icono = ALERTA;
  else if (estado == 2) icono = EQUIS;
  if (alarma && (millis() / 400) % 2) icono = VACIO;
  dibujar(icono);
}

// Alterna dos tonos sin delay(), para que los sensores sigan leyendo
void sonarAlarma() {
  if (!alarma || paso == PIDE_CLAVE || millis() - ultimoTono < CADA_TONO) return;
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

void avisarVigilancia(const char* valor) {
  Serial.print("{\"evento\":\"vigilancia\",\"valor\":\"");
  Serial.print(valor);
  Serial.println("\"}");
}

void empezarAVigilar() {
  if (vigilando || porVigilar || alarma) return;
  if (contactoAbierto && !cajaBien) {
    avisarVigilancia("sin_sensores");
    mensaje("SIN SENSORES");
    pitar(300, 700);
    return;
  }
  porVigilar = true;
  inicioSalir = millis();
  avisarVigilancia("empieza_en_10");
  pitar(2000, 200);
}

void dejarDeVigilar() {
  if (vigilando || porVigilar) avisarVigilancia("apagada");
  vigilando = false;
  porVigilar = false;
  if (causaAlarma) {
    causaAlarma = NULL;
    if (alarma && !hayAgua) {
      apagarAlarma();
      estado = 0;
      mostrarEstado();
    }
  }
}

void intruso(const char* valor, const char* texto) {
  if (!vigilando || causaAlarma) return;
  if (callada && millis() - inicioCallada < TIEMPO_CALLADA) return;
  callada = false;
  avisoPantalla = NULL;
  causaAlarma = texto;
  Serial.print("{\"evento\":\"intruso\",\"valor\":\"");
  Serial.print(valor);
  Serial.println("\"}");
  estado = 2;
  mostrarEstado();
  if (!alarma) encenderAlarma();
}

// El contacto tiene que quedarse igual 50 ms, para que un rebote no cuente
void revisarContacto() {
  int leido = digitalRead(CONTACTO);
  if (leido != contactoVisto) {
    contactoVisto = leido;
    cambioContacto = millis();
    return;
  }
  bool abierto = (leido == HIGH);
  if (abierto == contactoAbierto || millis() - cambioContacto < 50) return;
  contactoAbierto = abierto;
  Serial.print("{\"evento\":\"contacto\",\"valor\":\"");
  Serial.print(contactoAbierto ? "abierto" : "cerrado");
  Serial.println("\"}");
  // Si la cerradura esta abierta, alguien autorizado la abrio
  if (contactoAbierto && !abierta) intruso("puerta", "!! PUERTA !!");
}

void revisarVigilancia() {
  if (!porVigilar || millis() - inicioSalir < TIEMPO_SALIR) return;
  porVigilar = false;
  if (contactoAbierto && !cajaBien) {
    avisarVigilancia("sin_sensores");
    mensaje("SIN SENSORES");
    pitar(300, 700);
    return;
  }
  vigilando = true;
  callada = false;
  causaAlarma = NULL;
  for (int i = 0; i < 3; i++) referencia[i] = lento[i];
  sacudidas = 0;
  // Con el contacto abierto vigila solo la caja. La puerta entra sola en cuanto se cierre
  avisarVigilancia(contactoAbierto ? "encendida_solo_caja" : "encendida");
  mensaje(contactoAbierto ? "VIGILA SOLO CAJA" : "VIGILANDO");
  pitar(2500, 400);
}

void cajaEmpieza() {
  linea(CAJA_SDA, true);
  linea(CAJA_SCL, true);
  delayMicroseconds(5);
  linea(CAJA_SDA, false);
  delayMicroseconds(5);
  linea(CAJA_SCL, false);
}

void cajaTermina() {
  linea(CAJA_SDA, false);
  delayMicroseconds(5);
  linea(CAJA_SCL, true);
  delayMicroseconds(5);
  linea(CAJA_SDA, true);
}

// Manda un byte y devuelve si el sensor contesto que lo recibio
bool cajaManda(byte dato) {
  for (int i = 7; i >= 0; i--) {
    linea(CAJA_SDA, bitRead(dato, i));
    delayMicroseconds(3);
    linea(CAJA_SCL, true);
    delayMicroseconds(3);
    linea(CAJA_SCL, false);
  }
  linea(CAJA_SDA, true);
  delayMicroseconds(3);
  linea(CAJA_SCL, true);
  delayMicroseconds(3);
  bool recibido = digitalRead(CAJA_SDA) == LOW;
  linea(CAJA_SCL, false);
  return recibido;
}

byte cajaRecibe(bool hayMas) {
  byte dato = 0;
  linea(CAJA_SDA, true);
  for (int i = 0; i < 8; i++) {
    delayMicroseconds(3);
    linea(CAJA_SCL, true);
    delayMicroseconds(3);
    dato = (dato << 1) | digitalRead(CAJA_SDA);
    linea(CAJA_SCL, false);
  }
  linea(CAJA_SDA, !hayMas);
  delayMicroseconds(3);
  linea(CAJA_SCL, true);
  delayMicroseconds(3);
  linea(CAJA_SCL, false);
  linea(CAJA_SDA, true);
  return dato;
}

bool cajaEscribe(byte registro, byte valor) {
  cajaEmpieza();
  bool bien = cajaManda(CAJA << 1) && cajaManda(registro) && cajaManda(valor);
  cajaTermina();
  return bien;
}

bool cajaLee(byte registro, byte* datos, byte cuantos) {
  cajaEmpieza();
  bool bien = cajaManda(CAJA << 1) && cajaManda(registro);
  if (bien) {
    cajaEmpieza();
    bien = cajaManda((CAJA << 1) | 1);
    for (byte i = 0; bien && i < cuantos; i++) datos[i] = cajaRecibe(i + 1 < cuantos);
  }
  cajaTermina();
  return bien;
}

void fallaCaja() {
  if (fallasCaja < FALLAS_CAJA) { fallasCaja++; return; }
  cajaBien = false;
  // El propio sensor sube sus dos lineas: si una sale en 0, esa no hace contacto
  int sda = lineaSube(CAJA_SDA);
  int scl = lineaSube(CAJA_SCL);
  int resumen = sda * 2 + scl;
  if (resumen != cajaAvisada) {
    cajaAvisada = resumen;
    Serial.print("{\"error\":\"gy521\",\"sda\":");
    Serial.print(sda);
    Serial.print(",\"scl\":");
    Serial.print(scl);
    Serial.println("}");
    // Si se queda mudo mientras vigila, puede que le cortaran el cable
    intruso("sensor_mudo", "!! SABOTAJE !!");
  }
}

// Despierta el sensor. La identidad no puede ser 0 ni 255, que es lo que da un cable suelto
void iniciarCaja() {
  byte quien = 0;
  bool bien = cajaLee(0x75, &quien, 1) && quien != 0x00 && quien != 0xFF;
  bien = bien && cajaEscribe(0x6B, 0) && cajaEscribe(0x1A, 3) && cajaEscribe(0x1C, 0);
  if (!bien) {
    fallasCaja = FALLAS_CAJA;
    fallaCaja();
    return;
  }
  cajaBien = true;
  cajaAvisada = -1;
  fallasCaja = 0;
  muestrasCaja = 0;
  Serial.print("{\"evento\":\"gy521\",\"valor\":\"bien\",\"id\":");
  Serial.print((int)quien);
  Serial.println("}");
}

void avisarCaja(const char* valor) {
  if (millis() - ultimoAvisoCaja >= 2000) {
    ultimoAvisoCaja = millis();
    Serial.print("{\"evento\":\"caja\",\"valor\":\"");
    Serial.print(valor);
    Serial.println("\"}");
  }
  intruso(valor, "!! SABOTAJE !!");
}

float largo(const float* v) {
  return sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
}

// Compara cada lectura con el promedio reciente (sacudida)
// y el promedio con la posicion en que estaba la caja (inclinacion)
void revisarCaja() {
  if (servoActivo) ultimoServo = millis();
  if (!cajaBien) {
    if (millis() - ultimoIntentoCaja < 1000) return;
    ultimoIntentoCaja = millis();
    iniciarCaja();
    return;
  }
  if (millis() - ultimaCaja < CADA_CAJA) return;
  ultimaCaja = millis();

  byte d[6];
  float a[3];
  bool bien = cajaLee(0x3B, d, 6);
  if (bien) {
    for (int i = 0; i < 3; i++) a[i] = (int16_t)((d[i * 2] << 8) | d[i * 2 + 1]) / 16384.0;
    // Siempre hay gravedad: si no aparece, la lectura no sirve
    bien = largo(a) > 0.2;
  }
  if (!bien) { fallaCaja(); return; }
  fallasCaja = 0;

  // Las primeras 25 lecturas (un segundo) son para saber como esta puesta
  if (muestrasCaja < 25) {
    if (muestrasCaja == 0) for (int i = 0; i < 3; i++) lento[i] = a[i];
    muestrasCaja++;
    for (int i = 0; i < 3; i++) {
      lento[i] += (a[i] - lento[i]) * 0.2;
      if (!vigilando) referencia[i] = lento[i];
    }
    return;
  }

  float dif[3];
  for (int i = 0; i < 3; i++) dif[i] = a[i] - lento[i];
  float sacudida = largo(dif);
  for (int i = 0; i < 3; i++) lento[i] += dif[i] * 0.1;
  float coseno = (lento[0] * referencia[0] + lento[1] * referencia[1] + lento[2] * referencia[2]) /
                 (largo(lento) * largo(referencia));
  inclinacion = acos(constrain(coseno, -1.0, 1.0)) * 57.3;

  // La cerradura, el rele y el ventilador tambien hacen vibrar la caja
  bool vibraSola = ventilador || millis() - ultimoServo < 500 ||
                   (ultimoRele > 0 && millis() - ultimoRele < 1000);
  if (!vibraSola) {
    if (sacudida > sacudidaMax) sacudidaMax = sacudida;
    if (sacudida > SACUDIDA) {
      if (sacudidas == 0 || millis() - inicioSacudidas > 1000) {
        sacudidas = 0;
        inicioSacudidas = millis();
      }
      sacudidas++;
      if (sacudidas >= 3) {
        sacudidas = 0;
        avisarCaja("movida");
      }
    }
  }

  if (inclinacion < GRADOS_CAJA) {
    inicioInclinada = 0;
    return;
  }
  if (inicioInclinada == 0) {
    inicioInclinada = millis();
    avisarCaja("inclinada");
  }
  // Sin vigilar, si se queda asi 5 segundos, esa es la posicion nueva
  if (!vigilando && millis() - inicioInclinada > 5000) {
    for (int i = 0; i < 3; i++) referencia[i] = lento[i];
  }
}

extern int __heap_start, *__brkval;
int memoriaLibre() {
  int v;
  return (int)&v - (__brkval == 0 ? (int)&__heap_start : (int)__brkval);
}

void avisarSalud(const char* evento, const char* valor) {
  Serial.print("{\"evento\":\"");
  Serial.print(evento);
  Serial.print("\",\"valor\":\"");
  Serial.print(valor);
  Serial.print("\",\"min\":");
  Serial.print((int)((millis() - inicioHora) / 60000UL));
  for (byte i = 0; i < CUANTOS_S; i++) {
    Serial.print(",\"");
    Serial.print(SENSORES[i]);
    Serial.print("\":");
    Serial.print(segundosMal[i]);
  }
  Serial.print(",\"vuelta_ms\":");
  Serial.print((int)vueltaMax);
  Serial.print(",\"ram_libre\":");
  Serial.print(memoriaLibre());
  Serial.println("}");
}

bool todoLimpio() {
  for (byte i = 0; i < CUANTOS_S; i++) if (segundosMal[i] > 0) return false;
  return true;
}

void empezarHora() {
  for (byte i = 0; i < CUANTOS_S; i++) segundosMal[i] = 0;
  vueltaMax = 0;
  probandoHora = true;
  horaCumplida = false;
  inicioHora = millis();
  ultimaSalud = inicioHora;
  ultimoSegundo = inicioHora;
  EEPROM.update(EE_PRUEBA, 1);
  avisarSalud("prueba_hora", "empieza");
  mensaje("PRUEBA: 1 HORA");
  pitar(2000, 200);
}

void revisarSalud() {
  static unsigned long vueltaAnterior = 0;
  unsigned long ya = millis();
  if (!probandoHora) { vueltaAnterior = ya; return; }
  if (vueltaAnterior >= inicioHora && ya - vueltaAnterior > vueltaMax) vueltaMax = ya - vueltaAnterior;
  vueltaAnterior = ya;
  if (ya - ultimoSegundo >= 1000) {
    ultimoSegundo += 1000;
    if (dhtFalla) segundosMal[S_DHT]++;
    if (!cajaBien) segundosMal[S_CAJA]++;
    if (!hayHora) segundosMal[S_RELOJ]++;
    if (!lectorBien) segundosMal[S_LECTOR]++;
  }
  if (ya - inicioHora >= LARGO_PRUEBA) {
    probandoHora = false;
    horaCumplida = true;
    horaLimpia = todoLimpio();
    EEPROM.update(EE_PRUEBA, 0);
    avisarSalud("prueba_hora", horaLimpia ? "aprobada" : "cumplida_con_fallas");
    pitar(2500, 600);
    return;
  }
  if (ya - ultimaSalud >= CADA_SALUD) {
    ultimaSalud += CADA_SALUD;
    avisarSalud("salud", todoLimpio() ? "bien" : "con_fallas");
  }
}

void setup() {
  digitalWrite(RELE, !RELE_ENCENDIDO);
  pinMode(RELE, OUTPUT);
  Serial.begin(115200);
  Serial.println("{\"evento\":\"arranque\",\"lab\":17}");
  if (EEPROM.read(EE_PRUEBA) == 1) {
    EEPROM.update(EE_PRUEBA, 0);
    Serial.println("{\"evento\":\"prueba_hora\",\"valor\":\"se_reinicio\"}");
  }
  pinMode(PIRPIN, INPUT);
  pinMode(CONTACTO, INPUT_PULLUP);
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
  pinMode(MATRIZ_DIN, OUTPUT);
  pinMode(MATRIZ_CLK, OUTPUT);
  pinMode(MATRIZ_CS, OUTPUT);
  digitalWrite(MATRIZ_CS, HIGH);
  iniciarMatriz();
  dibujar(LETRA_F);
  cerradura.write(angulo);
  cerradura.attach(SERVO);
  servoActivo = true;
  dht.begin();
  iniciarReloj();
  iniciarLector();
  iniciarCaja();
  for (byte i = 0; i < 4; i++) {
    pinMode(FILAS[i], INPUT);
    pinMode(COLUMNAS[i], INPUT_PULLUP);
  }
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
  mostrarIcono();
  revisarCerradura();
  leerOrdenes();
  revisarVentilador();
  revisarReloj();
  revisarTarjetas();
  revisarTeclado();
  revisarContacto();
  revisarCaja();
  revisarVigilancia();
  revisarSalud();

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
      inicioPulsacion = millis();
      pulsacionUsada = false;
      if (alarma) {
        apagarAlarma();
        causaAlarma = NULL;
        callada = true;
        inicioCallada = millis();
        estado = 0;
        pulsacionUsada = true;
        avisarBoton();
      }
    } else if (!pulsacionUsada) {
      estado = (estado + 1) % 3;
      avisarBoton();
    }
  }

  // Toque corto: cambia el semaforo. Apretado un segundo: abre o cierra la puerta
  if (botonEstable == LOW && !pulsacionUsada && millis() - inicioPulsacion >= BOTON_LARGO) {
    pulsacionUsada = true;
    moverA(!abierta);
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
    if (falla) {
      if (fallasDht < 5) fallasDht++;
    } else {
      fallasDht = 0;
      tempAire = t;
      guardarTemp(t);
    }
    tempUltima = t;
    humUltima = h;
    float dist = distanciaMedia();
    float promedio = tempPromedio();

    Serial.print("{\"hora\":");
    if (hayHora) {
      Serial.print("\"");
      imprimirHora(ahora);
      Serial.print("\"");
    } else {
      Serial.print("null");
    }
    Serial.print(",\"hora_segura\":");
    Serial.print(hayHora && horaSegura ? 1 : 0);
    Serial.print(",\"temp_c\":");
    if (falla) Serial.print("null"); else Serial.print(t, 1);
    Serial.print(",\"temp_prom\":");
    if (isnan(promedio)) Serial.print("null"); else Serial.print(promedio, 1);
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
    Serial.print(",\"puerta\":\"");
    Serial.print(abierta ? "abierta" : "cerrada");
    Serial.print("\",\"ventilador\":");
    Serial.print(ventilador ? 1 : 0);
    Serial.print(",\"lector\":");
    Serial.print(lectorBien ? 1 : 0);
    Serial.print(",\"contacto\":\"");
    Serial.print(contactoAbierto ? "abierto" : "cerrado");
    Serial.print("\",\"vigila\":");
    Serial.print(vigilando ? 1 : 0);
    Serial.print(",\"inclina\":");
    if (cajaBien) Serial.print(inclinacion, 0); else Serial.print("null");
    Serial.print(",\"sacudida\":");
    if (cajaBien) Serial.print(sacudidaMax, 2); else Serial.print("null");
    sacudidaMax = 0;
    Serial.print(",\"umbral\":");
    Serial.print(umbralTemp, 1);
    Serial.print(",\"estado\":\"");
    Serial.print(NOMBRES[estado]);
    Serial.println("\"}");
    ruidoMax = 0;
  }

  if (millis() - ultimaReparacion >= REPARAR_PANTALLA) {
    ultimaReparacion = millis();
    repararPantalla();
    iniciarMatriz();
    mostrarPantalla(mov);
  }

  if (millis() - ultimaPantalla >= CADA_PANTALLA) {
    ultimaPantalla = millis();
    mostrarPantalla(mov);
  }
}
