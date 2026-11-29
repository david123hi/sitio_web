---
title: "Informe Técnico — Aplicación API RESTful"
subtitle: "Programación Back End · Evaluación Sumativa N°4 · INACAP La Serena"
author: "Brian David Monroy Araya · Diego Alexis Carvajal Cerda · Fernando Nicolás Bernales Ibáñez"
---

# 1. Introducción

Este informe describe la API RESTful construida sobre el sitio web de las evaluaciones anteriores (Django). La API expone los módulos del sitio en formato JSON, protege el acceso con tokens JWT, limita la información según el perfil del usuario (Administrador, Supervisor, Administrativo), documenta todo con Swagger/OpenAPI y se despliega en una instancia AWS EC2.

Repositorio: <https://github.com/david123hi/sitio_web>

# 2. Arquitectura

```
 Cliente web / Swagger UI / Postman
            │  HTTPS/HTTP + cabecera  Authorization: Bearer <token>
            ▼
   Nginx (EC2, puerto 80)  ──►  Gunicorn (systemd)
            │
            ▼
   Django 5 + Django REST Framework + SimpleJWT + drf-spectacular
            │  ORM
            ▼
   MariaDB/MySQL (EC2)   [local: SQLite]
```

| Capa | Tecnología |
|---|---|
| Cliente | Navegador (Swagger UI en `/api/docs/`), Postman |
| Servidor web | Nginx + Gunicorn en AWS EC2 (Amazon Linux) |
| API | Django REST Framework 3.18, SimpleJWT 5.5, drf-spectacular 0.30 |
| Datos | MariaDB en EC2 (SQLite en desarrollo), migraciones de Django |
| Configuración | Variables de entorno con python-decouple (`.env`, no versionado) |

# 3. Implementación con Django REST Framework

## 3.1 Endpoints por módulo

| Módulo | Recursos | Responsable |
|---|---|---|
| blog | `/api/blog/categorias/`, `/api/blog/articulos/` | Brian |
| destinos | `/api/destinos/continentes/`, `/api/destinos/destinos/` | Brian |
| operaciones (transacción) | `/api/operaciones/reservas-destino/` | Brian |
| travelers | `/api/viajes/viajeros/`, `/viajes/`, `/participaciones/` | Fernando |
| travel_advisories | `/api/alertas/alertas/` | Fernando |
| restaurantes, cursos | (a cargo de Diego) | Diego |

Todos los mantenedores son `ModelViewSet` (GET lista/detalle, POST, PUT, PATCH, DELETE) con búsqueda (`?search=`), orden (`?ordering=`) y paginación (20 por página).

## 3.2 Transacción
`POST /api/operaciones/reservas-destino/` reserva un destino para un viajero. Dentro de `transaction.atomic()` y con `select_for_update()` sobre el destino: valida que la fecha no sea pasada, rechaza reservas duplicadas (mismo viajero, destino y fecha) y calcula `total_clp = precio × personas` en el servidor (el cliente no puede enviarlo).

## 3.3 Códigos HTTP y errores
Todas las respuestas de error usan el mismo formato JSON:

```json
{"error": {"codigo": 400, "mensaje": "Datos inválidos: revise el detalle.", "detalle": {"titulo": ["..."]}}}
```

| Código | Cuándo ocurre |
|---|---|
| 200 / 201 / 204 | Consulta o modificación correcta / creación / eliminación |
| 400 | Datos inválidos o regla de negocio incumplida |
| 401 | Falta el token, es inválido o expiró |
| 403 | El perfil no tiene permiso para la acción |
| 404 | Recurso o ruta inexistente |
| 500 | Error interno (mensaje genérico; el detalle solo queda en el log) |

# 4. Seguridad

## 4.1 Autenticación JWT
- `POST /api/token/` entrega `access` (15 min) y `refresh` (1 día).
- `POST /api/token/refresh/` renueva el access; el refresh rota y el anterior queda en lista negra.
- Todos los endpoints exigen `IsAuthenticated` por defecto.

