from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from blog.models import Articulo, Categoria
from destinos.models import Continente, Destino
from travelers.models import Viajero


class ApiBase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('crear_perfiles', verbosity=0)
        for n, g in (('adm', 'Administrador'), ('sup', 'Supervisor'), ('ayu', 'Administrativo')):
            u = User.objects.create_user(n, password='Clave12345!')
            u.groups.add(Group.objects.get(name=g))
        cls.cat = Categoria.objects.create(nombre='IA')
        cls.art = Articulo.objects.create(titulo='Titulo largo', categoria=cls.cat, autor='A',
                                          fecha=timezone.localdate(), resumen='r', contenido='c' * 50)
        cont = Continente.objects.create(nombre='Asia')
        cls.dest = Destino.objects.create(slug='kioto', nombre='Kioto', pais='Japón', continente=cont,
                                          precio_clp=900000, duracion_dias=7, descripcion='d')
        cls.viajero = Viajero.objects.create(nombre='Ana Pérez', correo='ana@test.cl')

    def login(self, user):
        r = self.client.post('/api/token/', {'username': user, 'password': 'Clave12345!'}, format='json')
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])


class AutenticacionTests(ApiBase):
    def test_sin_token_401_json(self):
        r = self.client.get('/api/blog/articulos/')
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()['error']['codigo'], 401)

    def test_credenciales_malas_401(self):
        r = self.client.post('/api/token/', {'username': 'adm', 'password': 'x'}, format='json')
        self.assertEqual(r.status_code, 401)

    def test_refresh(self):
        r = self.client.post('/api/token/', {'username': 'adm', 'password': 'Clave12345!'}, format='json')
        r2 = self.client.post('/api/token/refresh/', {'refresh': r.data['refresh']}, format='json')
        self.assertEqual(r2.status_code, 200)
        self.assertIn('access', r2.data)

    def test_ruta_inexistente_404_json(self):
        r = self.client.get('/api/no-existe/')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json()['error']['codigo'], 404)


class RolesTests(ApiBase):
    def test_admin_ve_todo(self):
        self.login('adm')
        a = self.client.get(f'/api/blog/articulos/{self.art.pk}/').json()
        d = self.client.get(f'/api/destinos/destinos/{self.dest.pk}/').json()
        v = self.client.get(f'/api/viajes/viajeros/{self.viajero.pk}/').json()
        self.assertIn('contenido', a)
        self.assertIn('precio_clp', d)
        self.assertEqual(v['correo'], 'ana@test.cl')

    def test_usuario_no_ve_datos_sensibles(self):
        self.login('ayu')
        a = self.client.get(f'/api/blog/articulos/{self.art.pk}/').json()
        d = self.client.get(f'/api/destinos/destinos/{self.dest.pk}/').json()
        v = self.client.get(f'/api/viajes/viajeros/{self.viajero.pk}/').json()
        self.assertNotIn('contenido', a)
        self.assertNotIn('precio_clp', d)
        self.assertNotIn('correo', v)

    def test_usuario_no_puede_borrar_403(self):
        self.login('ayu')
        r = self.client.delete(f'/api/blog/articulos/{self.art.pk}/')
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json()['error']['codigo'], 403)

    def test_supervisor_no_borra_pero_crea(self):
        self.login('sup')
        self.assertEqual(self.client.delete(f'/api/destinos/destinos/{self.dest.pk}/').status_code, 403)
        r = self.client.post('/api/blog/categorias/', {'nombre': 'Nueva'}, format='json')
        self.assertEqual(r.status_code, 201)


