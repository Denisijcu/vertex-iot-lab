import { Injectable, computed, effect, inject, signal } from '@angular/core';
import { Textos } from './textos';

export interface Lectura { [k: string]: string | number | null; }
export interface Estado { ahora: number; ts: number | null; fresco: boolean; lectura: Lectura | null; puente: string | null; hay_clave_operador: boolean; nodos: { nodo: string; ts: number; datos: Lectura }[]; }
export interface Evento { id: number; ts: number; tipo: string; valor: string | null; texto: string; }
export interface Accion { id: string; ts: number; quien: string; accion: string; motivo: string; decision: string; regla: string; }
export interface Informe {
  informe: string; autor: string; aviso: string | null;
  reconstruccion: { linea: { cita: string; hora: string; que: string; grave: boolean }[]; eventos_total: number };
}

@Injectable({ providedIn: 'root' })
export class Vivo {
  private textos = inject(Textos);
  readonly conectado = signal(false);
  readonly estado = signal<Estado | null>(null);
  readonly eventos = signal<Evento[]>([]);
  readonly acciones = signal<Accion[]>([]);
  readonly pendiente = computed(() => this.acciones().find(a => a.decision === 'pendiente') ?? null);
  /** Diferencia entre el reloj del servidor y el del navegador, para contar vencimientos. */
  readonly desfase = signal(0);
  private fuente?: EventSource;

  constructor() {
    effect(() => this.conectar(this.textos.idioma()));
  }

  private conectar(idioma: string) {
    this.fuente?.close();
    const f = (this.fuente = new EventSource(`/api/vivo?idioma=${idioma}`));
    f.onopen = async () => {
      this.conectado.set(true);
      // Al reconectar se pide todo otra vez: pudo pasar algo mientras no había conexión
      try { this.eventos.set(await this.pedir<Evento[]>(`/api/eventos?limite=60&idioma=${idioma}`)); } catch { /* llegará por el flujo */ }
    };
    f.onerror = () => this.conectado.set(false);
    f.addEventListener('estado', e => {
      const d: Estado = JSON.parse((e as MessageEvent).data);
      this.estado.set(d);
      this.desfase.set(d.ahora - Date.now() / 1000);
    });
    f.addEventListener('acciones', e => this.acciones.set(JSON.parse((e as MessageEvent).data)));
    f.addEventListener('eventos', e => {
      const nuevos: Evento[] = JSON.parse((e as MessageEvent).data);
      this.eventos.update(v => {
        const vistos = new Set(v.map(x => x.id));
        return [...nuevos.filter(x => !vistos.has(x.id)).reverse(), ...v].slice(0, 60);
      });
    });
  }

  async pedir<T>(ruta: string, cuerpo?: unknown): Promise<T> {
    let r: Response;
    try {
      r = await fetch(ruta, cuerpo === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Guardian': '1' }, body: JSON.stringify(cuerpo) });
    } catch { throw new Error(this.textos.t().sinServidor); }
    if (!r.ok) {
      const d = await r.json().catch(() => null);
      throw new Error(typeof d?.detail === 'string' ? this.textos.de(d.detail) : `Error ${r.status}`);
    }
    return r.json();
  }
}
