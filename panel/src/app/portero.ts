import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Textos } from './textos';
import { Vivo } from './vivo';

@Component({
  selector: 'app-portero',
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    @if (vivo.estado() && !vivo.estado()!.hay_clave_operador) { <p class="tarjeta aviso">{{ t().sin_clave }}</p> }
    <section class="tarjeta">
      <h1>{{ t().historial }}</h1>
      <p class="suave">{{ t().accionesNota }}</p>
      <ol>
        @for (a of vivo.acciones(); track a.id) {
          <li>
            <time class="mono suave">{{ textos.hora(a.ts) }}</time>
            <div>
              <p><strong>{{ a.quien === 'modelo' ? t().modelo : a.quien === 'panel' ? t().panel : a.quien }}</strong> {{ t().pide }} {{ textos.de('a_' + a.accion) }}</p>
              @if (a.motivo) { <p class="suave">{{ t().motivo }}: {{ a.motivo }}</p> }
            </div>
            <div class="decision" [class.si]="a.decision === 'ejecutada'" [class.espera]="a.decision === 'pendiente' || a.decision === 'enviando' || a.decision === 'fallida'">
              <strong>{{ textos.de('d_' + a.decision) }}</strong><br><span class="suave">{{ textos.de('r_' + a.regla) }}</span>
            </div>
          </li>
        } @empty { <li class="suave vacio">{{ t().sinAcciones }}</li> }
      </ol>
    </section>
  `,
  styles: `
    h1 { font-size: 1.3rem; font-weight: 600; } .aviso { margin-bottom: 1rem; border-color: #e3b566; background: #fff4e0; }
    ol { list-style: none; padding: 0; margin: 1rem 0 0; }
    li { display: grid; grid-template-columns: 5.5rem minmax(0, 1fr) 14rem; gap: .5rem 1.25rem; padding: .85rem 0; border-top: 1px solid var(--linea); overflow-wrap: anywhere; }
    .decision strong { color: var(--rojo); } .decision.si strong { color: var(--verde); } .decision.espera strong { color: var(--ambar); }
    .decision span { font-size: .9rem; } .vacio { display: block; }
    @media (max-width: 640px) { li { grid-template-columns: 5rem minmax(0, 1fr); } .decision { grid-column: 2; } }
  `,
})
export class Portero { textos = inject(Textos); t = this.textos.t; vivo = inject(Vivo); }