class CrudTests(ApiBase):
    def test_crud_articulo(self):
        self.login('adm')
        datos = {'titulo': 'Un titulo valido', 'categoria': self.cat.pk, 'autor': 'Brian',
                 'fecha': '2026-11-01', 'resumen': 'res', 'contenido': 'texto'}
        r = self.client.post('/api/blog/articulos/', datos, format='json')
        self.assertEqual(r.status_code, 201)
        pk = r.data['id']
        self.assertEqual(self.client.put(f'/api/blog/articulos/{pk}/', {**datos, 'autor': 'Otro'}, format='json').status_code, 200)
        self.assertEqual(self.client.delete(f'/api/blog/articulos/{pk}/').status_code, 204)
        self.assertEqual(self.client.get(f'/api/blog/articulos/{pk}/').status_code, 404)

    def test_validacion_400(self):
        self.login('adm')
        r = self.client.post('/api/blog/articulos/', {'titulo': 'ab'}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertIn('titulo', r.json()['error']['detalle'])

    def test_categoria_con_articulos_no_se_borra(self):
        self.login('adm')
        r = self.client.delete(f'/api/blog/categorias/{self.cat.pk}/')
        self.assertEqual(r.status_code, 400)

    def test_destino_precio_invalido(self):
        self.login('adm')
        r = self.client.post('/api/destinos/destinos/', {'slug': 'x', 'nombre': 'X', 'pais': 'P',
            'continente': self.dest.continente_id, 'precio_clp': 0, 'duracion_dias': 3, 'descripcion': 'd'}, format='json')
        self.assertEqual(r.status_code, 400)


class TransaccionTests(ApiBase):
    def _datos(self, dias=10, personas=2):
        return {'viajero': self.viajero.pk, 'destino': self.dest.pk,
                'fecha_viaje': str(timezone.localdate() + timedelta(days=dias)), 'cantidad_personas': personas}

    def test_reserva_calcula_total_y_rechaza_duplicado(self):
        self.login('adm')
        r = self.client.post('/api/operaciones/reservas-destino/', self._datos(), format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['total_clp'], 1800000)
        r2 = self.client.post('/api/operaciones/reservas-destino/', self._datos(), format='json')
        self.assertEqual(r2.status_code, 400)

    def test_fecha_pasada_400(self):
        self.login('adm')
        r = self.client.post('/api/operaciones/reservas-destino/', self._datos(dias=-2), format='json')
        self.assertEqual(r.status_code, 400)

    def test_usuario_no_ve_total(self):
        self.login('adm')
        self.client.post('/api/operaciones/reservas-destino/', self._datos(), format='json')
        self.login('ayu')
        r = self.client.get('/api/operaciones/reservas-destino/').json()
        self.assertNotIn('total_clp', r['results'][0])


class RestaurantesCursosTests(ApiBase):
    def test_restaurante_y_curso_por_rol(self):
        from restaurantes.models import Restaurante, TipoCocina
        from cursos.models import Area, Curso
        tc = TipoCocina.objects.create(nombre='Chilena')
        r = Restaurante.objects.create(slug='r', nombre='R', tipo_cocina=tc, ciudad='La Serena',
                                       direccion='Calle 1', calificacion=4.5, descripcion='d')
        ar = Area.objects.create(nombre='Web')
        c = Curso.objects.create(titulo='Django', area=ar, instructor='X', duracion_horas=10,
                                 precio_clp=5000, descripcion='d')
        self.login('adm')
        self.assertIn('direccion', self.client.get(f'/api/restaurantes/restaurantes/{r.pk}/').json())
        self.assertIn('precio_clp', self.client.get(f'/api/cursos/cursos/{c.pk}/').json())
        self.login('ayu')
        self.assertNotIn('direccion', self.client.get(f'/api/restaurantes/restaurantes/{r.pk}/').json())
        self.assertNotIn('precio_clp', self.client.get(f'/api/cursos/cursos/{c.pk}/').json())
        self.assertEqual(self.client.delete(f'/api/cursos/cursos/{c.pk}/').status_code, 403)
        self.login('adm')
        self.assertEqual(self.client.post('/api/restaurantes/restaurantes/', {
            'slug': 'x', 'nombre': 'X', 'tipo_cocina': tc.pk, 'ciudad': 'c', 'direccion': 'd',
            'rango_precio': '$', 'calificacion': '9.0', 'descripcion': 'd'}, format='json').status_code, 400)
