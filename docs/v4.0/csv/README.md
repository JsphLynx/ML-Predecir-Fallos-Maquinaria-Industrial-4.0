# Estudiar el dataset v4.0 auditado con Python

Extrae el ZIP completo. En Spyder, selecciona como directorio de trabajo la carpeta extraída `ACB_v4_0_Revision_A_CSV`, donde se encuentra este README. Para ejecutar los ejemplos necesitas Python y pandas (`python -m pip install pandas`). Cada mundo, de R01 a R16, representa un año independiente de una misma instalación simulada.

## Primera exploración

Este ejemplo abre solo cinco columnas de R01. Calcula cuántas lecturas de corriente hay por régimen operativo y su mediana. La diferencia entre el número de filas y el de lecturas indica cuántas medidas de corriente faltan.

```python
from pathlib import Path
import pandas as pd

raiz = Path.cwd()
columnas = ["timestamp", "rolling_state", "current_a", "motor_speed_rpm", "vibration_de_mm_s"]
telemetria = pd.read_csv(raiz / "data/telemetria/R01.csv", usecols=columnas,
                         parse_dates=["timestamp"])
print(telemetria.shape)  # (105120, 5)
print(telemetria.groupby("rolling_state")["current_a"].agg(
    filas="size", lecturas="count", mediana_amperios="median"))
```

## Dónde está cada tabla

| Ruta dentro del ZIP | Contenido y uso |
|---|---|
| `data/telemetria/R01.csv` … `R16.csv` | Señales cada 5 min. `timestamp` marca la observación y `available_at` su llegada. |
| `ml/features/R01.csv` … `R16.csv` | Variables y controles de calidad en cada decisión de 15 min. |
| `ml/targets/R01.csv` … `R16.csv` | Objetivo `y24`, censura y partición temporal por decisión. |
| `data/*.csv` | Diez tablas auxiliares, entre ellas sensores, activos, fallos, mantenimiento y segmentos. El catálogo original describe los archivos fuente en Parquet. |
| `sim_truth/` | Estado latente, física limpia y eventos internos del simulador. Uso exclusivo de auditoría. |
| `docs/diccionario_datos.csv` | Significado, unidad, tipo y papel de cada campo. |
| `ml/columnas_modelo.json` | Lista autorizada de predictores. |
| `resultados/` y `ejemplos_csv/` | Resúmenes y muestras originales. Sumar las muestras a los datos completos duplicaría observaciones. |
| `config/productos_base_v2.csv` | Catálogo del generador incluido en la versión auditada. |
| `inventario.csv` | Una fila por CSV de la distribución, con ruta, origen, filas, columnas, bytes y SHA-256. El inventario se excluye a sí mismo. |

## Unir decisiones y etiquetas

```python
claves = ["run_id", "assembly_id", "timestamp"]
variables = pd.read_csv(raiz / "ml/features/R01.csv",
                        usecols=claves + ["evaluation_status", "current_a"],
                        parse_dates=["timestamp"])
etiquetas = pd.read_csv(raiz / "ml/targets/R01.csv",
                        usecols=claves + ["partition", "y24"],
                        dtype={"y24": "Int8"}, parse_dates=["timestamp"])
decisiones = variables.merge(etiquetas, on=claves, how="outer",
                             validate="one_to_one", indicator=True)
assert decisiones["_merge"].eq("both").all()
print(decisiones.groupby("partition", dropna=False)["y24"]
      .value_counts(dropna=False))
```

Los CSV usan UTF-8, coma como separador, punto decimal y campos vacíos para los valores ausentes. Las fechas temporales del dataset están en UTC. Trabaja por mundo o usa `chunksize` cuando tengas poca memoria. Conserva `y24` ausente como desconocido. Para explorar el entrenamiento supervisado, selecciona `partition == "train"`, `evaluation_status == "evaluable"` e `y24` conocido. Respeta el orden temporal, las purgas y la separación de test y estrés. Consulta `docs/PROTOCOLO_AUDITADO.md` antes de entrenar.

El ZIP contiene una exportación de las tablas auditadas. La auditoría original, el código y los Parquet se distribuyen en la [revisión A](https://github.com/JsphLynx/ML-Predecir-Fallos-Maquinaria-Industrial-4.0/releases/tag/portfolio-v4.0-revision-a). Los datos son 100 % sintéticos. El proyecto ilustra un método de estudio de motores y rodamientos. Su capacidad predictiva sobre maquinaria real sigue sin validar.
