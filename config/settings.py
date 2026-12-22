SECRET_KEY = 'local-demonstration-only'
INSTALLED_APPS = ['demonstrations']
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'
