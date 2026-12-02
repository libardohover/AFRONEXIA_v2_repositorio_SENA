# Despliegue de AFRONEXIA con Docker Compose

El sistema se despliega en tres contenedores:

| Servicio | Imagen | Qué hace | Puerto |
|---|---|---|---|
| `frontend` | Nginx + compilado de React (Vite) | Sirve la aplicación y reenvía `/api/` al backend | `8080` en el equipo |
| `backend` | Node.js 20 + Express | API, inicio de sesión (JWT) y agente NexIA | solo red interna |
| `db` | `pgvector/pgvector:pg16` | PostgreSQL 16 con la extensión pgvector | solo red interna |

La base de datos y el backend **no** quedan expuestos fuera de Docker: solo se publica el puerto del frontend.

## 1. Requisitos

- Docker Desktop (Windows o Mac) o Docker Engine con el complemento Compose (Linux).
- El repositorio clonado: `git clone https://github.com/libardohover/AFRONEXIA_v2_repositorio_SENA.git`

## 2. Variables de entorno (sin exponer claves)

```
cp .env.example .env        # en Windows CMD: copy .env.example .env
```

Abra `.env` y complete:

- `DB_PASSWORD`: contraseña de PostgreSQL.
- `JWT_SECRET`: secreto para firmar las sesiones.

Genere cada valor con `openssl rand -hex 32` o con `node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"`.

- `.env` está en `.gitignore`: **nunca** se sube a GitHub.
- Compose se niega a iniciar si `DB_PASSWORD` o `JWT_SECRET` están vacíos.
- Las claves de OpenAI o Anthropic son opcionales. Sin ellas, NexIA funciona en modo `local`, sin costo.
- Las claves solo llegan al contenedor del backend. El frontend no recibe ninguna.

## 3. Levantar el sistema

```
docker compose up -d --build
docker compose ps            # los tres servicios deben quedar "healthy" o "running"
```

Abra http://localhost:8080.

La primera vez, PostgreSQL ejecuta solo, en este orden:

1. `init.sql`: crea las tablas.
2. `seed.sql`: carga el catálogo y los usuarios de prueba.
3. `02_pgvector_opcional.sql`: activa pgvector.

Comandos útiles:

```
docker compose logs -f backend     # ver el registro del backend
docker compose down                # detener (los datos se conservan)
docker compose down -v             # detener y BORRAR la base de datos
```

## 4. Usuarios de prueba

La contraseña de todos es `Afronexia2026*`:

- admin@afronexia.com
- chava@gastronomia.com
- emiro@cultura.org
- visitante@afronexia.com

Antes de compartir el sistema con otras personas, cambie esas contraseñas o elimine las cuentas de prueba.

## 5. URL de acceso privado

El sistema corre en su equipo o en un servidor. Para entrar desde otros dispositivos sin dejarlo abierto a todo internet:

**Opción A: Tailscale (gratis, solo dispositivos invitados).**

1. Instale Tailscale en el equipo donde corre Docker y en su celular, con la misma cuenta.
2. En el equipo donde corre Docker, ejecute:
   ```
   tailscale serve --bg 8080
   ```
3. Tailscale muestra una dirección del tipo `https://NOMBRE-DEL-EQUIPO.SU-RED.ts.net`. Solo la abren los dispositivos de su red Tailscale (por ejemplo, los instructores que usted invite).
4. Escriba esa dirección en `PUBLIC_URL` dentro de `.env` y ejecute:
   ```
   docker compose up -d
   ```

**Opción B: un servidor VPS con Docker.** Clone el repositorio, cree `.env` y ejecute `docker compose up -d --build`. Luego proteja el acceso con un proxy con contraseña o con Cloudflare Access, y use HTTPS.

## 6. Verificación

```
curl http://localhost:8080/api/v1/salud
```

Debe responder: `{"ok":true,"baseDatos":"conectada",...}`

```
cd backend && API_URL=http://localhost:8080/api/v1 npm run test:api     # 30 pruebas de la API
BASE_URL=http://localhost:8080 python pruebas/e2e_navegador.py          # 38 pruebas en navegador
```

La segunda línea requiere Playwright: `pip install playwright` y luego `python -m playwright install chromium`.
