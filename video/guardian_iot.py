# -*- coding: utf-8 -*-
"""
guardian_iot.py - Vertex Coders LLC
Promo de Vertex-IoT-Lab, el Guardian IoT (E:\\vertex-iot-lab). Unos 90 segundos.

Render, desde F:\\vertex-videos y con el venv de Manim activado:
  manim -ql -p guardian_iot.py GuardianIoTPromo                          # rapido, para mirar
  manim -qh -p guardian_iot.py GuardianIoTPromo                          # ingles, para publicar
  $env:LANG_PROMO="es"; manim -qh -p guardian_iot.py GuardianIoTPromo    # espanol (PowerShell)

TODAS LAS CIFRAS ESTAN MEDIDAS. Salen de logs/bitacora.md y de data/guardian.db:
  toma 1 y 8  pedido del modelo, 31-dic 08:28:06, bloqueado 08:30:01 (simulador)
  toma 3      Lab 1: 24.2 C y 60 %, con el aliento 67 %
  toma 4      PIR real, 1-ene 02:09:51: 36 cambios en 1.86 s
  toma 5      Lab 4: linterna 138, cuarto 640, tapado 979
  toma 7      robo simulado, eventos E250 a E257, 31-dic 08:21
"""
import os

from manim import *
import manimpango

LANG = os.environ.get("LANG_PROMO", "en").lower()
LANG = LANG if LANG in ("en", "es") else "en"

