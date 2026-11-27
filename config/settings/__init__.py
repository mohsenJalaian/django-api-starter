import os

environment = os.getenv('DJANGO_ENV', 'development').lower()

if environment == 'production':
    from .production import *
elif environment == 'development':
    from .development import *
else:
    raise RuntimeError(
        f'Unknown DJANGO_ENV: {environment}'
    )