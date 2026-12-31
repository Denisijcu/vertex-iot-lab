import { ChangeDetectionStrategy, Component, DestroyRef, computed, effect, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { Textos } from './textos';
import { Vivo } from './vivo';

@Component({
  selector: 'app-permiso',
  imports: [MatButtonModule, MatFormFieldModule, MatInputModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    @if (vivo.pendiente(); as p) {
      <section class="permiso" role="alert">
        <span class="icono" aria-hidden="true">front_hand</span>
        <div class="texto">
          <strong>{{ p.quien === 'modelo' ? t().modelo : p.quien === 'panel' ? t().panel : p.quien }} {{ t().pide }} {{ textos.de('a_' + p.accion) }}.</strong>
          @if (p.motivo) { <p>{{ t().motivo }}: {{ p.motivo }}</p> }
          <p class="mono vence">{{ t().vence }} {{ quedan() }} s</p>
          @if (error()) { <p class="error">{{ error() }}</p> }
        </div>
        @if (!pidiendo()) {
          <div class="botones">
            <button mat-flat-button (click)="pidiendo.set(true)">{{ t().autorizar }}</button>
            <button mat-button (click)="negar(p.id)">{{ t().negar }}</button>
          </div>
        } @else {
          <form class="botones" (submit)="aprobar($event, p.id, clave.value); clave.value = ''">
            <mat-form-field appearance="outline" subscriptSizing="dynamic">
              <mat-label>{{ t().clave }}</mat-label>
              <input matInput #clave type="password" autocomplete="off" required>
            </mat-form-field>
            <button mat-flat-button type="submit" [disabled]="ocupado()">{{ t().enviar }}</button>
            <button mat-button type="button" (click)="cerrar()">{{ t().cancelar }}</button>
          </form>
        }
      </section>
    }
  `,
  styles: `
    .permiso { display: flex; gap: 1rem; align-items: center; flex-wrap: wrap; background: #fff4e0; border: 1px solid #e3b566; border-left: 6px solid var(--ambar); border-radius: 10px; padding: .9rem 1.1rem; margin-bottom: 1.25rem; }
    .icono { font-size: 2rem; color: var(--ambar); }
    .texto { flex: 1 1 18rem; min-width: 0; overflow-wrap: anywhere; }
    .vence { font-size: .85rem; color: var(--suave); }
    .error { color: var(--rojo); font-weight: 600; }
    .botones { display: flex; gap: .5rem; align-items: center; flex-wrap: wrap; }
  `,
})
export class Permiso {
  textos = inject(Textos); t = this.textos.t; vivo = inject(Vivo);
  pidiendo = signal(false); ocupado = signal(false); error = signal('');
  private ya = signal(Date.now() / 1000);
  quedan = computed(() => Math.max(0, Math.round((this.vivo.pendiente()?.ts ?? 0) + 120 - this.ya() - this.vivo.desfase())));

  constructor() {
    const reloj = setInterval(() => this.ya.set(Date.now() / 1000), 1000);
    inject(DestroyRef).onDestroy(() => clearInterval(reloj));
    effect(() => { if (!this.vivo.pendiente()) this.cerrar(); });
  }
  cerrar() { this.pidiendo.set(false); this.error.set(''); }

  async aprobar(e: Event, id: string, clave: string) {
    e.preventDefault();
    if (!clave) return;
    this.ocupado.set(true); this.error.set('');
    try {
      const r = await this.vivo.pedir<{ bien: boolean; por_que: string }>(`/api/acciones/${id}/aprobar`, { clave });
      if (!r.bien) this.error.set(this.textos.de(r.por_que === 'ya_no_esta_pendiente' ? r.por_que : 'r_' + r.por_que));
    } catch (x) { this.error.set((x as Error).message); }
    this.ocupado.set(false);
  }
  async negar(id: string) {
    try { await this.vivo.pedir(`/api/acciones/${id}/rechazar`, {}); } catch (x) { this.error.set((x as Error).message); }
  }
}
