"""acomodo.py - Dibuja el acomodo de las piezas en los boards, en espanol y en ingles.
Uso, desde E:\\vertex-iot-lab:  python docs/fuentes/acomodo.py docs/img      (necesita cairosvg)
Los anchos de los modulos son los tipicos de cada tipo, no estan medidos en las piezas de Denis."""
import sys
import cairosvg

RED, BLK, NAR, GRN, BLU, PUR, GR, PCB = '#c41e1e', '#111111', '#d9730d', '#0a7a3b', '#1d4e89', '#7a3fb0', '#555', '#26323f'
# lado, nombre es/en, filas que ocupa, [(fila, letra, destino)]   destino: '+', '-', '' (vacia) o pin
MOD = [
 ('L', 'DHT11', 'DHT11', 1, 7, [(3, 'S', '2'), (4, '+', '+'), (5, '–', '-')]),
 ('L', 'Luz HW-486', 'Light HW-486', 9, 15, [(11, 'S', 'A1'), (12, '+', '+'), (13, '–', '-')]),
 ('L', 'Micrófono HW-485', 'Microphone HW-485', 17, 23, [(18, 'AO', 'A2'), (19, 'G', '-'), (20, '+', '+'), (21, 'DO', '')]),
 ('L', 'Distancia HC-SR04', 'Distance HC-SR04', 25, 43, [(32, 'VCC', '+'), (33, 'Trig', '24'), (34, 'Echo', '25'), (35, 'GND', '-')]),
 ('L', 'Puerta HW-497', 'Door HW-497', 45, 51, [(47, 'S', '23'), (48, '+', '+'), (49, '–', '-')]),
 ('L', 'Caja GY-521', 'Box GY-521', 53, 62, [(54, 'VCC', '+'), (55, 'GND', '-'), (56, 'SCL', '40'), (57, 'SDA', '39'), (58, 'XCL', ''), (59, 'XDA', ''), (60, 'AD0', ''), (61, 'INT', '')]),
 ('R', 'Botón HW-483', 'Button HW-483', 1, 7, [(3, 'S', '4'), (4, '+', '+'), (5, '–', '-')]),
 ('R', 'Luz RGB HW-478', 'RGB light HW-478', 9, 15, [(10, 'R', 'r'), (11, 'G', 'r'), (12, 'B', 'r'), (13, '–', '-')]),
 ('R', 'Reloj DS1307', 'Clock DS1307', 30, 40, [(33, 'VCC', '+'), (34, 'GND', '-'), (35, 'SDA', '20'), (36, 'SCL', '21'), (37, 'SQ', '')]),
 ('R', 'Matriz 8x8', '8x8 matrix', 44, 58, [(49, 'VCC', '+'), (50, 'GND', '-'), (51, 'DIN', '36'), (52, 'CS', '38'), (53, 'CLK', '37')]),
]


class S:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.a = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>']

    def T(s, x, y, t, z=28, c=BLK, an='start', w='normal'):
        s.a.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{z}" fill="{c}" text-anchor="{an}" font-weight="{w}">{t}</text>')

    def R(s, x, y, w, h, f, st='none', sw=3, r=10):
        s.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{st}" stroke-width="{sw}"/>')

    def L(s, pts, c, w=7):
        s.a.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

    def D(s, x, y, r=5, c='#9aa4ad'):
        s.a.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

    def save(s, p):
        s.a.append('</svg>')
        cairosvg.svg2png(''.join(s.a).encode(), write_to=p)


def resistor(s, x, y1, y2, val, lx):
    s.L(f'{x},{y1} {x},{y2}', '#777', 5)
    s.R(x - 9, (y1 + y2) / 2 - 34, 18, 68, '#8ecae6', '#1d4e89', 2, 7)
    if val:
        s.T(lx, (y1 + y2) / 2 + 9, val, 24, BLU, 'start', 'bold')


