# Vertex-IoT-Lab

🇪🇸 [Léelo en español](README.md)

**24 labs to build a physical guardian with AI**, from the first sensor to an agent that explains what happened in a room. Developed by **Vertex Coders LLC**.

The sensors connect to an **Arduino Mega 2560**, which speaks **JSON over USB**. In later levels, Python stores and publishes that data, a local model queries it through **MCP**, and a guardrail (**El Portero**) approves or blocks every action on the physical world.

> **Status: work in progress.** Labs 1 to 10 have passed. The Python, MQTT, MCP and AI parts are not written yet.

![Lab 3 circuit](docs/img/lab03_boton_y_rgb.png)

## The labs

| Lab | Topic | Code | Status |
| :--- | :--- | :--- | :--- |
| 1 | Temperature and humidity (DHT11) | [01_temperatura](labs/01_temperatura/01_temperatura.ino) | Passed |
| 2 | Motion (PIR) | [02_movimiento](labs/02_movimiento/02_movimiento.ino) | Passed |
| 3 | Button and RGB traffic light | [03_semaforo](labs/03_semaforo/03_semaforo.ino) | Passed |
| 4 | Light (HW-486) | [04_luz](labs/04_luz/04_luz.ino) | Passed |
| 5 | Sound (HW-485) | [05_sonido](labs/05_sonido/05_sonido.ino) | Passed |
| 6 | Water | [06_agua](labs/06_agua/06_agua.ino) | Passed |
| 7 | Distance (HC-SR04) | [07_distancia](labs/07_distancia/07_distancia.ino) | Passed |
| 8 | LCD display | [08_pantalla](labs/08_pantalla/08_pantalla.ino) | Passed |
| 9 | Alarm (speaker) | [09_alarma](labs/09_alarma/09_alarma.ino) | Passed |
| 10 | Icons (8x8 matrix) | [10_iconos](labs/10_iconos/10_iconos.ino) | Passed |
| 11 to 24 | Lock, RFID, Python, MQTT, MCP, AI and WiFi | — | [In the plan](docs/lab-plan.en.md) |

Each lab includes everything before it: Lab 10 reads all seven sensors, shows them on the display and the matrix, and sounds an alarm when there is water. [firmware/guardian_sensores](firmware/guardian_sensores/guardian_sensores.ino) is always the latest version.

## Current wiring

| Part | Mega pin |
| :--- | :--- |
| DHT11 | 2 |
| PIR | 3 |
| Button HW-483 | 4 |
| RGB LED HW-478 (R, G, B) | 5, 6, 7, with 220 Ω each |
| Light HW-486 | A1 |
| Sound HW-485 (AO) | A2 |
| Water (S) | A0 |
| Water (+) | 27, only while reading |
| Distance HC-SR04 (Trig, Echo) | 24, 25 |
| Speaker | 8, with 220 Ω in series |
| 8x8 matrix MAX7219 (DIN, CLK, CS) | 36, 37, 38 |
| LCD display (RS, E, D4 to D7) | 30, 31, 32 to 35. Fixed contrast: 1 kΩ from V0 to GND |

The Mega's 5V and GND feed the breadboard rails, and the sensors are powered from there. The exception is the water sensor, which gets power from pin 27 only while it is read, so it does not corrode. The diagrams are in [docs/img](docs/img), labeled in Spanish for now.

## Try it

1. Install **Arduino IDE 2** and Adafruit's **DHT sensor library**, with its dependencies.
2. With the USB unplugged, wire the lab following its diagram and the letters printed on each module.
3. Open the `.ino`, pick **Arduino Mega or Mega 2560** and upload it.
4. Open the Serial Monitor at **115200 baud**.

## What the Mega says

One status line every 2 seconds:

```json
{"temp_c":24.8,"hum":62.0,"mov":0,"luz":"normal","luz_n":640,"ruido":28,"agua":4,"dist_cm":27.9,"alarma":0,"estado":"verde"}
```

And an event the moment something changes:

```json
{"evento":"movimiento","valor":1}
{"evento":"sonido","nivel":554}
{"evento":"luz","nivel":"oscuro"}
{"evento":"boton","estado":"amarillo"}
{"evento":"inundacion","valor":1}
{"evento":"alarma","valor":1}
{"evento":"arranque","lab":10}
{"error":"dht11"}
```

| Field | Meaning |
| :--- | :--- |
| `hum`, `mov` | Humidity (%), motion (0 or 1) |
| `luz` | Light: `oscuro` (dark), `normal`, `fuerte` (bright) |
| `luz_n` | Raw light reading (a high number means dark) |
| `ruido` | Sound level: loudest swing in the last 2 seconds |
| `agua` | Water level reading; `inundacion` is the flood event (1 on, 0 off) |
| `dist_cm` | Distance in cm; `null` when no echo returns |
| `alarma` | Siren: 1 sounding, 0 silent. It stays on until the button is pressed |
| `estado` | Traffic light: `verde`, `amarillo`, `rojo` (green, yellow, red) |

If the DHT11 fails, `temp_c` and `hum` become `null` and the other sensors keep reporting.

A cut-off or garbled line can appear when the port opens. Any reader should discard whatever is not valid JSON.

## Calibration

The light, sound and water thresholds come from **these** modules in **this** room. Measure yours before using them.

| Sensor | Measured | Threshold |
| :--- | :--- | :--- |
| Light (A1) | 138 flashlight, 640 to 842 room, 975 to 996 covered | < 300 `fuerte` (leaves at 340), > 920 `oscuro` (leaves at 880) |
| Sound (A2) | 18 to 44 quiet and normal voice, 230 to 897 loud | > 200 raises an event |
| Water (A0) | 4 dry, 29 to 90 damp, 136 to 192 in water | 100 or more: alarm; below 70: cleared |

## Safety

- Always wire with the USB unplugged.
- The HW-505 and HW-499 modules appear to contain mercury: they are not used.
- The relay, when its lab comes, only switches loads up to 12 V.
- This is a demonstration prototype. It does not replace a certified fire alarm or a commercial security system.

## Structure

```text
vertex-iot-lab/
├── firmware/guardian_sensores/   # Latest version
├── labs/                         # One sketch per lab
├── docs/                         # Lab plan (ES/EN) and diagrams
├── logs/bitacora.md              # What was measured, what failed and why (Spanish)
└── video/GUION.md                # Video script outline
```

---

**Denis Sánchez Leyva** · Vertex Coders LLC · Miami, FL
