# Guardián IoT: plan de labs

26 dic 2026 · Denis Sánchez Leyva · Vertex Coders LLC

Son 24 labs en seis niveles, del primer sensor al guardián con IA. Los labs 1 (DHT11), 2 (PIR), 3 (botón y RGB), 4 (luz), 5 (sonido), 6 (agua), 7 (distancia), 8 (pantalla), 9 (alarma), 10 (iconos), 11 (cerradura), 12 (ventilador), 14 (tarjetas) y 15 (doble factor) están aprobados; el 13 (reloj) y el 16 (puerta y sabotaje) funcionan con pruebas pendientes. El 18 (puente) y el 20 (panel) están aprobados con la placa. El 21 (MCP), el 22 (Portero) y el 23 (investigador) están aprobados con el simulador. El 24 (nodo WiFi) está aprobado, todavía sin sensores. El sensor de luz marca unos 640 con la luz del cuarto y 979 tapado: número alto significa oscuro. El DHT11 leyó 24.2 °C y la humedad subió de 60 a 67% con el aliento.

## Cómo se trabaja cada lab

Todos siguen los mismos seis pasos, en este orden:

1. Desconectar el USB.
2. Cablear siguiendo las letras impresas en el módulo, no la posición de los pines.
3. Revisar el cableado con una foto antes de dar corriente.
4. Subir el código y abrir el Serial Monitor a 115200.
5. Hacer la prueba de aprobado del lab.
6. Guardar el sketch y anotar el resultado en la bitácora.

El código de cada lab se escribe al llegar a él, con los pines ya confirmados en la foto.

### Reglas de seguridad

- **Mercurio:** los módulos HW-505 y los dos HW-499 parecen llevar una cápsula de vidrio con mercurio. Quedan fuera de los labs; guárdalos en una bolsa cerrada. El HW-501 detecta inclinación sin ese riesgo.
- **Láser (HW-493):** nunca apuntarlo a los ojos ni a superficies que reflejen.
- **Relé:** solo cargas de bajo voltaje, hasta 12 V. Nada de 110 V en estos labs.
- **RFID RC522:** se alimenta a 3.3 V, nunca a 5 V.
- **Servo y motor:** se alimentan de una fuente aparte, no del Mega, con los GND unidos.
- **Latidos (HW-502):** es un juguete para aprender, no un equipo médico.

## Inventario

Hay piezas para completar los labs 1 al 23 sin comprar módulos. La identificación sale de las fotos; cada pieza se confirma al llegar a su lab.

| Grupo | Piezas | Uso en el guardián |
| --- | --- | --- |
| Placas | Elegoo Mega 2560, UNO, NodeMCU ESP8266, segunda placa WiFi HiLetgo | El Mega es el cerebro de los sensores |
| Ambiente | DHT11, termistor (HW-498), temperatura digital (HW-503), agua, fotorresistencia (HW-486), llama (HW-491) | Calor, humedad, inundación, luz, fuego |
| Presencia | PIR, ultrasónico HC-SR04, obstáculo IR (HW-488), línea (HW-511), táctil (HW-494) | Quién se mueve y a qué distancia |
| Sonido | Tres micrófonos (HW-485, HW-496 y el del kit) | Ruido fuera de horario |
| Puertas y golpes | Reed (HW-484 y HW-497), Hall (HW-492, HW-495, HW-509), inclinación (HW-501), vibración (HW-513), GY-521 | Puerta abierta y sabotaje |
| Acceso | RFID RC522 con tarjeta y llavero, teclado de membrana, botón (HW-483) | Identificar a la persona |
| Control | Dos joysticks, dos encoders, control IR y dos receptores | Navegar menús |
| Pantallas | Dos LCD de 16 pines, matriz 8x8, display de 4 dígitos | Mostrar el estado |
| Luces | RGB (HW-478), bicolores, emisor IR (HW-489), láser (HW-493) | Semáforo de alerta |
| Acción | Relé de 5 V, servo SG90, motor DC con hélice, ventilador, bocina | Responder a un evento |
| Tiempo y energía | Reloj DS1307, dos fuentes de protoboard | Hora exacta y corriente aparte |

### Por confirmar

- Dos módulos HW salieron boca abajo en la foto; falta verles el número.
- La caja azul con cables rojo, amarillo y blanco no está identificada. No conectarla.
- El driver ULN2003 está, pero no se ve su motor paso a paso.
- La tarjeta Conexant RD02-D110 es un módem de laptop y no se usa.

## Mapa de pines del Mega

Cada pieza conserva su pin desde su primer lab hasta el proyecto final, así no hay que recablear ni cambiar código.

| Pieza | Pin del Mega |
| --- | --- |
| DHT11 | 2 |
| PIR | 3 |
| Botón | 4 |
| RGB (rojo, verde, azul) | 5, 6, 7 |
| Bocina | 8 |
| Servo | 10 |
| Receptor IR | 12 |
| Encoder (SW, CLK, DT) | 17, 18, 19 |
| Bus I2C: DS1307 | SDA 20, SCL 21 |
| GY-521, bus propio por software | SDA 39, SCL 40 |
| Llama | 22 |
| Reed de la puerta | 23 |
| Ultrasónico (Trig, Echo) | 24, 25 |
| Relé | 26 |
| Corriente del sensor de agua | 27 |
| LCD (RS, E, D4 a D7) | 30, 31, 32 a 35 |
| Matriz 8x8 (DIN, CLK, CS) | 36, 37, 38 |
| RFID (MISO, MOSI, SCK, SDA) | 50, 51, 52, 53 |
| Agua, luz, sonido, termistor | A0, A1, A2, A3 (salida DO del sonido en 28) |
| Joystick (X, Y) | A4, A5 |
| Teclado de membrana | A8 a A15 |