def grande(L, out):
    es = L == 'es'
    t = lambda a, b: a if es else b
    P, Y0 = 36, 330
    s = S(1500, Y0 + 63 * P + 330)
    Y = lambda r: Y0 + (r - 1) * P
    s.T(50, 66, t('Board grande: los sensores', 'Large board: the sensors'), 44, w='bold')
    s.T(50, 112, t('Cada módulo va parado junto al canal del centro, mirando hacia afuera.', 'Each module stands next to the center channel, facing out.'), 27, GR)
    s.T(50, 150, t('Sus cables entran por delante. A la izquierda y a la derecha, el pin del Mega.', 'Its wires go in at the front. On the left and right, the Mega pin.'), 27, GR)
    bx, bw = 470, 560
    s.R(bx, Y0 - 62, bw, 63 * P + 90, '#fbfbf8', '#999', 3, 16)
    cx = {c: bx + 128 + i * 30 for i, c in enumerate('abcde')}
    cx.update({c: bx + 312 + i * 30 for i, c in enumerate('fghij')})
    rail = {'L-': bx + 32, 'L+': bx + 72, 'R+': bx + bw - 72, 'R-': bx + bw - 32}
    s.R(bx + 262, Y0 - 62, 36, 63 * P + 90, '#e4e4de', r=0)
    for k, x in rail.items():
        s.L(f'{x},{Y(1)} {x},{Y(63)}', '#f0b9b9' if '+' in k else '#b9cbe6', 12)
        s.T(x, Y(63) + 32, '+' if '+' in k else '–', 34, RED if '+' in k else BLU, 'middle', 'bold')
    for c, x in cx.items():
        s.T(x, Y0 - 28, c, 22, GR, 'middle')
    for r in range(1, 64):
        for x in list(cx.values()) + list(rail.values()):
            s.D(x, Y(r), 4)
        if r == 1 or r % 5 == 0:
            s.T(bx + 280, Y(r) + 7, r, 20, GR, 'middle')
    for side, nes, nen, r1, r2, pins in MOD:
        left = side == 'L'
        x = cx['e'] if left else cx['f']
        s.R(x - 11, Y(r1) - 14, 22, (r2 - r1) * P + 28, PCB, r=5)
        tx, an = (445, 'end') if left else (1055, 'start')
        ys = [Y(p[0]) for p in pins]
        s.R(50 if left else 1050, Y(r1) - 16, 400, (r2 - r1) * P + 32, '#f4f7fa', '#c8d2dc', 2)
        nx = 66 if left else 1434
        s.T(nx, Y(r1) + 14, es and nes or nen, 27, BLK, 'start' if left else 'end', 'bold')
        for (r, let, d), y in zip(pins, ys):
            s.D(x, y, 9, '#f2c14e')
            hole = cx['c'] if left else cx['j'] if 'RGB' in nes else cx['h']
            if d in '+-' and d:
                rx = rail[side + d]
                s.L(f'{hole},{y} {rx},{y}', RED if d == '+' else BLK, 7)
                s.D(rx, y, 8, RED if d == '+' else BLK)
                s.T(tx, y + 9, f'{let}', 25, RED if d == '+' else BLK, an)
            elif d == 'r':
                s.T(tx, y + 9, let, 25, GR, an)
            elif d:
                hx = cx['a'] if left else cx['j']
                s.L(f'{hx},{y} {bx - 8 if left else bx + bw + 8},{y}', GRN, 7)
                if left:  # cairosvg no alinea bien a la derecha un texto con partes: van separados
                    s.T(445, y + 9, d, 27, BLU, 'end', 'bold')
                    s.T(392, y + 9, f'{let} →', 27, BLK, 'end')
                else:
                    s.T(tx, y + 9, f'{let} → <tspan fill="{BLU}" font-weight="bold">{d}</tspan>', 27)
            else:
                s.T(tx, y + 9, f'{let} ' + t('vacía', 'empty'), 23, '#8a8a8a', an)
    # resistencias del RGB y bocina
    for k, (c, let, pin) in enumerate((('g', 'R', '5'), ('h', 'G', '6'), ('i', 'B', '7'))):
        a, b = 10 + k, 16 + k
        resistor(s, cx[c], Y(a), Y(b), '', 0)
        s.L(f'{cx["j"]},{Y(b)} {bx + bw + 8},{Y(b)}', GRN)
    s.R(1050, Y(16) - 20, 400, 2 * P + 40, '#eef7f0', '#9cc9ab', 2)
    for k, (let, pin) in enumerate((('R', '5'), ('G', '6'), ('B', '7'))):
        s.T(1060, Y(16 + k) + 9, f'{let} → <tspan fill="{BLU}" font-weight="bold">{pin}</tspan>', 27)
    s.T(1434, Y(17) + 9, '3 x 220 Ω', 24, BLU, 'end', 'bold')
    resistor(s, cx['g'], Y(21), Y(27), '', 0)
    s.L(f'{cx["j"]},{Y(21)} {bx + bw + 8},{Y(21)}', GRN)
    s.L(f'{cx["j"]},{Y(27)} {bx + bw + 8},{Y(27)}', RED)
    s.L(f'{rail["R-"]},{Y(25)} {bx + bw + 8},{Y(25)}', BLK)
    s.D(rail['R-'], Y(25), 8, BLK)
    s.R(1050, Y(21) - 20, 400, 6 * P + 40, '#f4f7fa', '#c8d2dc', 2)
    s.T(1434, Y(21) + 9, t('Bocina', 'Speaker'), 27, BLK, 'end', 'bold')
    s.T(1060, Y(21) + 9, f'→ <tspan fill="{BLU}" font-weight="bold">8</tspan>', 27)
    s.T(1060, Y(23) + 9, t('220 Ω entre 21 y 27', '220 Ω from 21 to 27'), 24, BLU)
    s.T(1060, Y(25) + 9, t('cable negro', 'black wire'), 25)
    s.T(1060, Y(27) + 9, t('cable rojo', 'red wire'), 25, RED)
    # alimentacion
    s.L(f'{rail["L+"]},{Y(1)} {rail["L+"]},{Y0 - 94} 350,{Y0 - 94}', RED, 9)
    s.L(f'{rail["L-"]},{Y(1)} {rail["L-"]},{Y0 - 66} 350,{Y0 - 66}', BLK, 9)
    s.L(f'{rail["R+"]},{Y(1)} {rail["R+"]},{Y0 - 94} 1115,{Y0 - 94}', RED, 9)
    s.L(f'{rail["R-"]},{Y(1)} {rail["R-"]},{Y0 - 66} 1115,{Y0 - 66}', BLK, 9)
    s.T(50, Y0 - 86, t('5V y GND del Mega', 'Mega 5V and GND'), 25, BLK, 'start', 'bold')
    s.T(50, Y0 - 52, t('(junto a 3.3V)', '(next to 3.3V)'), 24, GR)
    s.T(1130, Y0 - 86, t('5V y GND del Mega', 'Mega 5V and GND'), 25, BLK, 'start', 'bold')
    s.T(1130, Y0 - 52, t('(conector doble)', '(double header)'), 24, GR)
    yb = Y(63) + 66
    s.R(50, yb, 1400, 230, '#fff8e8', '#d9a441', 3)
    for i, (x, c) in enumerate((
        (t('Las letras de tu pieza mandan. Si vienen en otro orden, cambia la fila, nunca el pin.', 'The letters on your part rule. If the order differs, change the row, never the pin.'), BLK),
        (t('Agua y PIR no van aquí: van por cable. Agua: S a A0, + al 27, – al riel. PIR: OUT al 3, VCC y GND al riel.', 'Water and PIR stay off: water S to A0, + to 27, – to the rail. PIR OUT to 3, VCC and GND to the rail.'), BLK),
        (t('Mira la raya del riel: si se corta a la mitad del board, une las dos mitades con un cable.', 'Look at the rail stripe: if it breaks halfway down, join both halves with a wire.'), RED),
        (t('Anchos típicos de cada módulo. Presenta las piezas sin cables antes de empezar.', 'Typical module widths. Place the parts without wires before you start.'), GR))):
        s.T(76, yb + 50 + i * 48, x, 23 if L == 'es' else 23, c, 'start', 'bold' if c == RED else 'normal')
    s.save(f'{out}/' + t('acomodo_1_grande.es.png', 'layout_1_large.en.png'))


