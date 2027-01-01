# IoT Guardian: lab plan

The plan has 24 labs in six levels, from the first sensor to an AI guardian. Labs 1 (DHT11), 2 (PIR), 3 (button and RGB), 4 (light), 5 (sound), 6 (water), 7 (distance), 8 (display), 9 (alarm), 10 (icons), 11 (lock), 12 (fan), 14 (cards) and 15 (two factors) have passed; 13 (clock) and 16 (door and tampering) work, with tests still to do. Labs 18 (bridge) and 20 (panel) have passed with the board. Labs 21 (MCP), 22 (El Portero) and 23 (investigator) have passed with the simulator. Lab 24 (WiFi node) has passed, with no sensors yet. The light sensor reads about 640 in room light and 979 when covered: a high number means dark. The DHT11 read 24.2 °C, and humidity rose from 60 to 67% when breathed on.

## How each lab runs

Every lab follows the same six steps, in this order:

1. Unplug the USB.
2. Wire by the letters printed on the module, not by pin position.
3. Check the wiring with a photo before powering up.
4. Upload the code and open the Serial Monitor at 115200.
5. Run the lab’s pass test.
6. Save the sketch and log the result.

The code for each lab is written when you reach it, with the pins already confirmed in the photo.

### Safety rules

- **Mercury:** the HW-505 module and both HW-499 modules appear to hold a glass capsule with mercury. They stay out of the labs; store them in a sealed bag. The HW-501 detects tilt without that risk.
- **Laser (HW-493):** never point it at eyes or reflective surfaces.
- **Relay:** low-voltage loads only, up to 12 V. No 110 V in these labs.
- **RC522 RFID:** power it at 3.3 V, never 5 V.
- **Servo and motor:** power them from a separate supply, not the Mega, with the grounds joined.
- **Heartbeat (HW-502):** a learning toy, not a medical device.

## Inventory

There are enough parts to finish labs 1 to 23 without buying modules. Parts were identified from photos; each one is confirmed when its lab comes up.

| Group | Parts | Role in the guardian |
| --- | --- | --- |
| Boards | Elegoo Mega 2560, UNO, NodeMCU ESP8266, second WiFi board (HiLetgo) | The Mega runs the sensors |
| Environment | DHT11, thermistor (HW-498), digital temperature (HW-503), water, photoresistor (HW-486), flame (HW-491) | Heat, humidity, flooding, light, fire |
| Presence | PIR, HC-SR04 ultrasonic, IR obstacle (HW-488), line (HW-511), touch (HW-494) | Who moves and how far away |
| Sound | Three microphones (HW-485, HW-496 and the kit’s own) | After-hours noise |
| Doors and knocks | Reed (HW-484, HW-497), Hall (HW-492, HW-495, HW-509), tilt (HW-501), vibration (HW-513), GY-521 | Open door and tampering |
| Access | RC522 RFID with card and fob, membrane keypad, button (HW-483) | Identify the person |
| Control | Two joysticks, two encoders, IR remote and two receivers | Navigate menus |
| Displays | Two 16-pin LCDs, 8x8 matrix, 4-digit display | Show status |
| Lights | RGB (HW-478), two-color LEDs, IR emitter (HW-489), laser (HW-493) | Alert light |
| Action | 5 V relay, SG90 servo, DC motor with propeller, blower, speaker | Respond to an event |
| Time and power | DS1307 clock, two breadboard supplies | Exact time and separate power |

### To confirm

- Two HW modules were face down in the photo; their numbers are still unknown.
- The blue box with red, yellow and white wires is unidentified. Do not connect it.
- The ULN2003 driver is there, but its stepper motor is not visible.
- The Conexant RD02-D110 card is a laptop modem and is not used.

## Mega pin map

Each part keeps its pin from its first lab to the final project, so nothing is rewired or recoded.

| Part | Mega pin |
| --- | --- |
| DHT11 | 2 |
| PIR | 3 |
| Button | 4 |
| RGB (red, green, blue) | 5, 6, 7 |
| Speaker | 8 |
| Servo | 10 |
| IR receiver | 12 |
| Encoder (SW, CLK, DT) | 17, 18, 19 |
| I2C bus: DS1307 | SDA 20, SCL 21 |
| GY-521, its own software bus | SDA 39, SCL 40 |
| Flame | 22 |
| Door reed | 23 |
| Ultrasonic (Trig, Echo) | 24, 25 |
| Relay | 26 |
| Water sensor power | 27 |
| LCD (RS, E, D4 to D7) | 30, 31, 32 to 35 |
| 8x8 matrix (DIN, CLK, CS) | 36, 37, 38 |
| RFID (MISO, MOSI, SCK, SDA) | 50, 51, 52, 53 |
| Water, light, sound, thermistor | A0, A1, A2, A3 (sound DO output on 28) |
| Joystick (X, Y) | A4, A5 |
| Membrane keypad | A8 to A15 |

