"""Exporta los datos auditados, comprueba su lectura y empaqueta la guía."""
import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from pyarrow import csv as arrow_csv
from pyarrow import parquet

NOMBRE = "ACB_v4_0_Revision_A_CSV"
GUIA = Path(__file__).resolve().parents[1] / "docs/v4.0/csv/README.md"


def huella(ruta):
    with ruta.open("rb") as archivo:
        return hashlib.file_digest(archivo, "sha256").hexdigest()


def agregar(paquete, ruta, nombre):
    entrada = ZipInfo(f"{NOMBRE}/{nombre}", (2026, 11, 22, 0, 0, 0))
    entrada.compress_type = ZIP_DEFLATED
    entrada.external_attr = 0o100644 << 16
    with ruta.open("rb") as origen, paquete.open(entrada, "w") as destino:
        shutil.copyfileobj(origen, destino, length=1024 * 1024)


def convertir(origen, destino):
    tabla = parquet.read_table(origen)
    arrow_csv.write_csv(tabla, str(destino))
    opciones = arrow_csv.ConvertOptions(column_types=tabla.schema, null_values=[""],
                                         strings_can_be_null=True, quoted_strings_can_be_null=False)
    leida = arrow_csv.read_csv(str(destino), convert_options=opciones)
    if not leida.equals(tabla):
        raise ValueError(f"El CSV difiere de {origen}")
    return tabla.num_rows, tabla.num_columns


def dimensiones_csv(ruta):
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.reader(archivo)
        columnas = len(next(lector))
        return sum(1 for _ in lector), columnas


def exportar(raiz, salida):
    manifiesto = json.loads((raiz / "SHA256.json").read_text(encoding="utf-8"))
    if len(manifiesto) != 184:
        raise ValueError("Se esperaba el manifiesto de la revisión A con 184 entradas")
    for nombre, esperado in manifiesto.items():
        if huella(raiz / nombre) != esperado:
            raise ValueError(f"Huella de origen incorrecta en {nombre}")

    salida.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=salida) as temporal:
        trabajo = Path(temporal)
        comprimido = trabajo / f"{NOMBRE}.zip"
        inventario = trabajo / "inventario.csv"
        with ZipFile(comprimido, "w") as paquete, inventario.open("w", encoding="utf-8", newline="") as registro:
            escribir = csv.writer(registro)
            escribir.writerow(["archivo_csv", "archivo_origen", "filas", "columnas", "bytes", "sha256"])
            for nombre in sorted(manifiesto):
                origen = raiz / nombre
                if origen.suffix == ".parquet":
                    csv_local = trabajo / "tabla.csv"
                    filas, columnas = convertir(origen, csv_local)
                elif origen.suffix == ".csv":
                    csv_local = origen
                    filas, columnas = dimensiones_csv(origen)
                else:
                    continue
                destino = Path(nombre).with_suffix(".csv").as_posix()
                agregar(paquete, csv_local, destino)
                escribir.writerow([destino, nombre, filas, columnas, csv_local.stat().st_size, huella(csv_local)])
            registro.flush()
            agregar(paquete, inventario, "inventario.csv")
            agregar(paquete, GUIA, "README.md")
            for nombre in ("ml/columnas_modelo.json", "docs/PROTOCOLO_AUDITADO.md", "AVISO_DE_USO.md"):
                agregar(paquete, raiz / nombre, nombre)
        with ZipFile(comprimido) as paquete:
            if paquete.testzip() is not None:
                raise ValueError("Falló la comprobación CRC del ZIP")
        for archivo in (comprimido, inventario):
            archivo.replace(salida / archivo.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raiz", type=Path)
    parser.add_argument("salida", type=Path)
    argumentos = parser.parse_args()
    exportar(argumentos.raiz, argumentos.salida)
