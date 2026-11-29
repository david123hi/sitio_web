from rest_framework.permissions import DjangoModelPermissions
from cuentas.roles import ADMINISTRADOR, rol_de

class PermisosPorRol(DjangoModelPermissions):
    """GET exige permiso 'view'; POST 'add'; PUT/PATCH 'change'; DELETE 'delete'.
    Los permisos vienen de los grupos Administrador / Supervisor / Administrativo."""
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': [],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }

def es_admin(request):
    return rol_de(request.user) == ADMINISTRADOR
