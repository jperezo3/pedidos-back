# API de Pedidos

## Endpoints

| Endpoint | Qué hace | Autenticación | Éxito | Errores |
| --- | --- | --- | --- | --- |
| `GET /` | Muestra información del servicio y sus rutas | No | 200 | |
| `GET /health` | Comprueba la base de datos y cuenta los pedidos | No | 200 | 503 |
| `GET /pedidos` | Lista todos los pedidos, ordenados por `id` | No | 200 | 500 |
| `GET /pedidos/<id>` | Consulta un pedido | No | 200 | 404, 500 |
| `POST /pedidos` | Crea un pedido enviado como JSON | Sí | 201 | 400, 401, 409, 413, 500, 503 |
| `POST /pedidos/bulk` | Carga varios pedidos desde un archivo `.json` (campo `file`) | Sí | 201 | 400, 401, 409, 413, 415, 500, 503 |
| `PATCH /pedidos/<id>` | Modifica solo los campos enviados | Sí | 200 | 400, 401, 404, 413, 500, 503 |
| `DELETE /pedidos/<id>` | Elimina un pedido de forma definitiva | Sí | 200 | 401, 404, 500, 503 |

La autenticación es Basic Auth, con las credenciales de `API_AUTH_CREDENTIALS`.

### Significado de los errores

| Código | Cuándo ocurre |
| --- | --- |
| 400 | Datos inválidos o incompletos |
| 401 | Usuario o contraseña incorrectos, o no enviados |
| 404 | El pedido no existe |
| 409 | El `id` ya existe o está repetido en el archivo |
| 413 | El contenido supera 1 MB |
| 415 | El archivo no tiene extensión `.json` |
| 500 | Falló la operación en la base de datos |
| 503 | `/health`: servicio no disponible. Escrituras: autenticación sin configurar |

## Configuración y ejecución

```bash
pip install flask "psycopg[binary]"
python main.py
```

Antes de ejecutar, define estas variables de entorno:

| Variable | Obligatoria | Contenido o valor por defecto |
| --- | --- | --- |
| `DB_HOST` | Sí | Servidor PostgreSQL (endpoint de RDS) |
| `DB_NAME` | Sí | Nombre de la base de datos |
| `DB_CREDENTIALS` | Sí | `{"username":"...","password":"..."}` |
| `API_AUTH_CREDENTIALS` | Para escrituras | Mismo formato JSON, credenciales de la API |
| `DB_PORT` | No | `5432` |
| `PORT` | No | `8000` |
| `APP_VERSION` | No | `1.0.0` |
| `SERVICE_NAME` | No | `api-pedidos` |

En AWS, el Dockerfile debe copiar `main.py` y `app/`. El usuario de la base necesita permiso `CREATE` en el esquema, aunque las tablas ya existan.