## 4.2 Autorización por perfil
Los permisos de cada acción se derivan de los grupos de Django (`Administrador`, `Supervisor`, `Administrativo`) mediante `PermisosPorRol` (GET→view, POST→add, PUT/PATCH→change, DELETE→delete).

| Perfil | Lee | Crea/Modifica | Elimina | Campos sensibles |
|---|---|---|---|---|
| Administrador | todo | sí | sí | ve todo |
| Supervisor | todo | sí | no | oculta los datos sensibles |
| Administrativo | todo | solo viajeros, participaciones y reservas | no | oculta los datos sensibles |

Serializers distintos según el perfil (el Administrador usa el completo):

| Recurso | Oculto para no-Administrador |
|---|---|
| Viajero | `correo` (privado) |
| Destino | `precio_clp`, `categoria_precio` (financiero) |
| Artículo | `contenido` completo (solo resumen) |
| Reserva de destino | `total_clp` (financiero) |

## 4.3 Recomendaciones de seguridad generadas con IA (aplicadas)
> **Completar:** pegue aquí el prompt que usó y la respuesta de la IA (captura o texto). Las siguientes medidas ya están aplicadas en el código y corresponden a recomendaciones típicas:

| Recomendación | Aplicación en el proyecto |
|---|---|
| Tokens de vida corta y rotación de refresh | `ACCESS_TOKEN_LIFETIME=15 min`, `ROTATE_REFRESH_TOKENS`, `BLACKLIST_AFTER_ROTATION` |
| Denegar por defecto | `DEFAULT_PERMISSION_CLASSES = IsAuthenticated` |
| Limitar solicitudes (fuerza bruta) | Throttling `30/min` anónimo, `120/min` autenticado |
| No exponer detalles internos | Manejador de errores uniforme; 500 genérico |
| Secretos fuera del código | `.env` con python-decouple, `.gitignore` |
| Mínimo privilegio en datos | Serializers por perfil (sección 4.2) |
| Evitar CSRF en la API | Solo autenticación JWT (sin cookies de sesión) |
| Producción | `DEBUG=False`, `ALLOWED_HOSTS` con la IP/dominio |

# 5. Documentación Swagger
- Esquema OpenAPI: `/api/schema/`
- Interfaz: `/api/docs/` con botón **Authorize** (esquema `jwtAuth`, pegue solo el token `access`).
- Pasos: 1) `POST /api/token/` con usuario y contraseña, 2) copiar `access`, 3) Authorize, 4) probar los endpoints.

> **Evidencia (capturas a insertar):** Swagger con la lista de endpoints; Authorize; una respuesta 200; una 401 sin token; una 403 con perfil Administrativo; una 400 con datos inválidos.

# 6. Despliegue en AWS EC2
Pasos (ver `docs/DESPLIEGUE_EC2.md`): actualizar el código desde GitHub, activar el entorno virtual, `pip install -r requirements.txt`, `migrate`, `crear_perfiles`, `collectstatic`, reiniciar Gunicorn y Nginx.

> **Evidencia (capturas a insertar):** `systemctl status gunicorn`; `/api/docs/` abierto con la IP pública de EC2; tablas en phpMyAdmin; una petición real con token contra la IP de EC2.

# 7. Pruebas
Se incluyen 36 pruebas automáticas (`python manage.py test`), 15 de ellas para la API: autenticación, refresh, 401/403/404/400, CRUD, visibilidad por perfil y la transacción (cálculo de total, duplicado y fecha pasada).

# 8. Conclusiones
La API cumple los requisitos: CRUD completo con DRF, JWT, serializers por perfil, errores JSON consistentes, documentación Swagger y despliegue en EC2. Como mejora futura: integrar restaurantes y cursos con el mismo patrón, registrar auditoría de accesos y servir la API por HTTPS con certificado.
