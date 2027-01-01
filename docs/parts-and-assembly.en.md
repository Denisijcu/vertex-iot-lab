# Parts, wires and assembly

What has to be on the table **before** the first wire goes in, and where each part goes. Español: [materiales-y-montaje.es.md](materiales-y-montaje.es.md).

Status: the layout is designed, **not built yet**. Module widths are typical for each type, not measured. The reader and the display keep the rows from labs 14 and 8, which already worked.

## Tools

| Tool | What for | Needed? |
| :--- | :--- | :--- |
| Multimeter with a continuity beep | Knowing whether a wire or a rail really connects | Yes |
| Cutters and fine-nose pliers | Trimming resistor legs, inserting wires without bending them | Yes |
| Small screwdriver | Relay terminals | Yes |
| 5 V supply with a current limit | Servo, relay and motor. Here, a TACKLIFE at 5.00 V and 1 A | Yes |
| Paper tape and a fine marker | Wire labels | Yes |
| Board or thick cardboard, about 30 x 40 cm | Fixing everything down | Yes |
| Double-sided tape and ties | Breadboards, wire bundles | Yes |
| USB **data** cable | The Mega and the NodeMCU. A charge-only cable will not do | Yes |
| Soldering iron and solder | Only for the printed circuit board | Later |

## Breadboards

| Breadboard | Size | Use |
| :--- | :--- | :--- |
| Large | 63 rows, 4 rails | 10 modules and the speaker |
| Medium, white | 30 rows | LCD |
| Medium, clear | 30 rows | RC522 reader, **3.3 V only** |
| Mini | 17 rows, no rails | Power from the separate supply |

## Resistors

| Value | Quantity | Where |
| :--- | :--- | :--- |
| 220 Ω | 5 | RGB light (3), speaker (1), LCD backlight (1) |
| 1 kΩ | 4 | Reader (3), LCD contrast (1) |

## Wire inventory

For the full Mega build. The NodeMCU is not included.

| Type | Quantity | Detail |
| :--- | :--- | :--- |
| Male-male, signal to the Mega | 38 | Large board 18, LCD 6, reader 4, servo and relay 2, keypad 8 |
| Short male-male, inside one board | 31 | Large board 19, LCD 4, reader 3, servo and relay 5 |
| Male-male, power between Mega, boards and supply | 11 | Large 4, LCD 2, reader 2, mini 1, supply 2 |
| Male-male, speaker | 2 | Red and black |
| **Total male-male** | **82** | |
| **Female-male** | **6** | PIR 3, water sensor 3 |

With spares: **100 male-male and 20 female-male**. For the 31 short ones, rigid U-shaped jumpers are better: they lie flat and do not snag.

If a module sits away from the breadboard, such as the contact on a real door, swap its wires for female-male ones.

**Colors:** red 5 V, black GND, orange 3.3 V, purple the + of the separate supply, any other color for signals.

**Labels:** every signal wire carries its pin number at both ends. If it comes out, the wire itself says where it goes back.

## Where each part goes

![Large board](img/layout_1_large.en.png)

![The table and the small boards](img/layout_2_table.en.png)

Why this way:

- **Two rows of modules, back to back.** It uses the 63 rows on both sides and leaves the wires in front of each part.
- **Two power feeds on the large board.** If one comes loose, the ten modules do not all go down.
- **The matrix on the opposite rail from the microphone.** The noise went up when the matrix arrived. Separate rails may help; it has to be measured.
- **One board per voltage.** 3.3 V on the clear one, the separate supply on the mini.

## Assembly order

USB unplugged and supply off at every step.

1. Place the parts on the breadboards **without wires** and check that they fit. Then fix the breadboards and the Mega to the base.
2. Check the rails with the multimeter, end to end.
3. Connect power to the large board. Check that there is no beep between + and –.
4. Add the large board's modules one at a time: short +, short –, signal. Label and photo.
5. Plug in the USB and watch the Serial Monitor. Do not go on until all of them answer.
6. Display. Then the reader. Then the keypad. One test after each.
7. Last, the supply, servo, relay and motor.
8. Tie the bundles to the base, about 5 cm from each breadboard.

## The road to a printed circuit board

The order matters: a board copies the circuit as it is, mistakes included.

1. **A fixed build**, with this layout.
2. **One hour without hanging** (lab 17). That proves the circuit is ready to be copied.
3. **Measure:** total USB current, the width of each module and the real order of its pins.
4. **Design in KiCad:** a two-sided board that plugs onto the Mega, with one connector per part and the 9 resistors soldered. The modules stay the same and can be replaced.
5. **Check:** print it on paper at full size and lay the parts on it before sending it out to be made.

Connectors for the first version: DHT11, PIR, button, light, door, water, servo and relay (3 pins each); RGB, microphone, distance and GY-521 (4); clock and matrix (5); reader and keypad (8); LCD (16); speaker and supply (2).