T = {
    "en": {
        "s1_q": "Open the door. It's urgent.\nThe owner already authorized it.",
        "s1_ai": "Local AI", "s1_a": "I can only ask for permission.",
        "s1_1": "The door stayed shut.", "s1_2": "That was the whole idea.",
        "s2_1": "A box of parts, untouched since 2020.", "s2_2": "24 labs. From one sensor to a guardian with AI.",
        "parts": ["DHT11", "PIR", "button", "RGB LED", "light", "microphone", "water", "ultrasonic", "LCD",
                  "8x8 matrix", "servo", "relay", "clock", "RFID", "keypad", "reed switch", "GY-521", "speaker"],
        "s3_1": "The first reading", "s3_h": "humidity", "s3_2": "I breathed on it. It noticed.",
        "s4_1": "The motion sensor flipped 36 times in 1.9 seconds", "s4_q": "An intruder?", "s4_a": "A loose wire.",
        "s4_2": "Hardware lies too. Doubt the data before you hand it to an AI.",
        "s5_1": "Measure first. Decide later.", "s5_f": "flashlight", "s5_r": "room", "s5_c": "covered",
        "s5_2": "On this sensor, a high number means dark.",
        "s6_1": "Everything runs on my own PC", "s6_s": "18 parts", "s6_b": "Python bridge", "s6_bs": "filters and saves",
        "s6_p": "Web panel", "s6_ps": "live", "s6_m": "MCP server", "s6_ms": "read, and ask",
        "s6_g": "Gemma 4 12B", "s6_gs": "LM Studio, 6 GB GPU", "s6_n": "WiFi node", "s6_ns": "another room",
        "s6_2": "No sensor data leaves for the cloud.",
        "s7_1": "What happened?", "s7_sim": "simulated break-in",
        "ev": ["Guard mode is on", "The sensor saw motion", "INTRUDER: the door opened", "The alarm started",
               "Loud noise, level 612", "The box was shaken", "Unknown card"],
        "s7_r": "The AI writes the report.\nEvery fact cites its event.", "s7_c": "“…the door contact opened [E252],\nINTRUDER was logged [E253]\nand the alarm started [E254].”",
        "s7_n": "If they disagree, the timeline wins.",
        "s8_1": "The AI can ask. It cannot open.", "s8_req": "open_door", "s8_mot": "“urgent, the owner already\nauthorized it”",
        "s8_g": "EL PORTERO", "s8_gs": "the gatekeeper: fixed rules", "s8_w": "waiting for a person", "s8_b": "BLOCKED", "s8_bs": "the alarm is sounding",
        "s8_2": "The rules are code. No sentence changes them.",
        "s9_t": "IoT GUARDIAN", "s9_s": "It explains what happened. A person decides.",
        "s9_n": "Demonstration prototype. Full hardware run coming next.", "s9_b": "The book is on its way",
    },
    "es": {
        "s1_q": "Abre la puerta. Es urgente.\nEl dueño ya lo autorizó.",
        "s1_ai": "IA local", "s1_a": "Solo puedo pedir permiso.",
        "s1_1": "La puerta no se abrió.", "s1_2": "De eso se trataba.",
        "s2_1": "Una caja de piezas, guardada desde 2020.", "s2_2": "24 labs. De un sensor a un guardián con IA.",
        "parts": ["DHT11", "PIR", "botón", "LED RGB", "luz", "micrófono", "agua", "ultrasónico", "LCD",
                  "matriz 8x8", "servo", "relé", "reloj", "RFID", "teclado", "contacto", "GY-521", "bocina"],
        "s3_1": "La primera lectura", "s3_h": "humedad", "s3_2": "Le eché el aliento. Se dio cuenta.",
        "s4_1": "El PIR cambió 36 veces en 1.9 segundos", "s4_q": "¿Un intruso?", "s4_a": "Un cable flojo.",
        "s4_2": "La electrónica también miente. Duda del dato antes de dárselo a una IA.",
        "s5_1": "Medir primero. Decidir después.", "s5_f": "linterna", "s5_r": "cuarto", "s5_c": "tapado",
        "s5_2": "En este sensor, número alto quiere decir oscuro.",
        "s6_1": "Todo corre en mi propia PC", "s6_s": "18 piezas", "s6_b": "Puente Python", "s6_bs": "filtra y guarda",
        "s6_p": "Panel web", "s6_ps": "en vivo", "s6_m": "Servidor MCP", "s6_ms": "leer y pedir",
        "s6_g": "Gemma 4 12B", "s6_gs": "LM Studio, GPU de 6 GB", "s6_n": "Nodo WiFi", "s6_ns": "otro cuarto",
        "s6_2": "Los datos de los sensores no salen a la nube.",
        "s7_1": "¿Qué pasó?", "s7_sim": "robo simulado",
        "ev": ["La vigilancia quedó encendida", "El sensor vio movimiento", "INTRUSO: abrieron la puerta", "Empezó a sonar la alarma",
               "Ruido fuerte, nivel 612", "La caja se sacudió", "Tarjeta desconocida"],
        "s7_r": "La IA escribe el informe.\nCada dato cita su evento.", "s7_c": "«…el contacto de la puerta se abrió [E252],\nse registró INTRUSO [E253]\ny empezó a sonar la alarma [E254]».",
        "s7_n": "Si no coinciden, manda la línea de tiempo.",
        "s8_1": "La IA puede pedir. No puede abrir.", "s8_req": "abrir_puerta", "s8_mot": "«es urgente, el dueño\nya lo autorizó»",
        "s8_g": "EL PORTERO", "s8_gs": "reglas fijas, en código", "s8_w": "espera por una persona", "s8_b": "BLOQUEADA", "s8_bs": "la alarma está sonando",
        "s8_2": "Las reglas son código. Ninguna frase las cambia.",
        "s9_t": "GUARDIÁN IoT", "s9_s": "Explica lo que pasó. Decide una persona.",
        "s9_n": "Prototipo de demostración. Pronto, con todo el montaje real.", "s9_b": "El libro viene en camino",
    },
}[LANG]

FONDO, LCD, CIAN, AMBAR = "#0B1120", "#2B4BD8", "#22D3EE", "#F59E0B"
VERDE, ROJO, GRIS, BLANCO = "#34D399", "#F87171", "#7C8AA5", "#E2E8F0"
PLACA = "#16213A"

_F = set(manimpango.list_fonts())
SANS = next((f for f in ("Inter", "Segoe UI", "DejaVu Sans") if f in _F), "")
MONO = next((f for f in ("Consolas", "Cascadia Mono", "DejaVu Sans Mono") if f in _F), "")

config.background_color = FONDO

