import { Injectable, computed, signal } from '@angular/core';

const ES = {
  marca: 'Guardián IoT', cuarto: 'Cuarto', portero: 'Portero', investigar: 'Investigar', otro: 'English',
  enVivo: 'En vivo', sinDatos: 'Sin datos del Mega', sinServidor: 'El programa no contesta',
  temp: 'Temperatura', hum: 'Humedad', mov: 'Movimiento', puerta: 'Puerta', cerradura: 'Cerradura', agua: 'Agua',
  ruido: 'Ruido', luz: 'Luz', dist: 'Distancia', vigilancia: 'Vigilancia', ventilador: 'Ventilador',
  si: 'Sí', no: 'No', abierto: 'Abierta', cerrado: 'Cerrada', abierta: 'Abierta', cerrada: 'Cerrada',
  seco: 'Seco', hayAgua: 'Hay agua', calma: 'Calma', fuerte: 'Fuerte', normal: 'Normal', oscuro: 'Oscuro',
  encendida: 'Encendida', apagada: 'Apagada', andando: 'Andando', parado: 'Parado', noContesta: 'No contesta', sinEco: 'Sin eco',
  lcdCalma: 'TODO EN CALMA', lcdVigila: 'VIGILANDO', lcdAlarma: '!! ALARMA !!', lcdAgua: '!! HAY AGUA !!', lcdSin: 'SIN DATOS',
  medido: 'Medido', temp30: 'Temperatura, últimos 30 minutos', pasando: 'Lo que va pasando', nada: 'Todavía no ha pasado nada.',
  abrir: 'Abrir la puerta', cerrar: 'Cerrar la puerta', probar: 'Probar el ventilador',
  acciones: 'Acciones', accionesNota: 'Todo pasa por el Portero. Abrir la puerta pide la clave del operador.',
  pide: 'pide', modelo: 'El modelo', panel: 'Alguien en este panel', motivo: 'Motivo', autorizar: 'Autorizar', negar: 'No autorizar',
  clave: 'Clave del operador', enviar: 'Autorizar ahora', cancelar: 'Cancelar', vence: 'Vence en',
  clave_mala: 'Esa no es la clave.', bloqueado: 'Cinco claves malas. Espera 5 minutos.',
  sin_clave: 'Todavía no hay clave de operador. En la PC: python -m guardian clave',
  historial: 'Qué se pidió y qué decidió', sinAcciones: 'Nadie ha pedido nada todavía.',
  d_ejecutada: 'Hecha', d_pendiente: 'Espera permiso', d_bloqueada: 'Bloqueada', d_rechazada: 'No autorizada', d_vencida: 'Vencida', d_fallida: 'Sin confirmar', d_enviando: 'Enviando',
  a_abrir_puerta: 'abrir la puerta', a_cerrar_puerta: 'cerrar la puerta', a_probar_ventilador: 'probar el ventilador',
  r_accion_sin_riesgo: 'No tiene riesgo', r_abrir_necesita_permiso: 'Abrir siempre necesita permiso', r_autorizada_por_operador: 'La autorizó el operador',
  r_accion_fuera_de_la_lista: 'No está en la lista permitida', r_sin_datos_frescos: 'No hay datos frescos del Mega', r_alarma_sonando: 'La alarma está sonando',
  r_vigilancia_encendida: 'La vigilancia está encendida', r_demasiados_pedidos: 'Demasiados pedidos seguidos', r_rechazada_por_operador: 'El operador dijo que no',
  r_el_mega_no_confirmo: 'El Mega no confirmó', r_ya_estaba_asi: 'Ya estaba así', ya_no_esta_pendiente: 'Ese pedido ya no está pendiente.',
  invTitulo: '¿Qué pasó?', invNota: 'El programa ordena los eventos y el modelo los explica. Cada dato lleva la cita de su evento.',
  ultimos: 'Últimos', minutos: 'minutos', hora1: '1 hora', horas8: '8 horas', horas24: '24 horas', explicar: 'Explicar', pensando: 'Leyendo los eventos…',
  informe: 'Informe', escrito: 'Lo escribió', codigo: 'el programa, sin modelo', linea: 'Línea de tiempo', sinEventos: 'No hay eventos en ese rato.', nodos: 'Nodos WiFi', sinSensor: 'sin sensor', senal: 'Señal', senalBuena: 'buena', senalFloja: 'floja', nodoCallado: 'No manda datos. Revisa su corriente y el WiFi.',
};
const EN: typeof ES = {
  marca: 'IoT Guardian', cuarto: 'Room', portero: 'Gatekeeper', investigar: 'Investigate', otro: 'Español',
  enVivo: 'Live', sinDatos: 'No data from the Mega', sinServidor: 'The program is not answering',
  temp: 'Temperature', hum: 'Humidity', mov: 'Motion', puerta: 'Door', cerradura: 'Lock', agua: 'Water',
  ruido: 'Noise', luz: 'Light', dist: 'Distance', vigilancia: 'Guarding', ventilador: 'Fan',
  si: 'Yes', no: 'No', abierto: 'Open', cerrado: 'Closed', abierta: 'Open', cerrada: 'Closed',
  seco: 'Dry', hayAgua: 'Water found', calma: 'Quiet', fuerte: 'Bright', normal: 'Normal', oscuro: 'Dark',
  encendida: 'On', apagada: 'Off', andando: 'Running', parado: 'Stopped', noContesta: 'Not answering', sinEco: 'No echo',
  lcdCalma: 'ALL QUIET', lcdVigila: 'GUARDING', lcdAlarma: '!! ALARM !!', lcdAgua: '!! WATER !!', lcdSin: 'NO DATA',
  medido: 'Measured', temp30: 'Temperature, last 30 minutes', pasando: 'What is happening', nada: 'Nothing has happened yet.',
  abrir: 'Open the door', cerrar: 'Close the door', probar: 'Test the fan',
  acciones: 'Actions', accionesNota: 'Everything goes through the gatekeeper. Opening the door needs the operator code.',
  pide: 'asks to', modelo: 'The model', panel: 'Someone on this panel', motivo: 'Reason', autorizar: 'Authorize', negar: 'Do not authorize',
  clave: 'Operator code', enviar: 'Authorize now', cancelar: 'Cancel', vence: 'Expires in',
  clave_mala: 'That is not the code.', bloqueado: 'Five wrong codes. Wait 5 minutes.',
  sin_clave: 'There is no operator code yet. On the PC: python -m guardian clave',
  historial: 'What was asked and what was decided', sinAcciones: 'Nobody has asked for anything yet.',
  d_ejecutada: 'Done', d_pendiente: 'Waiting for permission', d_bloqueada: 'Blocked', d_rechazada: 'Not authorized', d_vencida: 'Expired', d_fallida: 'Not confirmed', d_enviando: 'Sending',
  a_abrir_puerta: 'open the door', a_cerrar_puerta: 'close the door', a_probar_ventilador: 'test the fan',
  r_accion_sin_riesgo: 'No risk', r_abrir_necesita_permiso: 'Opening always needs permission', r_autorizada_por_operador: 'Authorized by the operator',
  r_accion_fuera_de_la_lista: 'Not on the allowed list', r_sin_datos_frescos: 'No fresh data from the Mega', r_alarma_sonando: 'The alarm is sounding',
  r_vigilancia_encendida: 'The system is armed', r_demasiados_pedidos: 'Too many requests in a row', r_rechazada_por_operador: 'The operator said no',
  r_el_mega_no_confirmo: 'The Mega did not confirm', r_ya_estaba_asi: 'It was already so', ya_no_esta_pendiente: 'That request is no longer pending.',
  invTitulo: 'What happened?', invNota: 'The program orders the events and the model explains them. Every fact cites its event.',
  ultimos: 'Last', minutos: 'minutes', hora1: '1 hour', horas8: '8 hours', horas24: '24 hours', explicar: 'Explain', pensando: 'Reading the events…',
  informe: 'Report', escrito: 'Written by', codigo: 'the program, without a model', linea: 'Timeline', sinEventos: 'There are no events in that period.', nodos: 'WiFi nodes', sinSensor: 'no sensor', senal: 'Signal', senalBuena: 'good', senalFloja: 'weak', nodoCallado: 'No data coming in. Check its power and the WiFi.',
};

@Injectable({ providedIn: 'root' })
export class Textos {
  readonly idioma = signal<'es' | 'en'>(this.guardado());
  readonly t = computed(() => (this.idioma() === 'es' ? ES : EN));

  cambiar() {
    const nuevo = this.idioma() === 'es' ? 'en' : 'es';
    this.idioma.set(nuevo);
    document.documentElement.lang = nuevo;
    try { localStorage.setItem('guardian-idioma', nuevo); } catch { /* sin almacenamiento, no pasa nada */ }
  }
  /** Texto por clave armada en el momento, como 'r_alarma_sonando'. Si no existe, la clave tal cual. */
  de(clave: string): string { return (this.t() as Record<string, string>)[clave] ?? clave.replace(/^[adr]_/, '').replaceAll('_', ' '); }
  hora(ts: number): string { return new Date(ts * 1000).toLocaleTimeString(this.idioma() === 'es' ? 'es-US' : 'en-US', { hour12: false }); }

  private guardado(): 'es' | 'en' {
    try { return localStorage.getItem('guardian-idioma') === 'en' ? 'en' : 'es'; } catch { return 'es'; }
  }
}
