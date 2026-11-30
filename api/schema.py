"""Documentación Swagger/OpenAPI: respuestas de error y ejemplos JSON.

- ``agregar_errores`` es un hook de drf-spectacular (POSTPROCESSING_HOOKS): agrega a TODOS los
  endpoints las respuestas 400/401/403/404/429/500 con el formato uniforme de la API
  ``{"error": {"codigo", "mensaje", "detalle"}}``.
- ``TokenObtenerView`` / ``TokenRenovarView`` documentan con ejemplos el login JWT.
"""
from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

ERROR_REF = {'$ref': '#/components/schemas/ErrorAPI'}

ESQUEMA_ERROR = {
    'type': 'object',
    'properties': {'error': {
        'type': 'object',
        'properties': {
            'codigo': {'type': 'integer', 'example': 400},
            'mensaje': {'type': 'string'},
            'detalle': {'description': 'Detalle del error (texto u objeto por campo) o null.'},
        },
        'required': ['codigo', 'mensaje'],
    }},
    'required': ['error'],
}

# código -> (descripción, ejemplo JSON)
ERRORES = {
    '400': ('Solicitud inválida: datos mal formados o que no cumplen las validaciones.',
            {'error': {'codigo': 400, 'mensaje': 'Datos inválidos: revise el detalle.',
                       'detalle': {'cantidad_personas': ['Asegúrese de que este valor es mayor o igual a 1.']}}}),
    '401': ('No autenticado: falta el token JWT, es inválido o expiró.',
            {'error': {'codigo': 401, 'mensaje': 'No autenticado: falta el token JWT o es inválido/expirado.',
                       'detalle': 'Las credenciales de autenticación no se proveyeron.'}}),
    '403': ('Sin permisos: el rol del usuario no permite esta acción.',
            {'error': {'codigo': 403, 'mensaje': 'No tiene permisos para realizar esta acción.',
                       'detalle': 'No tiene permiso para realizar esta acción.'}}),
    '404': ('El recurso solicitado no existe.',
            {'error': {'codigo': 404, 'mensaje': 'El recurso solicitado no existe.', 'detalle': 'No encontrado.'}}),
    '429': ('Demasiadas solicitudes (límite de throttling).',
            {'error': {'codigo': 429, 'mensaje': 'Demasiadas solicitudes: intente más tarde.',
                       'detalle': 'Se ha superado el límite de peticiones.'}}),
    '500': ('Error interno del servidor (sin exponer detalles internos).',
            {'error': {'codigo': 500, 'mensaje': 'Error interno del servidor.', 'detalle': None}}),
}


def agregar_errores(result, generator, request, public):
    """Hook de postprocesado: agrega las respuestas de error a cada operación."""
    result.setdefault('components', {}).setdefault('schemas', {})['ErrorAPI'] = ESQUEMA_ERROR
    for ruta, metodos in result.get('paths', {}).items():
        es_token = ruta.startswith('/api/token/')
        for metodo, op in metodos.items():
            if metodo not in ('get', 'post', 'put', 'patch', 'delete'):
                continue
            resp = op.setdefault('responses', {})
            codigos = ['401', '429', '500']
            if metodo in ('post', 'put', 'patch'):
                codigos.insert(0, '400')
            if not es_token:
                codigos.insert(-2, '403')
                if '{' in ruta:
                    codigos.insert(-2, '404')
            for c in codigos:
                if c in resp:
                    continue
                desc, ejemplo = ERRORES[c]
                resp[c] = {'description': desc, 'content': {'application/json': {
                    'schema': ERROR_REF, 'examples': {f'error_{c}': {'summary': f'Error {c}', 'value': ejemplo}}}}}
    return result


@extend_schema(
    summary='Obtener token JWT (login)',
    description='Entrega un **access token** (15 min) y un **refresh token** (1 día). '
                'Copie el `access` y péguelo en el botón **Authorize** como `Bearer <token>`.',
    examples=[
        OpenApiExample('Solicitud', value={'username': 'admin', 'password': 'su_contraseña'}, request_only=True),
        OpenApiExample('Respuesta 200', value={'refresh': 'eyJhbGciOiJIUzI1NiIs...', 'access': 'eyJhbGciOiJIUzI1NiIs...'},
                       response_only=True, status_codes=['200']),
        OpenApiExample('Credenciales incorrectas (401)',
                       value={'error': {'codigo': 401, 'mensaje': 'No autenticado: falta el token JWT o es inválido/expirado.',
                                        'detalle': 'No se encontró una cuenta activa con las credenciales dadas'}},
                       response_only=True, status_codes=['401']),
    ],
)
class TokenObtenerView(TokenObtainPairView):
    pass


@extend_schema(
    summary='Renovar access token con el refresh token',
    description='Con el `refresh` vigente entrega un nuevo `access` (y un nuevo `refresh`: rotación activa; '
                'el anterior queda en lista negra).',
    examples=[
        OpenApiExample('Solicitud', value={'refresh': 'eyJhbGciOiJIUzI1NiIs...'}, request_only=True),
        OpenApiExample('Respuesta 200', value={'access': 'eyJhbGciOiJIUzI1NiIs...', 'refresh': 'eyJhbGciOiJIUzI1NiIs...'},
                       response_only=True, status_codes=['200']),
        OpenApiExample('Refresh inválido o expirado (401)',
                       value={'error': {'codigo': 401, 'mensaje': 'No autenticado: falta el token JWT o es inválido/expirado.',
                                        'detalle': 'El token es inválido o ha expirado'}},
                       response_only=True, status_codes=['401']),
    ],
)
class TokenRenovarView(TokenRefreshView):
    pass
