import os
import time
from pathlib import Path

import pandas as pd
import mysql.connector
from mysql.connector import Error


DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "tu_password_seguro"),
    "database": os.getenv("DB_NAME", "NormalizacionDB"),
}

DATA_PATH = Path(os.getenv("DATA_PATH", "data/encuesta.xlsx"))
EXPECTED_COLUMNS = {
    "id",
    "edad",
    "ingreso_mensual",
    "anios_esc",
    "nivel_educativo",
    "sexo",
}

COLUMN_ALIASES = {
    "nivel_edu": "nivel_educativo",
    "nivel educativo": "nivel_educativo",
    "nivel_educativo": "nivel_educativo",
    "sex": "sexo",
    "genero": "sexo",
    "sexo": "sexo",
}


def load_dataframe(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"No se encontro el archivo de datos: {path}. "
            "Configura DATA_PATH o coloca el archivo en data/encuesta.xlsx"
        )

    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    elif path.suffix.lower() in {".xlsx", ".xls"}:
        df = pd.read_excel(path)
    else:
        raise ValueError("Formato no soportado. Usa CSV o XLSX.")

    renamed_columns = {}
    for col in df.columns:
        key = str(col).strip().lower()
        if key in COLUMN_ALIASES:
            renamed_columns[col] = COLUMN_ALIASES[key]
    if renamed_columns:
        df = df.rename(columns=renamed_columns)

    missing = EXPECTED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {sorted(missing)}")

    return df


def get_connection(max_retries: int = 20, wait_seconds: int = 3):
    for attempt in range(1, max_retries + 1):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except Error as exc:
            if attempt == max_retries:
                raise RuntimeError("No fue posible conectar a MySQL") from exc
            print(f"Intento {attempt}/{max_retries}: MySQL no disponible. Reintentando...")
            time.sleep(wait_seconds)


def get_or_create_id(cursor, table: str, id_col: str, value: str) -> int:
    cursor.execute(
        f"SELECT {id_col} FROM {table} WHERE descripcion = %s",
        (value,),
    )
    row = cursor.fetchone()
    if row:
        return row[0]

    cursor.execute(
        f"INSERT INTO {table} (descripcion) VALUES (%s)",
        (value,),
    )
    return cursor.lastrowid


def upsert_fact(cursor, record: dict, id_nivel: int, id_sexo: int):
    query = """
    INSERT INTO Fact_Encuestados (id, edad, ingreso_mensual, anios_esc, id_nivel, id_sexo)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE
        edad = VALUES(edad),
        ingreso_mensual = VALUES(ingreso_mensual),
        anios_esc = VALUES(anios_esc),
        id_nivel = VALUES(id_nivel),
        id_sexo = VALUES(id_sexo)
    """
    cursor.execute(
        query,
        (
            int(record["id"]),
            int(record["edad"]),
            float(record["ingreso_mensual"]),
            int(record["anios_esc"]),
            id_nivel,
            id_sexo,
        ),
    )


def main():
    df = load_dataframe(DATA_PATH)
    conn = get_connection()
    cursor = conn.cursor()

    inserted = 0
    for _, row in df.iterrows():
        nivel = str(row["nivel_educativo"]).strip()
        sexo = str(row["sexo"]).strip()

        id_nivel = get_or_create_id(cursor, "Dim_NivelEducativo", "id_nivel", nivel)
        id_sexo = get_or_create_id(cursor, "Dim_Sexo", "id_sexo", sexo)

        upsert_fact(cursor, row.to_dict(), id_nivel, id_sexo)
        inserted += 1

    conn.commit()
    cursor.close()
    conn.close()

    print(f"Carga completada. Registros procesados: {inserted}")


if __name__ == "__main__":
    main()
