import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { Permiso } from './permiso';
import { Textos } from './textos';
import { Vivo } from './vivo';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, RouterLinkActive, MatButtonModule, Permiso],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <header>
      <span class="marca">{{ t().marca }}</span>
      <nav>
        <a routerLink="/" routerLinkActive="aqui" [routerLinkActiveOptions]="{ exact: true }">{{ t().cuarto }}</a>
        <a routerLink="/portero" routerLinkActive="aqui">{{ t().portero }}</a>
        <a routerLink="/investigar" routerLinkActive="aqui">{{ t().investigar }}</a>
      </nav>
      <span class="conexion" [class.bien]="vivo.conectado() && vivo.estado()?.fresco">
        {{ !vivo.conectado() ? t().sinServidor : vivo.estado()?.fresco ? t().enVivo : t().sinDatos }}
      </span>
      <button mat-button (click)="textos.cambiar()">{{ t().otro }}</button>
    </header>
    <main>
      <app-permiso />
      <router-outlet />
    </main>
  `,
  styles: `
    header { display: flex; align-items: center; gap: .5rem 1.5rem; flex-wrap: wrap; padding: .7rem clamp(1rem, 3vw, 2.5rem); background: var(--papel); border-bottom: 1px solid var(--linea); }
    .marca { font-weight: 600; font-size: 1.1rem; }
    nav { display: flex; gap: .25rem; flex: 1; }
    nav a { color: var(--suave); text-decoration: none; padding: .4rem .7rem; border-radius: 6px; }
    nav a:hover { background: var(--fondo); }
    nav a.aqui { color: var(--tinta); font-weight: 600; box-shadow: inset 0 -3px 0 var(--lcd); border-radius: 6px 6px 0 0; }
    .conexion { font-size: .9rem; font-weight: 500; color: var(--rojo); }
    .conexion::before { content: ''; display: inline-block; width: .6rem; height: .6rem; border-radius: 50%; background: currentColor; margin-right: .45rem; }
    .conexion.bien { color: var(--verde); }
    main { max-width: 78rem; margin: 0 auto; padding: 1.5rem clamp(1rem, 3vw, 2.5rem) 3rem; }
    @media (max-width: 600px) { nav { order: 3; flex-basis: 100%; } .marca { flex: 1; } }
  `,
})
export class App { textos = inject(Textos); t = this.textos.t; vivo = inject(Vivo); }