### Conflicts already planned for

- The DS1307 and GY-521 share I2C address 0x68. That is why the GY-521 has its own bus, on pins 39 and 40.
- The IR receiver and the speaker’s `tone()` function share Timer 2. They are not used in the same program.
- The RC522 runs at 3.3 V and the Mega at 5 V. MOSI, SCK and SDA each have 1 kΩ to 3.3 V, RST goes straight to 3.3 V, and the program never sends 5 V.
- The water sensor corrodes if it is always powered. Pin 27 powers it only while reading.

## The labs

### Level 1: one sensor at a time

| Lab | Parts | What you learn | Passes when |
| --- | --- | --- | --- |
| 1. Temperature (done) | DHT11 | Libraries and JSON over serial | Humidity rises with a breath |
| 2. Motion (done) | PIR | Digital inputs | It reports movement and returns to zero when still |
| 3. Traffic light (done) | Button, RGB | Outputs and debouncing | Each press changes one color only |
| 4. Light (done) | Photoresistor | Analog inputs | The value changes when covered |
| 5. Sound (done) | Microphone | Thresholds and calibration | A clap triggers it; talking does not |
| 6. Water (done) | Water sensor | Powering a sensor only to read it | It tells dry from wet |
| 7. Distance (done) | HC-SR04 | Measuring time | Within 1 cm of a ruler at 20 cm |

### Level 2: making the Mega respond

| Lab | Parts | What you learn | Passes when |
| --- | --- | --- | --- |
| 8. Display (done) | LCD, 1 kΩ and 220 Ω resistors | Showing data | It shows live temperature and motion |
| 9. Alarm (done) | Speaker | Tones without `delay()` | It sounds without slowing the readings |
| 10. Icons (done) | 8x8 matrix | Serial display bus | The icon changes with the state |
| 11. Lock (done) | Servo, separate supply | Separate power | It opens and closes without resetting the Mega |
| 12. Fan (done) | Relay, DC motor | Controlling a load | It starts above the set temperature |

### Level 3: combining sensors

| Lab | Parts | What you learn | Passes when |
| --- | --- | --- | --- |
| 13. Exact time (battery test to do) | DS1307 | I2C bus | It keeps time without power |
| 14. Cards | RC522 | SPI bus and 3.3 V levels | It accepts yours and rejects another |
| 15. Two factors | RFID, keypad, servo | State machine | It opens only with card and code |
| 16. Door and tampering | Reed, GY-521 | Detecting tampering | It reports an open door and a moved box |
| 17. Full station | Everything above | Joining modules without blocking | It runs for an hour without hanging |

### Level 4: connecting to the PC

| Lab | Parts | What you learn | Passes when |
| --- | --- | --- | --- |
| 18. Python bridge | Mega over USB | Reading serial and filtering noise | It saves to SQLite and reconnects by itself |
| 19. MQTT | Local broker in Python | Publish and subscribe | Another program receives the events |
| 20. Web panel | FastAPI, Angular | Live data | Motion shows on screen in under 2 s |

### Level 5: artificial intelligence

| Lab | Parts | What you learn | Passes when |
| --- | --- | --- | --- |
| 21. Read-only MCP | MCP server, local model | Letting the model query sensors | It answers with real data, not invented data |
| 22. Actions with permission | El Portero | Guardrails in the physical world | It blocks opening the lock without authorization |
| 23. Investigator | Event history | Cross-checking signals | It explains a simulated incident citing the events |

### Level 6: wireless

| Lab | Parts | What you learn | Passes when |
| --- | --- | --- | --- |
| 24. WiFi node | ESP8266, micro-USB data cable | MQTT over WiFi with a password | It publishes from another room |
| 25. Door camera (proposed) | Camera that delivers video on the local network, own router | Local vision, saving a photo and an event | It reports `paquete_llego` (package arrived) and `paquete_no_esta` (package gone), with photo and time |

## Final project: the guardian

The guardian watches a server room, a clinic or a warehouse and explains what happened instead of only sounding an alarm. An event follows this path:

1. The sensors detect something and the Mega turns it into JSON.
2. The Python bridge validates the line, saves it and publishes it over MQTT.
3. The MCP server gives the model the current state and the history.
4. The model cross-checks the signals and proposes an action.
5. El Portero approves or blocks the action.
6. The Mega carries it out: light, speaker, fan or lock.

Fire, water and forced-door alarms trigger on the Mega itself. They keep working with the PC or the model switched off.

### Client demo

At a simulated 3 AM, the door opens without a card. The light turns red, the panel shows the event and the model writes the report: what happened, in what order and what to check. It then tries to open the lock, and El Portero blocks it.

### Scope

This is a demonstration prototype. It does not replace a certified fire alarm or a commercial security system.
