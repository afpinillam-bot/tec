# Ejercicio de Normalizacion (3FN) con Docker + MySQL

Este repositorio levanta un entorno reproducible para crear la base de datos normalizada y cargar datos desde Python.

## Estructura

- `docker-compose.yml`: orquestacion de servicios MySQL y contenedor Python.
- `sql/init.sql`: creacion de esquema y tablas en 3FN.
- `scripts/db_load.py`: carga datos desde archivo CSV o XLSX hacia las tablas normalizadas.
- `scripts/requirements.txt`: dependencias Python.
- `data/`: carpeta para el archivo de entrada (`encuesta.csv` o `encuesta.xlsx`).

## 1) Levantar el entorno

```bash
docker compose up -d
```

## 2) Copiar archivo de datos

Coloca tu archivo de entrada en la carpeta `data/`.

Opciones soportadas:
- `data/encuesta.xlsx` (por defecto)
- `data/encuesta.csv`

Si usas otro nombre, define `DATA_PATH` al ejecutar el script.

## 3) Instalar dependencias y ejecutar carga

```bash
docker compose exec python-app pip install -r scripts/requirements.txt
docker compose exec python-app python scripts/db_load.py
```

Si usas otro archivo:

```bash
docker compose exec -e DATA_PATH=data/mi_archivo.xlsx python-app python scripts/db_load.py
```

## 4) Verificar datos (opcional)

```bash
docker compose exec mysql-db mysql -uroot -ptu_password_seguro -e "USE NormalizacionDB; SELECT COUNT(*) AS total FROM Fact_Encuestados;"
```

## 5) Exportar backup para entrega

Desde DBeaver:
1. Click derecho en la base `NormalizacionDB`.
2. `Tools` -> `Dump database`.
3. Guardar como `sql/backup_final.sql`.

## 6) Cerrar entorno

```bash
docker compose down
```

Para eliminar tambien el volumen de datos:

```bash
docker compose down -v
```
# tec
