# Planificador de procesos

## Objetivo

Observar procesos reales del sistema operativo mediante varias capturas, estimar
el tiempo de CPU consumido entre ellas y utilizar esas observaciones para
construir una cola de listos que recibirá el simulador de planificadores.

## Flujo propuesto

1. **Capturar una muestra del sistema.** Registrar, como mínimo, el PID, la
   fecha de creación, el nombre y el tiempo de CPU acumulado de cada proceso.
2. **Repetir la captura.** `capturas` indica cuántas muestras se tomarán e
   `intervalo` indica cuánto tiempo se esperará entre ellas.
3. **Estimar la ráfaga observada.** Comparar el tiempo de CPU acumulado de un
   proceso entre dos muestras consecutivas:

   ```text
   rafaga_observada = cpu_actual - cpu_anterior
   ```

   El resultado se expresará en milisegundos. Una diferencia positiva indica
   que el proceso consumió CPU durante el intervalo observado.

### Reglas propuestas para la cola

- En la primera captura no es posible calcular la ráfaga de los procesos.
  Por ello, todos los procesos observados se guardan en un conjunto de
  candidatos como línea base para las capturas siguientes.
- En cada captura posterior, se compara cada proceso observado con su registro
  anterior en el conjunto de candidatos. Si ya estaba registrado, se calcula
  la diferencia de CPU. Si es positiva y el proceso aún no está en la cola de
  listos, se agrega a una lista temporal. Si es un proceso nuevo, se incorpora
  al conjunto como candidato y esa captura se usa como su línea base.
- Si el proceso ya tiene una entrada en la cola de listos, se suma a su ráfaga
  el tiempo de CPU observado en el intervalo actual.
- Entre los demás procesos con una ráfaga positiva, se seleccionarán hasta
  `limite` entradas con las ráfagas más altas para agregarlas a la cola de
  listos. Para relacionar las observaciones con el proceso se usarán el PID y
  la fecha de creación. Así, `limite` determina cuántas entradas nuevas se
  agregan en cada captura.
- Después de comparar las muestras, se actualiza el conjunto de candidatos con
  los datos de los procesos observados en la captura actual. Los candidatos
  que ya no aparecen se eliminan del conjunto.
- Si un proceso deja de aparecer y luego se detecta otro con el mismo nombre,
  no se debe asumir que es el mismo proceso. Se usarán el PID y el tiempo de
   creación para distinguirlos, ya que el sistema operativo puede reutilizar los
   PID.
- Cada candidato almacenará los siguientes datos:

  ```text
  pid, creacion, nombre, llegada
  ```

4. **Construir la cola de listos.** Cada entrada incluirá los datos que
   necesita el planificador. La estructura inicial propuesta es:

   ```text
   pid, creacion, nombre, rafaga, llegada
   ```

   `creacion` corresponde al instante de creación del proceso informado por el
   sistema operativo. `rafaga` será la suma del tiempo de CPU observado en los
   intervalos registrados. `llegada` representará el instante relativo en que
   se detectó por primera vez el proceso. `rafaga` y `llegada` se expresarán
   en milisegundos.
5. **Planificar y obtener resultados.** `planificador` recibe la cola y el
   nombre del algoritmo (`FCFS`, `SJF` o `RR`). Para `RR` también recibe el
   quantum. Devuelve una tupla con el diagrama de Gantt y el tiempo de espera
   promedio:

   ```text
   (gantt, espera_promedio)
   ```

   `gantt` es una lista de tuplas `((pid, creacion), inicio, fin)`. El primer
   elemento identifica el proceso mediante su PID y fecha de creación; `inicio`
   y `fin` delimitan el intervalo de ejecución en el diagrama. En `FCFS` y `SJF`
   no expropiativo, cada intervalo abarca la ráfaga completa. En `RR`, cada
   intervalo corresponde a un turno y termina cuando el proceso completa su
   ráfaga o se agota el quantum. `espera_promedio` es el promedio de los tiempos
   de espera calculados hasta la finalización de cada proceso. Los tiempos de
   planificación usan las mismas unidades que `llegada` y `rafaga`
   (milisegundos en la cola construida por la captura); `creacion` solo forma
   parte de la identidad del proceso. Si la lista está vacía, devuelve
   `([], 0.0)`.

## Interpretación de las mediciones

La ráfaga acumulada representa el **tiempo de CPU consumido durante los
intervalos observados**; no predice cuánto CPU necesita el proceso para
terminar. Un proceso puede utilizar varios núcleos, por lo que su consumo de
CPU, expresado en milisegundos, puede superar la duración real de un intervalo.

## Comandos para ejecutar el proyecto

Ejecuta estos comandos desde la carpeta raíz del proyecto.

Instala las dependencias necesarias:

```bash
python -m pip install -r requirements.txt
```

Para probar la captura de procesos sin ejecutar el programa principal:

```bash
python probar_captura.py --limite 5 --intervalo 0.1 --capturas 10
```

Para probar el programa principal:

```bash
python main.py
```

Para ejecutar las pruebas:

```bash
python -m unittest discover -s tests -v
```

## Estado actual del código

- [libs/captura.py](./libs/captura.py) toma muestras repetidas, calcula las
  ráfagas observadas y construye la cola de listos. Valida `limite`,
  `intervalo` y `capturas`.
- [libs/planificador.py](./libs/planificador.py) implementa FCFS, SJF no
  expropiativo y Round Robin, además de validar los datos de entrada y calcular
  el tiempo de espera promedio.
- [main.py](./main.py) usa SJF y llama a las funciones de visualización. El
  módulo `visualizacion` aún no está incluido en el proyecto, por lo que el
  programa principal todavía no puede ejecutarse.