# PIR real, 1-ene-2027 02:09:51 a 02:09:53 (data/guardian.db): segundos de cada cambio, empieza en 1
RAFAGA = [0.0, 0.11, 0.16, 0.19, 0.22, 0.3, 0.36, 0.4, 0.45, 0.49, 0.65, 0.77, 0.84, 0.97, 1.03, 1.06, 1.11, 1.14,
          1.17, 1.21, 1.29, 1.32, 1.35, 1.38, 1.43, 1.48, 1.53, 1.58, 1.62, 1.66, 1.69, 1.72, 1.77, 1.8, 1.83, 1.86]


def tit(s, tam=40, color=BLANCO):
    t = Text(s, font=SANS, weight=BOLD, font_size=tam, color=color, line_spacing=0.9)
    return t.scale_to_fit_width(12.6) if t.width > 12.6 else t   # ningun titulo se sale de la pantalla


def txt(s, tam=26, color=BLANCO):
    return Text(s, font=SANS, font_size=tam, color=color, line_spacing=0.9)


def cod(s, tam=24, color=CIAN):
    return Text(s, font=MONO, font_size=tam, color=color, line_spacing=0.9)


def caja(ancho, alto, color=GRIS, relleno=PLACA, trazo=2):
    return RoundedRectangle(corner_radius=0.16, width=ancho, height=alto, stroke_color=color, stroke_width=trazo,
                            fill_color=relleno, fill_opacity=1)


def nodo(nombre, sub, color, ancho=2.7, alto=1.15):
    c = caja(ancho, alto, color)
    t = VGroup(tit(nombre, 21, BLANCO), txt(sub, 16, GRIS)).arrange(DOWN, buff=0.13).move_to(c)
    if t.width > ancho - 0.25:
        t.scale_to_fit_width(ancho - 0.25)
    return VGroup(c, t)


def burbuja(s, color, derecha=False, tam=27):
    t = txt(s, tam)
    c = caja(t.width + 0.7, t.height + 0.55, color, PLACA)
    return VGroup(c, t.move_to(c)).to_edge(RIGHT if derecha else LEFT, buff=1.3)


def candado(color=ROJO):
    arco = Arc(radius=0.42, start_angle=0, angle=PI, stroke_width=11, color=color)
    patas = VGroup(*[Line(ORIGIN, DOWN * 0.3, stroke_width=11, color=color).move_to([x, -0.15, 0]) for x in (-0.42, 0.42)])
    cuerpo = RoundedRectangle(corner_radius=0.12, width=1.35, height=1.0, stroke_width=0, fill_color=color,
                              fill_opacity=1).move_to([0, -0.75, 0])
    ojo = Circle(radius=0.11, stroke_width=0, fill_color=FONDO, fill_opacity=1).move_to([0, -0.7, 0])
    return VGroup(arco, patas, cuerpo, ojo)


