# Vertex-IoT-Lab

🇬🇧 [Read this in English](README.en.md)

**24 labs para construir un guardián físico con IA**, del primer sensor a un agente que explica lo que pasó en un cuarto. Desarrollado por **Vertex Coders LLC**.

Los sensores van a un **Arduino Mega 2560**, que habla **JSON por USB**. En los niveles siguientes, Python guarda y publica esos datos, un modelo local los consulta por **MCP** y un guardrail (**el Portero**) aprueba o bloquea cada acción sobre el mundo físico.

> **Estado: en construcción.** Labs 1 al 4 aprobados, Lab 5 en la última prueba. La parte de Python, MQTT, MCP e IA todavía no está escrita.

![Circuito del Lab 3](docs/img/lab03_boton_y_rgb.png)

## Los labs

| Lab | Tema | Código | Estado |
| :--- | :--- | :--- | :--- |
| 1 | Temperatura y humedad (DHT11) | [01_temperatura](labs/01_temperatura/01_temperatura.ino) | Aprobado |
| 2 | Movimiento (PIR) | [02_movimiento](labs/02_movimiento/02_movimiento.ino) | Aprobado |
| 3 | Botón y semáforo RGB | [03_semaforo](labs/03_semaforo/03_semaforo.ino) | Aprobado |
| 4 | Luz (HW-486) | [04_luz](labs/04_luz/04_luz.ino) | Aprobado |
| 5 | Sonido (HW-485) | [05_sonido](labs/05_sonido/05_sonido.ino) | Falta la prueba de voz |
| 6 a 24 | Agua, distancia, pantallas, cerradura, RFID, Python, MQTT, MCP, IA y WiFi | — | [En el plan](docs/plan-de-labs.es.md) |

Cada lab incluye todo lo anterior: el 5 ya lee los cinco. [firmware/guardian_sensores](firmware/guardian_sensores/guardian_sensores.ino) es siempre la versión más reciente.

## Conexiones actuales

| Pieza | Pin del Mega |
| :--- | :--- |
| DHT11 | 2 |
| PIR | 3 |
| Botón HW-483 | 4 |
| LED RGB HW-478 (R, G, B) | 5, 6, 7, con 220 Ω cada uno |
| Luz HW-486 | A1 |
| Sonido HW-485 (AO) | A2 |

El 5V y el GND del Mega van a los rieles de la protoboard, y todos los sensores se alimentan de ahí. Los gráficos están en [docs/img](docs/img).

## Cómo probarlo

1. Instala **Arduino IDE 2** y la librería **DHT sensor library** de Adafruit, con sus dependencias.
2. Con el USB desconectado, cablea el lab siguiendo su gráfico y las letras impresas en cada módulo.
3. Abre el `.ino`, escoge **Arduino Mega or Mega 2560** y súbelo.
4. Abre el Serial Monitor a **115200 baud**.

## Qué dice el Mega

Una línea de estado cada 2 segundos:

```json
{"temp_c":24.8,"hum":62.0,"mov":0,"luz":"normal","ruido":28,"estado":"verde"}
```

Y un evento en el momento en que algo cambia:

```json
{"evento":"movimiento","valor":1}
{"evento":"sonido","nivel":554}
{"evento":"luz","nivel":"oscuro"}
{"evento":"boton","estado":"amarillo"}
{"error":"dht11"}
```

Al abrir el puerto puede salir alguna línea cortada o con símbolos. Quien lea el puerto debe descartar lo que no sea JSON válido.

## Calibración

Los cortes de luz y sonido salen de lo medido con **estos** módulos y en **este** cuarto. Mide los tuyos antes de usarlos.

| Sensor | Medido | Corte |
| :--- | :--- | :--- |
| Luz (A1) | 138 linterna, 640 cuarto, 979 tapado | < 300 `fuerte`, > 800 `oscuro` |
| Sonido (A2) | 20 a 30 calma, 297 a 897 golpes | > 200 genera evento |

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
├── docs/                         # Plan de labs (ES/EN) y gráficos
├── logs/bitacora.md              # Qué se midió, qué falló y por qué
└── video/GUION.md                # Guion del video
```

La historia completa, con los errores incluidos, está en la [bitácora](logs/bitacora.md).

---

**Denis Sánchez Leyva** · Vertex Coders LLC · Miami, FL
