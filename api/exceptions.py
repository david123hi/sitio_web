"""Respuestas de error uniformes en JSON: {"error": {"codigo", "mensaje", "detalle"}}."""
import logging

from django.http import JsonResponse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

log = logging.getLogger(__name__)

MENSAJES = {
    400: 'Datos inválidos: revise el detalle.',
    401: 'No autenticado: falta el token JWT o es inválido/expirado.',
    403: 'No tiene permisos para realizar esta acción.',
    404: 'El recurso solicitado no existe.',
    405: 'Método HTTP no permitido en este recurso.',
    429: 'Demasiadas solicitudes: intente más tarde.',
}


def manejador_errores(exc, context):
    respuesta = exception_handler(exc, context)
    if respuesta is None:  # error no controlado -> 500 sin filtrar detalles internos
        log.exception('Error interno en la API', exc_info=exc)
        return Response({'error': {'codigo': 500, 'mensaje': 'Error interno del servidor.', 'detalle': None}},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    codigo = respuesta.status_code
    detalle = respuesta.data
    if isinstance(detalle, dict) and set(detalle) == {'detail'}:
        detalle = str(detalle['detail'])
    respuesta.data = {'error': {'codigo': codigo, 'mensaje': MENSAJES.get(codigo, 'Error en la solicitud.'),
                                'detalle': detalle}}
    return respuesta


def _json(codigo, mensaje):
    return JsonResponse({'error': {'codigo': codigo, 'mensaje': mensaje, 'detalle': None}}, status=codigo)


def json_404(request, exception=None):
    from django.views.defaults import page_not_found
    if request.path.startswith('/api/'):
        return _json(404, MENSAJES[404])
    return page_not_found(request, exception)


def json_500(request):
    from django.views.defaults import server_error
    if request.path.startswith('/api/'):
        return _json(500, 'Error interno del servidor.')
    return server_error(request)