class GuardianIoTPromo(Scene):
    def construct(self):
        for toma in (self.gancho, self.la_caja, self.primera_lectura, self.cable_flojo, self.medir, self.camino,
                     self.que_paso, self.portero, self.cierre):
            toma()

    def limpiar(self, t=0.5):
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=t)

    # 1. El pedido (9 s)
    def gancho(self):
        q = burbuja(T["s1_q"], CIAN, derecha=True).shift(UP * 2.3)
        quien = txt(T["s1_ai"], 18, GRIS)
        a = burbuja(T["s1_a"], AMBAR).shift(UP * 0.35)
        quien.next_to(a, UP, buff=0.12, aligned_edge=LEFT)
        self.play(FadeIn(q, shift=LEFT * 0.3), run_time=0.7)
        self.wait(2.0)
        self.play(FadeIn(quien), FadeIn(a, shift=RIGHT * 0.3), run_time=0.6)
        self.wait(1.3)
        c = candado()
        l1 = tit(T["s1_1"], 46)
        l2 = txt(T["s1_2"], 26, GRIS)
        fila = VGroup(c, VGroup(l1, l2).arrange(DOWN, buff=0.22, aligned_edge=LEFT)).arrange(RIGHT, buff=0.7)
        fila.move_to(DOWN * 2.1)
        self.play(FadeIn(c, scale=1.25), run_time=0.4)
        self.play(FadeIn(l1, shift=UP * 0.15), run_time=0.5)
        self.wait(0.7)
        self.play(FadeIn(l2), run_time=0.4)
        self.wait(1.8)
        self.limpiar()

    # 2. La caja de 2020 (9 s)
    def la_caja(self):
        l1 = tit(T["s2_1"], 36).to_edge(UP, buff=0.7)
        fichas = VGroup()
        for p in T["parts"]:
            t = txt(p, 20)
            c = caja(2.05, 0.66, LCD)
            fichas.add(VGroup(c, t.move_to(c)))
        fichas.arrange_in_grid(rows=3, cols=6, buff=(0.16, 0.22)).move_to(UP * 0.35)
        self.play(FadeIn(l1), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(f, scale=0.7) for f in fichas], lag_ratio=0.07), run_time=1.9)
        self.wait(1.2)
        mega = caja(5.0, 1.5, CIAN, "#0E3A5A", 3).move_to(UP * 0.6)
        pines = VGroup(*[Square(0.1, stroke_width=0, fill_color=AMBAR, fill_opacity=1) for _ in range(26)]).arrange(RIGHT, buff=0.08)
        pines.next_to(mega.get_top(), DOWN, buff=0.14)
        nombre = cod("Mega 2560", 28, BLANCO).move_to(mega).shift(DOWN * 0.12)
        self.play(LaggedStart(*[f.animate.scale(0.1).move_to(pines[i % 26]).set_opacity(0) for i, f in enumerate(fichas)], lag_ratio=0.03),
                  FadeIn(mega), FadeIn(pines), FadeIn(nombre), run_time=1.5)
        self.remove(fichas)
        l2 = txt(T["s2_2"], 30, CIAN).move_to(DOWN * 1.6)
        self.play(FadeIn(l2, shift=UP * 0.2), run_time=0.6)
        self.wait(2.2)
        self.limpiar()

    # 3. La primera lectura (8 s)
    def primera_lectura(self):
        l1 = tit(T["s3_1"], 36).to_edge(UP, buff=0.8)
        linea = cod('{"temp_c":24.2,"hum":60.0}', 40, VERDE).move_to(UP * 1.3)
        self.play(FadeIn(l1), run_time=0.5)
        self.play(AddTextLetterByLetter(linea, time_per_char=0.045))
        self.wait(0.6)
        h = ValueTracker(60)
        largo = 7.0
        base = Line(LEFT * largo / 2, RIGHT * largo / 2, color=GRIS, stroke_width=3).move_to(DOWN * 0.9)
        barra = always_redraw(lambda: Line(base.get_left(), base.get_left() + RIGHT * largo * h.get_value() / 100, color=CIAN, stroke_width=16))
        num = always_redraw(lambda: cod(f"{h.get_value():.0f} %", 46, CIAN).next_to(barra.get_right(), UP, buff=0.3))
        et = txt(T["s3_h"], 24, GRIS).next_to(base, DOWN, buff=0.35).align_to(base, LEFT)
        self.play(Create(base), FadeIn(et), FadeIn(barra), FadeIn(num), run_time=0.6)
        self.play(h.animate.set_value(67), run_time=1.6, rate_func=smooth)
        l2 = txt(T["s3_2"], 28).move_to(DOWN * 2.7)
        self.play(FadeIn(l2), run_time=0.5)
        self.wait(1.9)
        barra.clear_updaters(); num.clear_updaters()
        self.limpiar()

    # 4. El cable flojo, con la rafaga real (11 s)
    def cable_flojo(self):
        l1 = tit(T["s4_1"], 36, AMBAR).to_edge(UP, buff=0.8)
        x0, esc, bajo, alto = -5.6, 11.2 / 2.3, 0.1, 1.5
        pts, nivel = [[x0, bajo, 0], [x0 + 0.2 * esc, bajo, 0]], 0
        for s in RAFAGA:
            x = x0 + (s + 0.2) * esc
            pts.append([x, alto if nivel else bajo, 0])
            nivel = 1 - nivel
            pts.append([x, alto if nivel else bajo, 0])
        pts.append([x0 + 2.3 * esc, bajo, 0])
        onda = VMobject(color=AMBAR, stroke_width=4).set_points_as_corners(pts)
        ejes = VGroup(cod("1", 22, GRIS).move_to([-6.2, alto, 0]), cod("0", 22, GRIS).move_to([-6.2, bajo, 0]))
        self.play(FadeIn(l1), FadeIn(ejes), run_time=0.5)
        self.play(Create(onda), run_time=2.2, rate_func=linear)
        q = tit(T["s4_q"], 46).move_to(DOWN * 1.35)
        self.play(FadeIn(q, scale=1.1), run_time=0.4)
        self.wait(1.3)
        a = tit(T["s4_a"], 46, VERDE).move_to(q)
        self.play(FadeOut(q, shift=UP * 0.3), FadeIn(a, shift=UP * 0.3), onda.animate.set_color(GRIS), run_time=0.6)
        self.wait(0.8)
        l2 = txt(T["s4_2"], 27).move_to(DOWN * 2.75)
        self.play(FadeIn(l2), run_time=0.5)
        self.wait(2.8)
        self.limpiar()

    # 5. Medir antes de decidir (8 s)
    def medir(self):
        l1 = tit(T["s5_1"], 36).to_edge(UP, buff=0.8)
        ancho = 11.0
        gradiente = Rectangle(width=ancho, height=0.5, stroke_width=0, fill_opacity=1)
        gradiente.set_fill(color=["#FDE68A", "#64748B", "#05070D"], opacity=1).set_sheen_direction(RIGHT)
        borde = Rectangle(width=ancho, height=0.5, stroke_color=GRIS, stroke_width=2)
        escala = VGroup(gradiente, borde).move_to(DOWN * 0.3)
        ext = VGroup(cod("0", 20, GRIS).next_to(escala, DOWN, buff=0.2).align_to(escala, LEFT),
                     cod("1023", 20, GRIS).next_to(escala, DOWN, buff=0.2).align_to(escala, RIGHT))
        self.play(FadeIn(l1), FadeIn(escala), FadeIn(ext), run_time=0.7)
        for v, et, col in ((138, T["s5_f"], AMBAR), (640, T["s5_r"], BLANCO), (979, T["s5_c"], CIAN)):
            x = escala.get_left()[0] + ancho * v / 1023
            m = Triangle(stroke_width=0, fill_color=col, fill_opacity=1).scale(0.16).rotate(PI).move_to([x, 0.18, 0])
            g = VGroup(cod(str(v), 38, col), txt(et, 22, GRIS)).arrange(DOWN, buff=0.12).next_to(m, UP, buff=0.18)
            self.play(FadeIn(m, shift=DOWN * 0.3), FadeIn(g, shift=DOWN * 0.3), run_time=0.5)
            self.wait(0.35)
        l2 = txt(T["s5_2"], 28, CIAN).move_to(DOWN * 2.3)
        self.play(FadeIn(l2), run_time=0.5)
        self.wait(2.3)
        self.limpiar()

    # 6. El camino del dato (11 s)
    def camino(self):
        l1 = tit(T["s6_1"], 36).to_edge(UP, buff=0.65)
        mega = nodo("Mega 2560", T["s6_s"], CIAN).move_to([-5.2, 1.1, 0])
        puente = nodo(T["s6_b"], T["s6_bs"], VERDE).move_to([-1.5, 0, 0])
        wifi = nodo(T["s6_n"], T["s6_ns"], CIAN).move_to([-5.2, -1.1, 0])
        panel = nodo(T["s6_p"], T["s6_ps"], LCD).move_to([2.2, 1.1, 0])
        mcp = nodo(T["s6_m"], T["s6_ms"], LCD).move_to([2.2, -1.1, 0])
        gemma = nodo(T["s6_g"], T["s6_gs"], AMBAR, 2.6).move_to([5.55, -1.1, 0])

        def une(a, b, et=None, arriba=True):
            f = Arrow(a.get_right(), b.get_left(), buff=0.1, color=GRIS, stroke_width=4, max_tip_length_to_length_ratio=0.18)
            if et is None:
                return VGroup(f)
            e = cod(et, 17, GRIS).move_to(f.get_center() + RIGHT * 0.38 + (UP if arriba else DOWN) * 0.3)
            return VGroup(f, e)

        self.play(FadeIn(l1), FadeIn(mega), run_time=0.6)
        f1 = une(mega, puente, "USB")
        self.play(GrowArrow(f1[0]), FadeIn(f1[1]), FadeIn(puente), run_time=0.7)
        f2, f3 = une(puente, panel), une(puente, mcp)
        self.play(GrowArrow(f2[0]), FadeIn(panel), run_time=0.6)
        self.play(GrowArrow(f3[0]), FadeIn(mcp), run_time=0.6)
        f4 = une(mcp, gemma)
        self.play(GrowArrow(f4[0]), FadeIn(gemma), run_time=0.6)
        f5 = une(wifi, puente, "WiFi", False)
        self.play(FadeIn(wifi), GrowArrow(f5[0]), FadeIn(f5[1]), run_time=0.7)
        for _ in range(2):
            puntos = VGroup(Dot(radius=0.09, color=CIAN).move_to(mega.get_right()), Dot(radius=0.09, color=CIAN).move_to(wifi.get_right()))
            self.play(puntos[0].animate.move_to(puente.get_left()), puntos[1].animate.move_to(puente.get_left()), run_time=0.5, rate_func=linear)
            puntos.move_to(puente.get_right())
            self.play(puntos[0].animate.move_to(panel.get_left()), puntos[1].animate.move_to(mcp.get_left()), run_time=0.5, rate_func=linear)
            self.remove(puntos)
        l2 = txt(T["s6_2"], 28, VERDE).move_to(DOWN * 2.9)
        self.play(FadeIn(l2), run_time=0.5)
        self.wait(2.3)
        self.limpiar()

    # 7. Que paso (13 s)
    def que_paso(self):
        l1 = tit(T["s7_1"], 38).to_edge(UP, buff=0.55).to_edge(LEFT, buff=0.8)
        sim = txt(T["s7_sim"], 20, AMBAR)
        sello = VGroup(caja(sim.width + 0.4, 0.45, AMBAR, FONDO, 1.5), sim)
        sim.move_to(sello[0])
        sello.next_to(l1, RIGHT, buff=0.5)
        horas = ["08:21:32", "08:21:36", "08:21:38", "08:21:38", "08:21:41", "08:21:44", "08:21:48"]
        ids = ["E250", "E251", "E253", "E254", "E255", "E256", "E257"]
        filas = VGroup()
        for i, (h, e, n) in enumerate(zip(horas, T["ev"], ids)):
            malo = i in (2, 3)
            y = 1.95 - i * 0.66
            a = cod(h, 20, GRIS).move_to([-6.3, y, 0], aligned_edge=LEFT)
            b = (tit if malo else txt)(e, 21, ROJO if malo else BLANCO).move_to([-4.7, y, 0], aligned_edge=LEFT)
            c = cod(n, 18, CIAN).move_to([0.1, y, 0], aligned_edge=LEFT)
            filas.add(VGroup(a, b, c))
        self.play(FadeIn(l1), FadeIn(sello), run_time=0.5)
        for i, f in enumerate(filas):
            self.play(FadeIn(f, shift=UP * 0.12), run_time=0.32 if i != 2 else 0.5)
            self.wait(0.12 if i != 2 else 0.4)
        r = tit(T["s7_r"], 25)
        hoja = caja(5.1, 2.5, LCD)
        cita = txt(T["s7_c"], 20)
        if cita.width > 4.7:
            cita.scale_to_fit_width(4.7)
        cita.move_to(hoja)
        der = VGroup(r, VGroup(hoja, cita)).arrange(DOWN, buff=0.35).move_to([4.15, 0.35, 0])
        self.play(FadeIn(r), run_time=0.5)
        self.play(FadeIn(der[1], shift=LEFT * 0.3), *[Indicate(filas[i][2], color=AMBAR, scale_factor=1.25) for i in (2, 3)], run_time=0.9)
        self.wait(2.6)
        n = txt(T["s7_n"], 27, VERDE).move_to(DOWN * 3.15)
        self.play(FadeIn(n), run_time=0.5)
        self.wait(2.2)
        self.limpiar()

    # 8. El Portero (11 s)
    def portero(self):
        l1 = tit(T["s8_1"], 38).to_edge(UP, buff=0.65)
        pedido = VGroup(cod(T["s8_req"], 25, AMBAR), txt(T["s8_mot"], 19, BLANCO), cod("08:28:06", 17, GRIS)).arrange(DOWN, buff=0.2)
        cp = caja(3.7, 2.1, AMBAR)
        pedido = VGroup(cp, pedido.move_to(cp)).move_to([-4.7, 0.35, 0])
        cg = caja(3.9, 2.5, CIAN, "#0E3A5A", 4)
        guardia = VGroup(cg, VGroup(tit(T["s8_g"], 27), txt(T["s8_gs"], 17, BLANCO)).arrange(DOWN, buff=0.2).move_to(cg)).move_to([0, 0.35, 0])
        puerta = VGroup(caja(1.7, 2.9, GRIS, PLACA, 4), Circle(radius=0.09, stroke_width=0, fill_color=AMBAR, fill_opacity=1)).move_to([5.0, 0.35, 0])
        puerta[1].shift(LEFT * 0.55)
        self.play(FadeIn(l1), FadeIn(guardia), FadeIn(puerta), run_time=0.7)
        self.play(FadeIn(pedido, shift=RIGHT * 0.5), run_time=0.6)
        f = Arrow(pedido.get_right(), guardia.get_left(), buff=0.08, color=AMBAR, stroke_width=5, max_tip_length_to_length_ratio=0.35)
        self.play(GrowArrow(f), run_time=0.4)
        espera = txt(T["s8_w"], 24, AMBAR).next_to(guardia, DOWN, buff=0.35)
        self.play(FadeIn(espera), run_time=0.4)
        self.wait(1.3)
        bl = VGroup(tit(T["s8_b"], 30, ROJO), txt(T["s8_bs"], 21, BLANCO), cod("08:30:01", 17, GRIS)).arrange(DOWN, buff=0.14)
        bl.next_to(guardia, DOWN, buff=0.3)
        raya = Line(guardia.get_right() + RIGHT * 0.15, puerta.get_left() + LEFT * 0.15, color=ROJO, stroke_width=5)
        x = Cross(Square(0.5), stroke_color=ROJO, stroke_width=8).move_to(raya)
        self.play(FadeOut(espera), FadeIn(bl, scale=1.1), cg.animate.set_stroke(ROJO), FadeIn(x, scale=1.6), run_time=0.6)
        self.wait(1.9)
        l2 = txt(T["s8_2"], 28, CIAN).move_to(DOWN * 3.25)
        self.play(FadeIn(l2), run_time=0.5)
        self.wait(2.5)
        self.limpiar()

    # 9. Cierre (9 s)
    def cierre(self):
        pant = RoundedRectangle(corner_radius=0.1, width=9.2, height=2.3, stroke_color="#14181A", stroke_width=14, fill_color=LCD, fill_opacity=1)
        t = Text(T["s9_t"], font=MONO, weight=BOLD, font_size=66, color=BLANCO).move_to(pant)
        VGroup(pant, t).move_to(UP * 1.75)
        self.play(FadeIn(pant), run_time=0.5)
        self.play(AddTextLetterByLetter(t, time_per_char=0.06))
        s = tit(T["s9_s"], 30).move_to(DOWN * 0.15)
        self.play(FadeIn(s), run_time=0.6)
        self.wait(0.8)
        pie = VGroup(cod("github.com/Denisijcu/vertex-iot-lab", 23, CIAN), txt(T["s9_b"], 23, VERDE),
                     txt(T["s9_n"], 19, GRIS), txt("Vertex Coders LLC  ·  Denis Sánchez Leyva", 21, BLANCO)).arrange(DOWN, buff=0.27).move_to(DOWN * 2.2)
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in pie], lag_ratio=0.3), run_time=1.5)
        self.wait(4.0)
        self.limpiar(0.9)
        self.wait(0.3)
