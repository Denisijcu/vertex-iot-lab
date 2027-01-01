# Materiales, cables y montaje

Lo que hace falta tener en la mesa **antes** de conectar el primer cable, y dónde va cada pieza. English: [parts-and-assembly.en.md](parts-and-assembly.en.md).

Estado: el acomodo está diseñado, **todavía no está armado**. Los anchos de los módulos son los típicos de cada tipo, sin medir. El lector y la pantalla conservan las filas de los labs 14 y 8, que ya funcionaron.

## Herramientas

| Herramienta | Para qué | ¿Hace falta? |
| :--- | :--- | :--- |
| Multímetro con pitido de continuidad | Saber si un cable o un riel de verdad conecta | Sí |
| Pinza de corte y pinza de punta fina | Cortar patas de resistencias, meter cables sin doblarlos | Sí |
| Destornillador pequeño | Tornillos del relé | Sí |
| Fuente de 5 V con límite de corriente | Servo, relé y motor. Aquí, una TACKLIFE a 5.00 V y 1 A | Sí |
| Cinta de papel y marcador fino | Etiquetas de los cables | Sí |
| Tabla o cartón grueso, unos 30 x 40 cm | Fijar todo | Sí |
| Cinta de doble cara y amarres | Boards, mazos de cables | Sí |
| Cable USB **de datos** | El Mega y el NodeMCU. Uno que solo carga no sirve | Sí |
| Cautín y estaño | Solo para la placa impresa | Después |

## Boards

| Board | Tamaño | Uso |
| :--- | :--- | :--- |
| Grande | 63 filas, 4 rieles | 10 módulos y la bocina |
| Mediano blanco | 30 filas | Pantalla LCD |
| Mediano transparente | 30 filas | Lector RC522, **solo 3.3 V** |
| Mini | 17 filas, sin rieles | Corriente de la fuente aparte |

## Resistencias

| Valor | Cantidad | Dónde |
| :--- | :--- | :--- |
| 220 Ω | 5 | Luz RGB (3), bocina (1), luz de fondo del LCD (1) |
| 1 kΩ | 4 | Lector (3), contraste del LCD (1) |

## Inventario de cables

Para el montaje completo del Mega. No incluye el NodeMCU.

| Tipo | Cantidad | Detalle |
| :--- | :--- | :--- |
| Macho-macho, señal al Mega | 38 | Board grande 18, LCD 6, lector 4, servo y relé 2, teclado 8 |
| Macho-macho cortos, dentro de un board | 31 | Board grande 19, LCD 4, lector 3, servo y relé 5 |
| Macho-macho, corriente entre Mega, boards y fuente | 11 | Grande 4, LCD 2, lector 2, mini 1, fuente 2 |
| Macho-macho, bocina | 2 | Rojo y negro |
| **Total macho-macho** | **82** | |
| **Hembra-macho** | **6** | PIR 3, sensor de agua 3 |

Con repuestos: **100 macho-macho y 20 hembra-macho**. Para los 31 cortos son mejores los rígidos en forma de U: quedan pegados al board y no se enganchan.

Si pones un módulo lejos del board, por ejemplo el contacto en una puerta de verdad, cambia sus cables por hembra-macho.

**Colores:** rojo 5 V, negro GND, naranja 3.3 V, morado el + de la fuente aparte, cualquier otro color para las señales.

**Etiquetas:** cada cable de señal lleva el número de su pin en las dos puntas. Si se suelta, el cable mismo dice adónde vuelve.

## Dónde va cada pieza

![Board grande](img/acomodo_1_grande.es.png)

![La mesa y los boards chicos](img/acomodo_2_mesa.es.png)

Por qué así:

- **Dos filas de módulos, espalda con espalda.** Aprovecha las 63 filas por los dos lados y deja los cables delante de cada pieza.
- **Dos entradas de corriente en el board grande.** Si se afloja una, no se caen los diez módulos.
- **La matriz en el riel contrario al del micrófono.** El ruido subió cuando entró la matriz. Separar los rieles puede ayudar; hay que medirlo.
- **Un board para cada voltaje.** 3.3 V en el transparente, la fuente aparte en el mini.

## Orden de montaje

Con el USB desconectado y la fuente apagada en cada paso.

1. Pon las piezas en los boards **sin cables** y comprueba que caben. Después pega los boards y el Mega a la tabla.
2. Comprueba los rieles con el multímetro, de una punta a la otra.
3. Pon la corriente del board grande. Comprueba que no hay pitido entre + y –.
4. Pon los módulos del board grande, de uno en uno: corto +, corto –, señal. Etiqueta y foto.
5. Conecta el USB y mira el Serial Monitor. No sigas hasta que todos contesten.
6. Pantalla. Después el lector. Después el teclado. Una prueba tras cada uno.
7. Por último la fuente, el servo, el relé y el motor.
8. Amarra los mazos a la tabla, a unos 5 cm de cada board.

## Camino a la placa impresa

El orden importa: una placa copia el circuito tal como está, también sus errores.

1. **Montaje fijo**, con este acomodo.
2. **Una hora sin colgarse** (Lab 17). Es la prueba de que el circuito está listo para copiarse.
3. **Medir:** corriente total por el USB, ancho de cada módulo y el orden real de sus patas.
4. **Diseño en KiCad:** una placa de dos caras que se enchufa sobre el Mega, con un conector por pieza y las 9 resistencias soldadas. Los módulos siguen siendo los mismos y se pueden cambiar.
5. **Revisión:** imprimirla en papel a tamaño real y poner las piezas encima, antes de mandarla a fabricar.

Conectores de la primera versión: DHT11, PIR, botón, luz, puerta, agua, servo y relé (3 patas cada uno); RGB, micrófono, distancia y GY-521 (4); reloj y matriz (5); lector y teclado (8); LCD (16); bocina y fuente (2).
