import { ChangeDetectionStrategy, Component, DestroyRef, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { Textos } from './textos';
import { Vivo } from './vivo';

interface Punto { ts: number; temp_c: number | null; }

@Component({
  selector: 'app-cuarto',
  imports: [MatButtonModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="rejilla">
      <section class="lcd" [class.alerta]="pantalla().grave" [class.apagada]="!fresco()" aria-live="polite">
        <p class="mono">{{ pantalla().arriba }}</p>
        <p class="mono">{{ pantalla().abajo }}</p>
      </section>

      <section class="tarjeta sensores">
        <dl>
          @for (s of sensores(); track s.nombre) {
            <div [class.grave]="s.grave" [class.nulo]="s.nulo">
              <dt><span class="icono" aria-hidden="true">{{ s.icono }}</span>{{ s.nombre }}</dt>
              <dd>{{ s.valor }}@if (s.unidad) { <small> {{ s.unidad }}</small> }</dd>
            </div>
          }
        </dl>
        @if (vivo.estado()?.ts; as ts) { <p class="suave pie">{{ t().medido }} <span class="mono">{{ textos.hora(ts) }}</span></p> }
      </section>

      <section class="tarjeta grafica">
        <h2>{{ t().temp30 }}</h2>
        @if (curva(); as c) {
          <svg viewBox="0 0 600 150" role="img" [attr.aria-label]="t().temp30 + ': ' + c.min + ' a ' + c.max + ' °C'">
            <line x1="44" y1="20" x2="596" y2="20" /><line x1="44" y1="120" x2="596" y2="120" />
            <text x="38" y="25" text-anchor="end">{{ c.max }}°</text><text x="38" y="125" text-anchor="end">{{ c.min }}°</text>
            <text x="44" y="144">{{ c.desde }}</text><text x="596" y="144" text-anchor="end">{{ c.hasta }}</text>
            @for (p of c.tramos; track $index) { <polyline [attr.points]="p" /> }
          </svg>
        } @else { <p class="suave">{{ t().sinDatos }}</p> }
      </section>

      <section class="tarjeta acciones">
        <h2>{{ t().acciones }}</h2>
        <p class="suave">{{ t().accionesNota }}</p>
        <div class="botones">
          <button mat-stroked-button (click)="pedir('abrir_puerta')">{{ t().abrir }}</button>
          <button mat-stroked-button (click)="pedir('cerrar_puerta')">{{ t().cerrar }}</button>
          <button mat-stroked-button (click)="pedir('probar_ventilador')">{{ t().probar }}</button>
        </div>
        @if (respuesta()) { <p role="status" class="respuesta">{{ respuesta() }}</p> }
        @if (vivo.estado()?.nodos?.length) {
          <h2 class="nodos">{{ t().nodos }}</h2>
          @for (n of vivo.estado()!.nodos; track n.nodo) {
            <p class="nodo"><strong>{{ n.nodo }}</strong><span class="suave mono">{{ textos.hora(n.ts) }}</span><span class="dato" [class.callado]="callado(n.ts)">{{ callado(n.ts) ? t().nodoCallado : resumen(n.datos) }}</span></p>
          }
        }
      </section>

      <section class="tarjeta feed">
        <h2>{{ t().pasando }}</h2>
        <ol>
          @for (e of vivo.eventos(); track e.id) {
            <li [class.grave]="e.tipo === 'intruso' || (e.tipo === 'alarma' && e.valor === '1') || (e.tipo === 'inundacion' && e.valor === '1')">
              <time class="mono">{{ textos.hora(e.ts) }}</time><span>{{ e.texto }}</span>
            </li>
          } @empty { <li class="suave">{{ t().nada }}</li> }
        </ol>
      </section>
    </div>
  `,
  styles: `
    .rejilla { display: grid; gap: 1rem; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); grid-template-areas: 'lcd feed' 'sensores feed' 'grafica feed' 'acciones feed'; align-items: start; }
    .lcd { grid-area: lcd; background: var(--lcd); color: var(--lcd-luz); border-radius: 8px; padding: 1.1rem 1.4rem; border: 10px solid #14181a; }
    .lcd p { font-size: clamp(1.2rem, 3.6vw, 2.1rem); line-height: 1.35; white-space: pre; overflow: hidden; }
    .lcd.alerta { background: var(--rojo); } .lcd.apagada { background: #3a4442; color: #c3cbc8; }
    .sensores { grid-area: sensores; } .grafica { grid-area: grafica; } .acciones { grid-area: acciones; } .feed { grid-area: feed; }
    dl { margin: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(8rem, 1fr)); gap: 1.1rem 1.25rem; }
    dt { display: flex; align-items: center; gap: .4rem; color: var(--suave); font-size: .9rem; }
    dd { margin: .1rem 0 0; font-size: 1.45rem; font-weight: 600; font-variant-numeric: tabular-nums; }
    dd small { font-size: .9rem; font-weight: 400; color: var(--suave); }
    .grave dd, li.grave { color: var(--rojo); } li.grave { font-weight: 600; }
    .nulo dd { font-size: 1.05rem; color: var(--ambar); line-height: 2.1; }
    .pie { margin-top: 1rem; font-size: .85rem; }
    svg { width: 100%; height: auto; display: block; margin-top: .6rem; }
    svg line { stroke: var(--linea); } svg text { fill: var(--suave); font: 500 12px var(--mono); }
    svg polyline { fill: none; stroke: var(--lcd); stroke-width: 2.5; stroke-linejoin: round; }
    .botones { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: .9rem; }
    .respuesta { margin-top: .75rem; font-weight: 500; } .nodos { margin-top: 1.25rem; } .nodo { display: flex; flex-wrap: wrap; column-gap: .75rem; align-items: baseline; margin-top: .5rem; } .dato { flex-basis: 100%; overflow-wrap: anywhere; } .callado { color: var(--ambar); font-weight: 600; }
    ol { list-style: none; margin: .6rem 0 0; padding: 0; max-height: 44rem; overflow: auto; }
    li { display: grid; grid-template-columns: 5.2rem 1fr; gap: .75rem; padding: .5rem 0; border-top: 1px solid var(--linea); font-size: .95rem; }
    li time { color: var(--suave); font-size: .85rem; padding-top: .1rem; } li.suave { display: block; }
    @media (max-width: 900px) { .rejilla { grid-template-columns: minmax(0, 1fr); grid-template-areas: 'lcd' 'sensores' 'acciones' 'feed' 'grafica'; } ol { max-height: 22rem; } .lcd { padding: .8rem 1rem; } }
  `,
})
export class Cuarto {
  textos = inject(Textos); t = this.textos.t; vivo = inject(Vivo);
  respuesta = signal('');
  private puntos = signal<Punto[]>([]);
  fresco = computed(() => this.vivo.conectado() && !!this.vivo.estado()?.fresco);
  private l = computed(() => this.vivo.estado()?.lectura ?? null);

  constructor() {
    const traer = async () => { try { this.puntos.set(await this.vivo.pedir<Punto[]>('/api/lecturas?minutos=30')); } catch { /* se reintenta */ } };
    traer();
    const reloj = setInterval(traer, 10000);
    inject(DestroyRef).onDestroy(() => clearInterval(reloj));
  }

  pantalla = computed(() => {
    const l = this.l(), t = this.t();
    if (!l || !this.fresco()) return { arriba: t.lcdSin, abajo: '', grave: false };
    const arriba = `${l['temp_prom'] ?? '--.-'}C ${l['hum'] ?? '--'}%  ${l['mov'] ? t.mov.toUpperCase() : ''}`;
    if (Number(l['agua']) >= 100) return { arriba, abajo: t.lcdAgua, grave: true };
    if (l['alarma']) return { arriba, abajo: t.lcdAlarma, grave: true };
    return { arriba, abajo: l['vigila'] ? t.lcdVigila : t.lcdCalma, grave: false };
  });

  sensores = computed(() => {
    const l = this.l(), t = this.t();
    if (!l) return [];
    const s = (icono: string, nombre: string, crudo: unknown, valor: string, unidad = '', grave = false) =>
      ({ icono, nombre, nulo: crudo === null || crudo === undefined, valor: crudo === null || crudo === undefined ? t.noContesta : valor, unidad: crudo == null ? '' : unidad, grave });
    return [
      s('thermostat', t.temp, l['temp_c'], `${l['temp_c']}`, '°C'),
      s('water_drop', t.hum, l['hum'], `${l['hum']}`, '%'),
      s('directions_run', t.mov, l['mov'], l['mov'] ? t.si : t.no),
      s('door_front', t.puerta, l['contacto'], this.textos.de(`${l['contacto']}`), '', !!l['vigila'] && l['contacto'] === 'abierto'),
      s('lock', t.cerradura, l['puerta'], this.textos.de(`${l['puerta']}`)),
      s('shield', t.vigilancia, l['vigila'], l['vigila'] ? t.encendida : t.apagada),
      s('flood', t.agua, l['agua'], Number(l['agua']) >= 100 ? t.hayAgua : t.seco, '', Number(l['agua']) >= 100),
      s('volume_up', t.ruido, l['ruido'], Number(l['ruido']) > 200 ? `${l['ruido']}` : t.calma),
      s('light_mode', t.luz, l['luz'], this.textos.de(`${l['luz']}`)),
      { ...s('straighten', t.dist, 0, l['dist_cm'] == null ? t.sinEco : `${l['dist_cm']}`, l['dist_cm'] == null ? '' : 'cm') },
      s('mode_fan', t.ventilador, l['ventilador'], l['ventilador'] ? t.andando : t.parado),
    ];
  });

  curva = computed(() => {
    const p = this.puntos().filter(x => x.temp_c !== null) as { ts: number; temp_c: number }[];
    if (p.length < 2) return null;
    let min = Math.floor(Math.min(...p.map(x => x.temp_c)) - 0.5), max = Math.ceil(Math.max(...p.map(x => x.temp_c)) + 0.5);
    const t0 = p[0].ts, t1 = p[p.length - 1].ts, ancho = Math.max(1, t1 - t0);
    const tramos: string[] = [];
    let actual: string[] = [];
    p.forEach((x, i) => {
      // Un hueco sin datos se deja en blanco: no se une con una raya
      if (i && x.ts - p[i - 1].ts > Math.max(30, ancho / 40)) { tramos.push(actual.join(' ')); actual = []; }
      actual.push(`${(44 + ((x.ts - t0) / ancho) * 552).toFixed(1)},${(120 - ((x.temp_c - min) / (max - min)) * 100).toFixed(1)}`);
    });
    tramos.push(actual.join(' '));
    return { min, max, tramos, desde: this.textos.hora(t0), hasta: this.textos.hora(t1) };
  });

  /** El nodo manda cada 5 segundos. Si lleva 20 callado, su ultimo dato ya no vale como actual */
  callado(ts: number) { return (this.vivo.estado()?.ahora ?? ts) - ts > 20; }
  resumen(d: Record<string, unknown>) {
    const t = this.t(), dato = (v: unknown, unidad: string) => v == null ? t.sinSensor : `${v} ${unidad}`, rssi = Number(d['rssi']);
    return [`${t.temp}: ${dato(d['temp_c'], '°C')}`, `${t.hum}: ${dato(d['hum'], '%')}`, `${t.mov}: ${d['mov'] ? t.si : t.no}`,
      `${t.senal}: ${rssi >= -67 ? t.senalBuena : t.senalFloja} (${rssi} dBm)`].join(' · ');
  }

  async pedir(accion: string) {
    this.respuesta.set('');
    try {
      const a = await this.vivo.pedir<{ decision: string; regla: string }>('/api/acciones', { accion, motivo: '', quien: 'panel' });
      this.respuesta.set(`${this.textos.de('d_' + a.decision)}. ${this.textos.de('r_' + a.regla)}.`);
    } catch (e) { this.respuesta.set((e as Error).message); }
  }
}