def chicos(L, out):
    es = L == 'es'
    t = lambda a, b: a if es else b
    s = S(1500, 2330)
    s.T(50, 66, t('La mesa entera y los boards chicos', 'The whole table and the small boards'), 44, w='bold')
    s.T(50, 112, t('Todo pegado a una sola tabla. Nada queda colgando de un cable.', 'Everything fixed to one base. Nothing hangs from a wire.'), 27, GR)
    # mapa
    s.R(50, 145, 1400, 760, '#f7f3ea', '#b59b6a', 5, 18)
    def caja(x, y, w, h, n, d, c, f='#fff'):
        s.R(x, y, w, h, f, c, 5)
        s.T(x + w / 2, y + h / 2 - 6, n, 29, c, 'middle', 'bold')
        for i, q in enumerate(d if isinstance(d, tuple) else (d,)):
            s.T(x + w / 2, y + h / 2 + 30 + i * 30, q, 23, GR, 'middle')
    caja(90, 190, 300, 670, t('1. GRANDE', '1. LARGE'), (t('10 módulos', '10 modules'), t('y la bocina', 'and speaker')), GRN)
    caja(590, 330, 330, 400, 'MEGA 2560', t('USB hacia atrás', 'USB to the back'), BLU, '#dbe9f8')
    caja(1080, 190, 330, 170, t('2. PANTALLA', '2. DISPLAY'), 'LCD', BLU)
    caja(1080, 400, 330, 170, t('3. TRANSPARENTE', '3. CLEAR'), t('lector, solo 3.3 V', 'reader, 3.3 V only'), NAR)
    caja(1080, 610, 330, 110, t('4. MINI', '4. MINI'), t('fuerza, 5 V aparte', 'power, own 5 V'), PUR)
    caja(1080, 750, 330, 110, t('Relé, servo, motor', 'Relay, servo, fan'), t('fijos a la tabla', 'fixed to the base'), PUR, '#faf6fd')
    caja(590, 765, 330, 95, t('Teclado', 'Keypad'), 'A15 … A8', GR)
    for x1, y1, x2, y2, c in ((390, 530, 590, 530, GRN), (920, 420, 1080, 275, BLU), (920, 500, 1080, 485, NAR), (920, 620, 1080, 665, PUR), (755, 730, 755, 765, GR)):
        s.L(f'{x1},{y1} {x2},{y2}', c, 14)
    s.T(490, 510, t('un mazo', 'one bundle'), 24, GR, 'middle')
    # lector
    y0 = 950
    s.R(50, y0, 690, 640, '#fff', NAR, 4)
    s.T(76, y0 + 48, t('3. TRANSPARENTE: el lector', '3. CLEAR: the reader'), 29, NAR, w='bold')
    s.T(76, y0 + 86, t('Mismas filas del Lab 14. Aquí no entra 5 V.', 'Same rows as lab 14. No 5 V in here.'), 23, GR)
    rows = [(13, 'SDA', '53', '1 kΩ → 3.3V'), (14, 'SCK', '52', '1 kΩ → 3.3V'), (15, 'MOSI', '51', '1 kΩ → 3.3V'), (16, 'MISO', '50', ''), (17, 'IRQ', t('vacía', 'empty'), ''), (18, 'GND', t('riel –', '– rail'), ''), (19, 'RST', t('riel + (3.3V)', '+ rail (3.3V)'), ''), (20, '3.3V', t('riel + (3.3V)', '+ rail (3.3V)'), '')]
    s.T(76, y0 + 134, t('Fila', 'Row'), 23, GR); s.T(170, y0 + 134, t('Pata', 'Pin'), 23, GR); s.T(310, y0 + 134, t('Va a', 'Goes to'), 23, GR); s.T(540, y0 + 134, t('Además', 'Plus'), 23, GR)
    for i, (r, a, b, c) in enumerate(rows):
        y = y0 + 176 + i * 46
        if i % 2 == 0: s.R(66, y - 32, 658, 44, '#fdf3ea', r=6)
        s.T(76, y, r, 27); s.T(170, y, a, 27, w='bold'); s.T(310, y, b, 27, BLU, w='bold'); s.T(540, y, c, 23, NAR)
    s.T(76, y0 + 560, t('Rieles: + al 3.3V del Mega, – a GND.', 'Rails: + to the Mega 3.3V, – to GND.'), 24, RED, w='bold')
    s.T(76, y0 + 600, t('Lector clavado en la columna c.', 'Reader plugged into column c.'), 24, GR)
    # pantalla
    s.R(770, y0, 680, 640, '#fff', BLU, 4)
    s.T(796, y0 + 48, t('2. PANTALLA: el LCD', '2. DISPLAY: the LCD'), 29, BLU, w='bold')
    s.T(796, y0 + 86, t('Igual que en el Lab 8. Rieles desde el GRANDE.', 'Same as lab 8. Rails fed from the LARGE board.'), 23, GR)
    for i, (a, b) in enumerate((('1 VSS · 5 RW · 16 K', t('riel –', '– rail')), ('2 VDD', t('riel +', '+ rail')), ('3 V0', t('1 kΩ al riel –', '1 kΩ to – rail')), ('15 A', t('220 Ω al riel +', '220 Ω to + rail')), ('4 RS', '30'), ('6 E', '31'), ('11 D4 · 12 D5', '32 · 33'), ('13 D6 · 14 D7', '34 · 35'), ('7 · 8 · 9 · 10', t('vacías', 'empty')))):
        y = y0 + 140 + i * 50
        if i % 2 == 0: s.R(786, y - 33, 648, 46, '#edf3fa', r=6)
        s.T(796, y, a, 26, w='bold'); s.T(1140, y, b, 26, BLU, w='bold')
    s.T(796, y0 + 600, t('La pata 1 es VSS. Cuenta desde ahí.', 'Pin 1 is VSS. Count from there.'), 24, GR)
    # mini
    y0 = 1630
    s.R(50, y0, 1400, 470, '#fff', PUR, 4)
    s.T(76, y0 + 48, t('4. MINI: solo la corriente de la fuente', '4. MINI: only the bench supply'), 29, PUR, w='bold')
    bx, by, p = 130, y0 + 110, 34
    s.R(bx - 40, by - 34, 17 * p + 46, 330, '#fbfbf8', '#999', 3, 14)
    X = lambda r: bx + (r - 1) * p
    rowy = {c: by + 10 + i * 24 for i, c in enumerate('abcde')}
    rowy.update({c: by + 166 + i * 24 for i, c in enumerate('fghij')})
    s.R(bx - 40, by + 120, 17 * p + 46, 30, '#e4e4de', r=0)
    for r in range(1, 18):
        for c, y in rowy.items(): s.D(X(r), y, 4)
    s.R(X(2) - 13, rowy['a'] - 13, 26, 122, 'none', RED, 5, 10); s.R(X(16) - 13, rowy['f'] - 13, 26, 122, 'none', BLK, 5, 10)
    s.T(X(2) + 24, by + 68, t('fila 2, a–e: +', 'row 2, a–e: +'), 25, RED, w='bold')
    s.T(X(16) - 24, by + 224, t('fila 16, f–j: –', 'row 16, f–j: –'), 25, BLK, 'end', 'bold')
    tx = 790
    s.T(tx, by, t('Fila 2 (+), 4 cables', 'Row 2 (+), 4 wires'), 27, RED, w='bold')
    s.T(tx, by + 38, t('fuente + · relé + · relé COM · servo rojo', 'supply + · relay + · relay COM · servo red'), 25)
    s.T(tx, by + 96, t('Fila 16 (–), 5 cables', 'Row 16 (–), 5 wires'), 27, BLK, w='bold')
    s.T(tx, by + 134, t('fuente – · relé – · servo marrón ·', 'supply – · relay – · servo brown ·'), 25)
    s.T(tx, by + 168, t('motor negro · GND del Mega', 'motor black · Mega GND'), 25)
    s.T(tx, by + 226, t('Por fuera del board', 'Off the board'), 27, PUR, w='bold')
    s.T(tx, by + 264, t('servo naranja → 10 · relé S → 26', 'servo orange → 10 · relay S → 26'), 25)
    s.T(tx, by + 298, t('relé NO → motor rojo', 'relay NO → motor red'), 25)
    s.T(76, y0 + 446, t('El + de la fuente no toca el 5V del Mega. Solo se unen los GND.', 'The supply + never touches the Mega 5V. Only the grounds are joined.'), 25, RED, w='bold')
    s.R(50, 2130, 1400, 160, '#eef7f0', '#9cc9ab', 3)
    s.T(76, 2180, t('Color: rojo 5V · negro GND · naranja 3.3V · morado + de la fuente · cualquier otro, señal', 'Color: red 5V · black GND · orange 3.3V · purple supply + · any other, signal'), 25)
    s.T(76, 2222, t('Cada cable de señal lleva una etiqueta en las dos puntas: el número del pin.', 'Every signal wire gets a label at both ends: the pin number.'), 25, GRN, w='bold')
    s.T(76, 2264, t('Foto de cada board al terminarlo, antes de pasar al otro.', 'Take a photo of each board when it is done, before the next one.'), 25)
    s.save(f'{out}/' + t('acomodo_2_mesa.es.png', 'layout_2_table.en.png'))


if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else '.'
    for L in ('es', 'en'):
        grande(L, o)
        chicos(L, o)
    # cuenta de cables: senales de la tabla de modulos
    sen = sum(1 for m in MOD for p in m[5] if p[2] not in ('', '+', '-'))
    cor = sum(1 for m in MOD for p in m[5] if p[2] in ('+', '-') and p[2])
    print('grande: senales', sen + 1, 'cortos', cor)
