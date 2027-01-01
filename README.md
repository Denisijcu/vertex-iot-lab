# Vertex-IoT-Lab

🇬🇧 [Read this in English](README.en.md)

**24 labs para construir un guardián físico con IA**, del primer sensor a un agente que explica lo que pasó en un cuarto. Desarrollado por **Vertex Coders LLC**.

Los sensores van a un **Arduino Mega 2560**, que habla **JSON por USB**. En los niveles siguientes, Python guarda y publica esos datos, un modelo local los consulta por **MCP** y un guardrail (**el Portero**) aprueba o bloquea cada acción sobre el mundo físico.

> **Estado: en construcción.** Labs 1 al 12, 14, 15, 18 y 20 aprobados con la placa; el 13 y el 16 funcionan con pruebas pendientes. Los labs 21, 22 y 23 están aprobados con el simulador y un modelo local; falta repetirlos con la placa. El 24 está aprobado: la NodeMCU publica por WiFi desde otro cuarto, todavía sin sensores.

## El libro

**El guardián sobre la mesa** cuenta los 24 labs, con los errores incluidos y el código completo.

- En español: [paperback](https://www.amazon.com/dp/B0HYP96DWH) · [Kindle](https://www.amazon.com/dp/B0HVN29S42)
- En inglés, *The Guardian on the Table*: [paperback](https://www.amazon.com/dp/B0HYPFB2SY) · [Kindle](https://www.amazon.com/dp/B0HYP5W4P4)

![Circuito del Lab 3](docs/img/lab03_boton_y_rgb.png)

## Los labs

| Lab | Tema | Código | Estado |
| :--- | :--- | :--- | :--- |
| 1 | Temperatura y humedad (DHT11) | [01_temperatura](labs/01_temperatura/01_temperatura.ino) | Aprobado |
| 2 | Movimiento (PIR) | [02_movimiento](labs/02_movimiento/02_movimiento.ino) | Aprobado |
| 3 | Botón y semáforo RGB | [03_semaforo](labs/03_semaforo/03_semaforo.ino) | Aprobado |
| 4 | Luz (HW-486) | [04_luz](labs/04_luz/04_luz.ino) | Aprobado |
| 5 | Sonido (HW-485) | [05_sonido](labs/05_sonido/05_sonido.ino) | Aprobado |
| 6 | Agua | [06_agua](labs/06_agua/06_agua.ino) | Aprobado |
| 7 | Distancia (HC-SR04) | [07_distancia](labs/07_distancia/07_distancia.ino) | Aprobado |
| 8 | Pantalla LCD | [08_pantalla](labs/08_pantalla/08_pantalla.ino) | Aprobado |
| 9 | Alarma (bocina) | [09_alarma](labs/09_alarma/09_alarma.ino) | Aprobado |
| 10 | Iconos (matriz 8x8) | [10_iconos](labs/10_iconos/10_iconos.ino) | Aprobado |
| 11 | Cerradura (servo) | [11_cerradura](labs/11_cerradura/11_cerradura.ino) | Aprobado |
| 12 | Ventilador (relé y motor) | [12_ventilador](labs/12_ventilador/12_ventilador.ino) | Aprobado |
| 13 | Reloj (DS1307) | [13_reloj](labs/13_reloj/13_reloj.ino) | Funciona; hay que cambiar la pila CR1220 |
| 14 | Tarjetas (RC522) | [14_tarjetas](labs/14_tarjetas/14_tarjetas.ino) | Aprobado |
| 15 | Doble factor (tarjeta y teclado) | [15_doble_factor](labs/15_doble_factor/15_doble_factor.ino) | Aprobado |
| 16 | Puerta y sabotaje (HW-497, GY-521) | [16_sabotaje](labs/16_sabotaje/16_sabotaje.ino) | Funciona; falta ver la sirena al mover la caja |
| 17 | Estación completa | [17_estacion](labs/17_estacion/17_estacion.ino) | En curso |
| 18 | Puente Python | [guardian/puente.py](guardian/puente.py) | Aprobado |
| 19 | MQTT | [guardian/broker.py](guardian/broker.py) | Funciona con el nodo WiFi |
| 20 | Panel web | [panel](panel) | Aprobado |
| 21 | Servidor MCP | [guardian/servidor_mcp.py](guardian/servidor_mcp.py) | Aprobado con el simulador |
| 22 | El Portero | [guardian/portero.py](guardian/portero.py) | Aprobado con el simulador |
| 23 | Investigador | [guardian/investigador.py](guardian/investigador.py) | Aprobado, con el robo simulado |
| 24 | Nodo WiFi (ESP8266) | [24_nodo_wifi](labs/24_nodo_wifi/24_nodo_wifi.ino) | Aprobado, sin sensores todavía |

Cómo correr los labs 18 a 24, también sin la placa: [docs/labs-18-24.es.md](docs/labs-18-24.es.md).

Cada lab incluye todo lo anterior: el 16 lee los siete sensores con la hora de cada lectura, los muestra en la pantalla y la matriz, suena si hay agua, abre la cerradura con tarjeta y clave, manda el relé del ventilador y vigila la puerta y la caja. [firmware/guardian_sensores](firmware/guardian_sensores/guardian_sensores.ino) es siempre la versión más reciente.

Qué piezas, herramientas y cables hacen falta, y dónde va cada una: [docs/materiales-y-montaje.es.md](docs/materiales-y-montaje.es.md).

## Esquema eléctrico

![Esquema eléctrico de los labs 1 a 16](docs/img/esquema_electrico.es.png)

También en [PDF](docs/img/esquema_electrico.es.pdf). Se genera con [docs/fuentes/esquema.py](docs/fuentes/esquema.py).

## Conexiones actuales

| Pieza | Pin del Mega |
| :--- | :--- |
| DHT11 | 2 |
| PIR | 3 |
| Botón HW-483 | 4 |
| LED RGB HW-478 (R, G, B) | 5, 6, 7, con 220 Ω cada uno |
| Luz HW-486 | A1 |
| Sonido HW-485 (AO) | A2 |
| Agua (S) | A0 |
| Agua (+) | 27, solo al leer |
| Distancia HC-SR04 (Trig, Echo) | 24, 25 |
| Bocina | 8, con 220 Ω en serie |
| Reloj DS1307 (SDA, SCL) | 20, 21 |
| Contacto de la puerta HW-497 (S) | 23 |
| GY-521 (SDA, SCL) | 39, 40, en un bus propio |
| Lector RC522 (MISO, MOSI, SCK, SDA) | 50, 51, 52, 53, a 3.3 V |
| Teclado 4x4 (pata 1 a la 8) | A15 a A8 |
| Servo SG90 | 10, con fuente aparte de 5 V |
| Relé HW-482 (S) | 26, con la fuente aparte de 5 V |
| Matriz 8x8 MAX7219 (DIN, CLK, CS) | 36, 37, 38 |
| Pantalla LCD (RS, E, D4 a D7) | 30, 31, 32 a 35. Contraste fijo: 1 kΩ de V0 a GND |

El 5V y el GND del Mega van a los rieles de la protoboard, y los sensores se alimentan de ahí. La excepción es el de agua, que recibe corriente del pin 27 solo mientras se lee, para que no se corroa. El servo usa su propia fuente de 5 V: el **–** de la fuente se une al GND del Mega, y el **+** va solo al servo. Los gráficos están en [docs/img](docs/img).

## Cómo probarlo

1. Instala **Arduino IDE 2** y la librería **DHT sensor library** de Adafruit, con sus dependencias.
2. Con el USB desconectado, cablea el lab siguiendo su gráfico y las letras impresas en cada módulo.
3. Abre el `.ino`, escoge **Arduino Mega or Mega 2560** y súbelo.
4. Abre el Serial Monitor a **115200 baud**.

## Qué dice el Mega

Una línea de estado cada 2 segundos:

```json
{"hora":"2026-12-29T10:18:12","temp_c":24.8,"temp_prom":24.9,"hum":62.0,"mov":0,"luz":"normal","luz_n":640,"ruido":28,"agua":4,"dist_cm":27.9,"alarma":0,"puerta":"cerrada","ventilador":0,"lector":1,"contacto":"cerrado","vigila":0,"inclina":0,"sacudida":0.01,"umbral":28.0,"estado":"verde"}
```

Y un evento en el momento en que algo cambia:

```json
{"evento":"movimiento","valor":1}
{"evento":"sonido","nivel":554}
{"evento":"luz","nivel":"oscuro"}
{"evento":"boton","estado":"amarillo"}
{"evento":"inundacion","valor":1}
{"evento":"alarma","valor":1}
{"evento":"puerta","valor":"abierta"}
{"evento":"ventilador","valor":1}
{"evento":"reloj","valor":"puesto_en_hora"}
{"evento":"lector","valor":"bien","version":146}
{"evento":"tarjeta","valor":"autorizada","fin":"A3F1"}
{"evento":"clave","valor":"correcta"}
{"evento":"contacto","valor":"abierto"}
{"evento":"vigilancia","valor":"encendida"}
{"evento":"intruso","valor":"puerta"}
{"evento":"arranque","lab":16}
{"error":"dht11"}
```

Si el DHT11 falla, `temp_c` y `hum` salen en `null` y los demás sensores siguen. `dist_cm` sale en `null` cuando no hay eco.

Para abrir la puerta, escribe `a` en el Serial Monitor o aprieta el botón un segundo. Se cierra sola a los 5 segundos, o antes con `c`.

El ventilador arranca cuando `temp_prom`, el promedio de 10 lecturas, llega a `umbral`, y para un grado más abajo. Con `v` se prueba 5 segundos; con `+` y `-` se cambia el umbral medio grado.

El reloj toma la hora de la PC la primera vez que se sube el programa, y puede quedar unos minutos atrás. Para ponerlo exacto, manda la fecha y la hora con una T delante: `T2026-12-29 10:18:12`. Si pierde la hora, sale `perdio_la_hora` y `"hora":null`; la pila es una CR1220.

Para guardar una tarjeta, escribe `n` y acércala antes de 15 segundos. Caben cuatro, y quedan guardadas sin corriente; con `b` se borran todas. Una tarjeta guardada pide la clave y las demás salen como `rechazada`. `fin` son los cuatro últimos dígitos de su número. Ese número se puede copiar: no uses este lector solo para proteger una puerta de verdad.

La puerta pide dos cosas: la tarjeta y una clave de 4 números en el teclado. Para poner la clave, escribe `k` y márcala dos veces en el teclado; `*` borra lo marcado. La clave se guarda en la EEPROM, sin cifrar: no está en el código, no sale por el puerto y la pantalla muestra asteriscos. A la tercera clave mala seguida, se bloquea 30 segundos. El botón y la orden `a` abren sin clave: el botón es el de salida, y la `a` es la que va a controlar el Portero.

Con la tecla **A** empieza la vigilancia: da 10 segundos para salir. Desde ahí, si se abre la puerta o alguien mueve, inclina o desconecta el GY-521, suena la sirena y sale `intruso`. Se quita con tarjeta y clave, o con `x` desde la PC. El botón calla la sirena 30 segundos.

Con `p` se prueba el teclado. Durante esa prueba las teclas sí salen por el puerto, así que no marques tu clave ahí.

Si el lector no contesta sale `{"error":"lector",...}` con `sda`, `sck` y `mosi`: el que esté en 0 es el cable que hay que revisar.

**El RC522 trabaja a 3.3 V.** SDA, SCK y MOSI llevan una resistencia de 1 kΩ a 3.3 V, y RST va directo a 3.3 V. El programa solo baja esas líneas o las suelta, y nunca les manda 5 V. No lo cambies por la librería MFRC522 con este cableado: esa sí manda 5 V.

Al abrir el puerto puede salir alguna línea cortada o con símbolos. Quien lea el puerto debe descartar lo que no sea JSON válido.

## Calibración

Los cortes de luz, sonido y agua salen de lo medido con **estos** módulos y en **este** cuarto. Mide los tuyos antes de usarlos.

| Sensor | Medido | Corte |
| :--- | :--- | :--- |
| Luz (A1) | 138 linterna, 640 a 842 cuarto, 975 a 996 tapado | < 300 `fuerte` (sale en 340), > 920 `oscuro` (sale en 880) |
| Sonido (A2) | 18 a 44 calma y voz normal, 230 a 897 golpes | > 200 genera evento |
| Agua (A0) | 4 seco, 29 a 90 húmedo, 136 a 192 con agua | 100 o más: alarma; menos de 70: se quita |

## Seguridad

- Cablea siempre con el USB desconectado.
- Los módulos HW-505 y HW-499 parecen llevar mercurio: no se usan.
- El relé, cuando llegue, solo con cargas de hasta 12 V.
- Es un prototipo de demostración. No sustituye una alarma de incendio certificada ni un sistema de seguridad comercial.

## Estructura

```text
vertex-iot-lab/
├── firmware/guardian_sensores/   # Versión más reciente
├── labs/                         # Un sketch por lab
├── guardian/                     # Labs 18 a 23: puente, MQTT, panel, MCP y Portero
├── panel/                        # Interfaz en Angular, ya compilada en dist/
├── pruebas/                      # Pruebas sin la placa
├── docs/                         # Plan de labs (ES/EN) y gráficos
├── logs/bitacora.md              # Qué se midió, qué falló y por qué
└── video/GUION.md                # Guion del video
```

La historia completa, con los errores incluidos, está en la [bitácora](logs/bitacora.md).

---

**Denis Sánchez Leyva** · Vertex Coders LLC · Miami, FL
