import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', loadComponent: () => import('./cuarto').then(m => m.Cuarto) },
  { path: 'portero', loadComponent: () => import('./portero').then(m => m.Portero) },
  { path: 'investigar', loadComponent: () => import('./investigar').then(m => m.Investigar) },
  { path: '**', redirectTo: '' },
];
