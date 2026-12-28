#include <Servo.h>

// Prueba del servo solo. Mueve el servo sin parar.
// La orden sale por el 9, el 10 y el 12 a la vez:
// el naranja sirve en cualquiera de los tres.

Servo s9;
Servo s10;
Servo s12;

void mover(int angulo) {
  s9.write(angulo);
  s10.write(angulo);
  s12.write(angulo);
  Serial.print("Servo a ");
  Serial.println(angulo);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  s9.attach(9);
  s10.attach(10);
  s12.attach(12);
  Serial.println("Prueba del servo: debe moverse cada 2 segundos");
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  mover(20);
  delay(2000);
  digitalWrite(LED_BUILTIN, LOW);
  mover(160);
  delay(2000);
}
