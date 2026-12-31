import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatButtonToggleModule } from '@angular/material/button-toggle';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { Textos } from './textos';
import { Informe, Vivo } from './vivo';

@Component({
  selector: 'app-investigar',
  imports: [MatButtonModule, MatButtonToggleModule, MatProgressBarModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <section class="tarjeta">
      <h1>{{ t().invTitulo }}</h1>
      <p class="suave">{{ t().invNota }}</p>
      <div class="rango">
        <mat-button-toggle-group [value]="minutos()" (change)="minutos.set($event.value)" [attr.aria-label]="t().ultimos">
          <mat-button-toggle [value]="30">30 {{ t().minutos }}</mat-button-toggle>
          <mat-button-toggle [value]="60">{{ t().hora1 }}</mat-button-toggle>
          <mat-button-toggle [value]="480">{{ t().horas8 }}</mat-button-toggle>
          <mat-button-toggle [value]="1440">{{ t().horas24 }}</mat-button-toggle>
        </mat-button-toggle-group>
        <button mat-flat-button [disabled]="ocupado()" (click)="explicar()">{{ t().explicar }}</button>
      </div>
      @if (ocupado()) { <p role="status" class="espera">{{ t().pensando }}</p><mat-progress-bar mode="indeterminate" /> }
      @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
    </section>
    @if (r(); as r) {
      <div class="dos">
        <section class="tarjeta">
          <h2>{{ t().informe }}</h2>
          @if (r.aviso) { <p class="aviso">{{ r.aviso }}</p> }
          <div class="informe">
            @for (linea of lineas(); track $index) {
              <p>@for (p of linea; track $index) { @if (p.cita) { <a [href]="'#'" (click)="ir($event, p.texto)">{{ p.texto }}</a> } @else if (p.fuerte) { <strong>{{ p.texto }}</strong> } @else { {{ p.texto }} } }</p>
            }
          </div>
          <p class="suave firma">{{ t().escrito }} {{ r.autor === 'codigo' ? t().codigo : r.autor }}.</p>
        </section>
        <section class="tarjeta">
          <h2>{{ t().linea }}</h2>
          <ol>
            @for (x of r.reconstruccion.linea; track x.cita) {
              <li [id]="x.cita" [class.grave]="x.grave" [class.marcado]="marcado() === x.cita">
                <time class="mono">{{ x.hora.slice(11) }}</time><span>{{ x.que }}</span><span class="mono cita">{{ x.cita }}</span>
              </li>
            } @empty { <li class="suave vacio">{{ t().sinEventos }}</li> }
          </ol>
        </section>
      </div>
    }
  `,
  styles: `
    h1 { font-size: 1.3rem; font-weight: 600; }
    .rango { display: flex; gap: 1rem; flex-wrap: wrap; align-items: center; margin-top: 1rem; } .espera { margin: 1rem 0 .4rem; } .error { color: var(--rojo); margin-top: 1rem; }
    .dos { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; margin-top: 1rem; align-items: start; }
    .informe { margin-top: .75rem; overflow-wrap: anywhere; } .informe p { margin-bottom: .6rem; max-width: 65ch; }
    .informe a { font: 500 .85em var(--mono); color: var(--lcd); }
    .aviso { background: #fff4e0; border-radius: 6px; padding: .6rem .8rem; margin-top: .75rem; font-size: .92rem; } .firma { font-size: .9rem; margin-top: 1rem; }
    ol { list-style: none; margin: .6rem 0 0; padding: 0; max-height: 40rem; overflow: auto; }
    li { display: grid; grid-template-columns: 5rem 1fr auto; gap: .75rem; padding: .45rem .4rem; border-top: 1px solid var(--linea); font-size: .95rem; }
    li time, .cita { color: var(--suave); font-size: .85rem; } li.grave span:not(.cita) { color: var(--rojo); font-weight: 600; } li.marcado { background: #e4ebff; } .vacio { display: block; }
    @media (max-width: 900px) { .dos { grid-template-columns: minmax(0, 1fr); } }
  `,
})
export class Investigar {
  textos = inject(Textos); t = this.textos.t; private vivo = inject(Vivo);
  minutos = signal(30); ocupado = signal(false); error = signal(''); r = signal<Informe | null>(null); marcado = signal('');

  /** El texto del modelo se pinta como texto, nunca como HTML. Solo se reconocen **negritas** y citas. */
  lineas = computed(() => (this.r()?.informe ?? '').split('\n').filter(l => l.trim()).map(l =>
    l.replace(/^#+\s*(.*)$/, '**$1**').split(/(\*\*[^*]+\*\*|E\d+)/).filter(Boolean).map(p => ({
      cita: /^E\d+$/.test(p), fuerte: p.startsWith('**') && p.length > 4, texto: p.startsWith('**') ? p.replaceAll('**', '') : p,
    }))));

  async explicar() {
    this.ocupado.set(true); this.error.set(''); this.r.set(null);
    const hasta = Date.now() / 1000 + this.vivo.desfase();
    try { this.r.set(await this.vivo.pedir<Informe>('/api/investigar', { desde: hasta - this.minutos() * 60, hasta, idioma: this.textos.idioma() })); }
    catch (e) { this.error.set((e as Error).message); }
    this.ocupado.set(false);
  }
  ir(e: Event, cita: string) {
    e.preventDefault();
    this.marcado.set(cita);
    document.getElementById(cita)?.scrollIntoView({ block: 'nearest' });
  }
}