### Choques ya previstos

- El DS1307 y el GY-521 usan la misma dirección I2C (0x68). Por eso el GY-521 va en un bus propio, en los pines 39 y 40.
- El receptor IR y la función `tone()` de la bocina comparten el Timer 2. No se usan en el mismo programa.
- El RC522 trabaja a 3.3 V y el Mega a 5 V. MOSI, SCK y SDA llevan 1 kΩ a 3.3 V, RST va directo a 3.3 V, y el programa nunca manda 5 V.
- El sensor de agua se corroe si está siempre encendido. El pin 27 le da corriente solo al leer.

## Los labs

### Nivel 1: un sensor a la vez

| Lab | Piezas | Se aprende | Aprobado cuando |
| --- | --- | --- | --- |
| 1. Temperatura (hecho) | DHT11 | Librerías y JSON por serial | La humedad sube con el aliento |
| 2. Movimiento (hecho) | PIR | Entradas digitales | Avisa al pasar y vuelve a cero al quedarse quieto |
| 3. Semáforo (hecho) | Botón, RGB | Salidas y antirrebote | Cada toque cambia un solo color |
| 4. Luz (hecho) | Fotorresistencia | Entradas analógicas | El valor cambia al taparla |
| 5. Sonido (hecho) | Micrófono | Umbrales y calibración | Una palmada dispara; la conversación no |
| 6. Agua (hecho) | Sensor de agua | Encender un sensor solo al leer | Distingue seco de mojado |
| 7. Distancia (hecho) | HC-SR04 | Medir tiempo | Acierta a 1 cm contra una regla, a 20 cm |

### Nivel 2: que el Mega responda

| Lab | Piezas | Se aprende | Aprobado cuando |
| --- | --- | --- | --- |
| 8. Pantalla (hecho) | LCD, resistencias de 1 kΩ y 220 Ω | Mostrar datos | Muestra temperatura y movimiento en vivo |
| 9. Alarma (hecho) | Bocina | Tonos sin `delay()` | Suena sin frenar las lecturas |
| 10. Iconos (hecho) | Matriz 8x8 | Bus serial de pantalla | Cambia de icono según el estado |
| 11. Cerradura (hecho) | Servo, fuente aparte | Alimentación separada | Abre y cierra sin reiniciar el Mega |
| 12. Ventilador (hecho) | Relé, motor DC | Controlar una carga | Arranca al pasar la temperatura fijada |

### Nivel 3: combinar sensores

| Lab | Piezas | Se aprende | Aprobado cuando |
| --- | --- | --- | --- |
| 13. Hora exacta (falta la pila) | DS1307 | Bus I2C | Conserva la hora sin corriente |
| 14. Tarjetas | RC522 | Bus SPI y niveles de 3.3 V | Reconoce la tuya y rechaza otra |
| 15. Doble factor | RFID, teclado, servo | Máquina de estados | Solo abre con tarjeta y clave |
| 16. Puerta y sabotaje | Reed, GY-521 | Detectar manipulación | Avisa al abrir y al mover la caja |
| 17. Estación completa | Todo lo anterior | Unir módulos sin bloquear | Corre una hora sin colgarse |

### Nivel 4: conectar con la PC

| Lab | Piezas | Se aprende | Aprobado cuando |
| --- | --- | --- | --- |
| 18. Puente Python | Mega por USB | Leer serial y filtrar basura | Guarda en SQLite y se reconecta solo |
| 19. MQTT | Broker local en Python | Publicar y suscribirse | Otro programa recibe los eventos |
| 20. Panel web | FastAPI, Angular | Datos en vivo | El movimiento sale en pantalla en menos de 2 s |

### Nivel 5: inteligencia artificial

| Lab | Piezas | Se aprende | Aprobado cuando |
| --- | --- | --- | --- |
| 21. MCP de lectura | Servidor MCP, modelo local | Que el modelo consulte sensores | Responde con datos reales, no inventados |
| 22. Acciones con permiso | El Portero | Guardrails en el mundo físico | Bloquea abrir la cerradura sin autorización |
| 23. Investigador | Historial de eventos | Cruzar señales | Explica un incidente simulado citando los eventos |

### Nivel 6: sin cables

| Lab | Piezas | Se aprende | Aprobado cuando |
| --- | --- | --- | --- |
| 24. Nodo WiFi | ESP8266, cable micro-USB de datos | MQTT por WiFi con clave | Publica desde otro cuarto |
| 25. Cámara de la puerta (propuesto) | Cámara que entregue video en la red local, router propio | Visión local, guardar foto y evento | Avisa `paquete_llego` y `paquete_no_esta`, con foto y hora |

## Proyecto final: el guardián

El guardián vigila un cuarto de servidores, una clínica o un almacén y explica lo que pasó, no solo suena una alarma. Un evento recorre este camino:

1. Los sensores detectan algo y el Mega lo convierte en JSON.
2. El puente Python valida la línea, la guarda y la publica por MQTT.
3. El servidor MCP le da al modelo el estado actual y el historial.
4. El modelo cruza las señales y propone una acción.
5. El Portero aprueba o bloquea la acción.
6. El Mega la ejecuta: luz, bocina, ventilador o cerradura.

Las alarmas de fuego, agua y puerta forzada se disparan en el propio Mega. Siguen funcionando aunque la PC o el modelo estén apagados.

### Demostración para un cliente

A las 3 AM simuladas se abre la puerta sin tarjeta. El semáforo pasa a rojo, el panel muestra el evento y el modelo redacta el informe: qué ocurrió, en qué orden y qué revisar. Después intenta abrir la cerradura y el Portero lo bloquea.

### Alcance

Es un prototipo de demostración. No sustituye una alarma de incendio certificada ni un sistema de seguridad comercial.
