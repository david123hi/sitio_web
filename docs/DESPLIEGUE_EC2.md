# Despliegue de la API en EC2 (Amazon Linux)

```bash
ssh -i clave.pem ec2-user@34.237.28.226
cd /var/www/negocio && source venv/bin/activate     # ajusta a tu carpeta/venv
git pull origin main
pip install -r requirements.txt
python manage.py migrate                 # crea tablas del token blacklist
python manage.py crear_perfiles          # actualiza permisos (incluye operaciones)
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn && sudo systemctl restart nginx
```
`.env` en el servidor: `DEBUG=False`, `ALLOWED_HOSTS=34.237.28.226`, `DB_ENGINE=django.db.backends.mysql` y credenciales de la BD.
Crear un usuario Administrador: `python manage.py createsuperuser`; para Supervisor/Administrativo, crear el usuario y asignarle el grupo (pantalla de usuarios del sitio).
Prueba: `http://34.237.28.226/api/docs/`
