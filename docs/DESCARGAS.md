# Descargas

## CSV completos para Python · v4.0 auditada

[Descargar el dataset en un ZIP](https://github.com/JsphLynx/ML-Predecir-Fallos-Maquinaria-Industrial-4.0/releases/download/portfolio-v4.0-revision-a-csv/ACB_v4_0_Revision_A_CSV.zip) · [Inventario por tabla](v4.0/csv/inventario.csv) · [Guía de lectura con pandas](v4.0/csv/README.md) · [Sumas SHA-256](https://github.com/JsphLynx/ML-Predecir-Fallos-Maquinaria-Industrial-4.0/releases/download/portfolio-v4.0-revision-a-csv/SHA256SUMS.txt).

Incluye los 16 mundos, las 94 tablas completas convertidas y los 22 CSV auxiliares. Los paquetes fuente auditados se encuentran en el apartado siguiente.

## Dataset v4.0 · Revisión A

[Descargar las dos partes compatibles, el informe y las evidencias](v4.0/revision-a/). El manifiesto del dataset corregido cubre 184 archivos.

## Dataset v4.0 · Entrega original

Descargar **ambos ZIP** y `SHA256SUMS.txt` desde la [Release v4.0](https://github.com/JsphLynx/ML-Predecir-Fallos-Maquinaria-Industrial-4.0/releases/tag/portfolio-v4.0). Desde la raíz del clon:

```bash
python scripts/verificar_paquete.py RUTA/ACB_Motor_Rodamientos_Sintetico_v4_0_Parte_1.zip
python scripts/verificar_paquete.py RUTA/ACB_Motor_Rodamientos_Sintetico_v4_0_Parte_2.zip
```

Extraer las dos partes en la misma carpeta nueva fuera del clon. No concatenar sus bytes. Dentro de la carpeta reconstruida:

```bash
python -m pip install -r requirements_auditoria.txt
python src/09_verificar_integridad.py
python src/00_empezar.py
```

El verificador debe informar 182 archivos y cero diferencias. No es necesario regenerar ni entrenar para abrir el dataset.

[Catálogo](catalogo_archivos_versiones.csv) · [Registro de activos](../data/releases.json) · [Hashes](v4.0/SHA256SUMS.txt).

## Versiones anteriores

Los paquetes v1–v3.1 permanecen en la [Release histórica](https://github.com/JsphLynx/ML-Predecir-Fallos-Maquinaria-Industrial-4.0/releases/tag/portfolio-v3.1). Extraer cada versión en una carpeta independiente.

Los archivos automáticos “Source code (zip)” y “Source code (tar.gz)” de GitHub contienen el repositorio, no los ZIP completos del dataset.
