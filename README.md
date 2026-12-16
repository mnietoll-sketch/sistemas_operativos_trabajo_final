# Planificador de procesos

## Objetivo

Observar procesos reales del sistema operativo mediante varias capturas, estimar
el tiempo de CPU consumido entre ellas y utilizar esas observaciones para
construir una cola de listos que recibirá el simulador de planificadores.

## Flujo del programa

1. **Capturar una muestra del sistema.** Registrar, como mínimo, el PID, la
   fecha de creación, el nombre y el tiempo de CPU acumulado de cada proceso.
   Se excluye el proceso especial `Idle`; si un proceso desaparece o no se
   pueden consultar sus datos esenciales, se omite de esa muestra. También se
   intenta leer su prioridad para calcular sus boletos de Lottery; si solo esa
   lectura falla, se usa la cantidad base de boletos.
2. **Repetir la captura.** `capturas` indica cuántas muestras se tomarán e
   `intervalo` indica cuánto tiempo se esperará entre ellas, expresado en
   segundos.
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
  el tiempo de CPU observado en el intervalo actual y se actualizan sus boletos
  según la prioridad leída.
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
  pid, creacion, nombre, cpu_acumulado, prioridad, llegada
  ```

4. **Construir la cola de listos.** Cada entrada incluirá los datos que
   necesita el planificador. La estructura inicial propuesta es:

   ```text
   pid, creacion, nombre, rafaga, llegada, boletos
   ```

   `creacion` corresponde al instante de creación del proceso informado por el
   sistema operativo. `rafaga` será la suma del tiempo de CPU observado en los
   intervalos registrados. `llegada` representará el instante relativo en que
   se detectó por primera vez el proceso. `rafaga` y `llegada` se expresarán
   en milisegundos. `boletos` es el peso usado por Lottery y se muestra en la
   tabla de la cola de listos.
5. **Planificar y obtener resultados.** `planificador` recibe la cola y el
   nombre del algoritmo (`FCFS`, `SJF`, `RR` o `LOTTERY`). Para `RR` y
   `LOTTERY` también recibe el quantum. Devuelve una tupla con el diagrama de
   Gantt y el tiempo de espera promedio:

   ```text
   (gantt, espera_promedio)
   ```

   `gantt` es una lista de tuplas `((pid, creacion), inicio, fin)`. El primer
   elemento identifica el proceso mediante su PID y fecha de creación; `inicio`
   y `fin` delimitan el intervalo de ejecución en el diagrama. En `FCFS` y `SJF`
   no expropiativo, cada intervalo abarca la ráfaga completa. En `RR` y
   `LOTTERY`, cada intervalo corresponde a un turno y termina cuando el proceso
   completa su ráfaga o se agota el quantum. `espera_promedio` es el promedio de los tiempos
   de espera calculados hasta la finalización de cada proceso. Los tiempos de
   planificación usan las mismas unidades que `llegada` y `rafaga`
   (milisegundos en la cola construida por la captura); `creacion` solo forma
   parte de la identidad del proceso. Si la lista está vacía, devuelve
   `([], 0.0)`. Al mostrar el Gantt en terminal, los segmentos se distribuyen
   en filas para que cada línea tenga como máximo 80 caracteres. Los huecos
   entre ejecuciones se muestran como tiempo de `OCIO`.
6. **Mostrar los resultados.** `main.py` presenta los procesos capturados en
   una tabla, informa el número de procesos y muestra la suma de sus ráfagas
   capturadas como tiempo total de CPU. Para cada algoritmo informa el tiempo
   de espera promedio. `-v` (`--verbose`) muestra el Gantt en texto. Cada Gantt
   con segmentos se guarda como PNG en `img/`, con fecha y hora en el título y
   en el nombre del archivo. `-d` (`--display`) además abre el gráfico con
   Matplotlib. Si el Gantt está vacío, se informa que no hay intervalos y no se
   guarda una imagen. Los tiempos se expresan en milisegundos.

## Interpretación de las mediciones

La ráfaga acumulada representa el **tiempo de CPU consumido durante los
intervalos observados**; no predice cuánto CPU necesita el proceso para
terminar. Un proceso puede utilizar varios núcleos, por lo que su consumo de
CPU, expresado en milisegundos, puede superar la duración real de un intervalo.

## Prioridad y boletos de Lottery

La prioridad se representa de forma distinta según el sistema operativo.
Windows usa clases ordenadas de `IDLE` (menor prioridad) a `REALTIME` (mayor);
Unix usa el valor *nice*, donde un número menor significa mayor prioridad.

`--boletos` define la base para la prioridad normal y para procesos cuya
prioridad no se pueda leer (10 por defecto). En Windows, los factores son 0.2
para `IDLE`, 0.5 para `BELOW_NORMAL`, 1 para `NORMAL`, 1.5 para `ABOVE_NORMAL`,
2 para `HIGH` y 2.5 para `REALTIME`. En Unix se calcula
`round(base * 2 ** (-nice / 10))`. El resultado es al menos un boleto.

En cada turno, Lottery sortea entre los boletos de los procesos listos. La
probabilidad de cada proceso es `sus boletos / total de boletos listos`. Una
prioridad mayor aumenta esa probabilidad, pero no garantiza que el proceso se
ejecute primero.

## Ráfagas de duración cero

Un proceso con ráfaga cero no se da por terminado al llegar: espera su turno
según la política del planificador (orden de llegada en FCFS y RR, menor ráfaga
en SJF o sorteo ponderado por boletos en Lottery). Cuando el planificador lo
atiende, finaliza en el tiempo actual, sin consumir tiempo de CPU ni generar un
segmento en el diagrama de Gantt. Por tanto, su tiempo de espera puede ser mayor
que cero.

La captura real normalmente evita que esta situación llegue al planificador,
porque solo agrega ráfagas observadas positivas. El planificador contempla las
ráfagas cero como un caso excepcional, por ejemplo, si recibe datos por otra vía.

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

Para ejecutar el programa principal con sus valores predeterminados (captura
configurada por defecto y algoritmo SJF):

```bash
python main.py -v -d
```

Puedes configurar la captura y seleccionar uno o más algoritmos, incluido
Lottery:

```bash
python main.py -v -d --limite 5 --intervalo 0.1 --capturas 10 --algoritmos FCFS SJF RR LOTTERY --quantum 2 --quantum 5 --boletos 10
```

`--limite`, `--intervalo` y `--capturas` configuran la captura; `--intervalo`
se expresa en segundos. `--algoritmos` acepta uno o más valores de entre
`FCFS`, `SJF`, `RR` y `LOTTERY`; si se omite, se ejecuta SJF.
`--quantum` se expresa en milisegundos y puede repetirse. Cada quantum indicado
se usa para cada algoritmo seleccionado entre RR y Lottery; si no se indica,
ambos usan 10 ms. `--boletos` define la base de boletos (10 por defecto); la
sección «Prioridad y boletos de Lottery» explica cómo se asignan. `-v` o
`--verbose` muestra el Gantt en texto. Los gráficos con segmentos se guardan
automáticamente en `img/`; `-d` o `--display` también los abre con Matplotlib.
`-v` y `-d` son independientes.

Para guardar la salida de texto del programa en `resultados.txt`:

```bash
python main.py -v -d --limite 5 --intervalo 0.1 --capturas 10 --algoritmos FCFS SJF RR LOTTERY --quantum 2 --quantum 5 --boletos 10 > resultados.txt
```

El operador `>` reemplaza el contenido del archivo si ya existe. Los PNG se
guardan en `img/` con o sin `-d`; este flag solo controla si se abren las
ventanas de Matplotlib.

Para ejecutar las pruebas:

```bash
python -m unittest discover -s tests -v
```

## Pruebas recomendadas

### Comparar con quantums altos

Este comando captura hasta 3 procesos nuevos por muestra, durante 5 muestras
separadas por 3 segundos. Ejecuta los cuatro planificadores y aplica cada
quantum tanto a RR como a Lottery. `-v` muestra el Gantt en texto y `-d` abre
los gráficos en Matplotlib; los PNG se guardan automáticamente en `img/`.

```bash
python main.py -d -v --limite 3 --intervalo 3 --capturas 5 --algoritmos FCFS SJF RR LOTTERY --quantum 100 --quantum 1000 --quantum 10000 --boletos 10 > resultados.txt
```

La captura tarda al menos unos 12 segundos, más el tiempo necesario para tomar
cada muestra. Esta configuración ejecuta cuatro planificaciones de RR y cuatro
de Lottery, además de una ejecución de FCFS y otra de SJF.

### Comparar con quantums variados

Este comando limita a 2 los procesos nuevos agregados en cada muestra, captura
10 muestras separadas por 6 segundos y ejecuta los cuatro planificadores. Cada
quantum indicado se usa tanto para RR como para Lottery. Los resultados de
texto se guardan en `resultados.txt`; los gráficos se guardan automáticamente
en `img/`, sin abrir ventanas porque no se incluye `-d`.

```bash
python main.py --limite 2 --intervalo 6 --capturas 10 --algoritmos FCFS SJF RR LOTTERY --quantum 1 --quantum 10 --quantum 100 --quantum 1000 --quantum 10000 --boletos 10 > resultados.txt
```

La captura tarda al menos 54 segundos, más el tiempo necesario para tomar cada
muestra. Esta configuración produce cinco planificaciones de RR y cinco de
Lottery, además de una ejecución de FCFS y otra de SJF.

## Estado actual del código

- [libs/captura.py](./libs/captura.py) toma muestras repetidas de procesos,
  estima sus ráfagas observadas y construye la cola de listos. Valida los
  parámetros `limite`, `intervalo` y `capturas`.
- [libs/planificador.py](./libs/planificador.py) implementa FCFS, SJF no
  expropiativo, Round Robin y Lottery. Devuelve los intervalos del diagrama de
  Gantt y calcula el tiempo de espera promedio.
- [libs/visualizacion.py](./libs/visualizacion.py) imprime la cola de listos y
  el Gantt en texto, y crea gráficos con Matplotlib. Con cada gráfico crea la
  carpeta `img/` si hace falta y guarda un PNG con fecha y hora, sin
  sobrescribir archivos existentes; la opción `display` controla si también
  se abre la ventana.
- [main.py](./main.py) permite configurar la captura, seleccionar uno o más
  algoritmos (FCFS, SJF, RR y Lottery) y repetir quantums para RR y Lottery.
  La opción `-v` muestra los Gantt en texto; los gráficos se guardan siempre
  en `img/` y `-d` abre sus ventanas con Matplotlib. Informa la suma de las
  ráfagas capturadas una vez y el tiempo de espera promedio de cada planificación.
- [tests/](./tests) contiene pruebas del planificador. Se ejecutan con
  `python -m unittest discover -s tests -v`.
