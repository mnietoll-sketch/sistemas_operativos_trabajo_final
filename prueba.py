import time
import psutil

def capturar_procesos_reales(limite=10):
    lectura_inicial = {}
    
    # 1. Primera lectura: anotamos el tiempo de CPU acumulado de cada proceso
    for proc in psutil.process_iter(['pid', 'name', 'nice']):
        try:
            tiempos = proc.cpu_times()
            lectura_inicial[proc.info['pid']] = {
                'nombre': proc.info['name'],
                'prioridad': proc.info['nice'] if proc.info['nice'] is not None else 'N/D',
                'cpu_inicio': tiempos.user + tiempos.system
            }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            # Ignoramos procesos del sistema protegidos o que se cerraron en ese instante
            continue

    # 2. Ventana de observación (1 segundo real de ejecución en el SO)
    time.sleep(1.0)

    procesos_para_planificar = []

    # 3. Segunda lectura: calculamos la ráfaga real consumida en ese segundo
    for proc in psutil.process_iter(['pid']):
        pid = proc.info['pid']
        if pid in lectura_inicial:
            try:
                tiempos = proc.cpu_times()
                cpu_fin = tiempos.user + tiempos.system
                
                # Diferencia en segundos -> convertida a milisegundos (ráfaga)
                delta_segundos = cpu_fin - lectura_inicial[pid]['cpu_inicio']
                rafaga_ms = int(round(delta_segundos * 1000))

                # Filtramos procesos inactivos (ráfaga 0) y el proceso Idle del sistema
                if rafaga_ms > 0 and "Idle" not in lectura_inicial[pid]['nombre']:
                    procesos_para_planificar.append({
                        'pid': pid,
                        'nombre': lectura_inicial[pid]['nombre'],
                        'prioridad': lectura_inicial[pid]['prioridad'],
                        'rafaga': rafaga_ms
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

    # Ordenamos de mayor a menor consumo y tomamos los N más activos para que la gráfica sea clara
    procesos_para_planificar.sort(key=lambda x: x['rafaga'], reverse=True)
    return procesos_para_planificar[:limite]

# Prueba rápida
if __name__ == "__main__":
    lista = capturar_procesos_reales(limite=8)
    for p in lista:
        print(f"PID: {p['pid']:<6} | Proceso: {p['nombre']:<20} | Prioridad: {p['prioridad']:<4} | Ráfaga: {p['rafaga']} ms")