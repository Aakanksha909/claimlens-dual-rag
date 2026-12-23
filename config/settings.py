import os
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent.parent
DEBUG=os.getenv('DJANGO_DEBUG','1')=='1'
SECRET_KEY=os.getenv('DJANGO_SECRET_KEY') or ('claimlens-local-demo-not-for-deployment' if DEBUG else '')
if not SECRET_KEY: raise RuntimeError('Set DJANGO_SECRET_KEY when DJANGO_DEBUG=0')
ALLOWED_HOSTS=[x.strip() for x in os.getenv('DJANGO_ALLOWED_HOSTS','localhost,127.0.0.1').split(',') if x.strip()]
INSTALLED_APPS=['django.contrib.contenttypes','django.contrib.staticfiles','rest_framework','claimlens']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='config.urls'
WSGI_APPLICATION='config.wsgi.application'
RUNTIME_DIR = Path(os.getenv(
    "CLAIMLENS_RUNTIME", str(BASE_DIR / "runtime")
))
RUNTIME_DIR.mkdir(parents=True, exist_ok=True)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": RUNTIME_DIR / "django.sqlite3",
    }
}
SESSION_ENGINE='django.contrib.sessions.backends.signed_cookies'
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE='Lax'
SESSION_COOKIE_SECURE=not DEBUG
CSRF_COOKIE_SECURE=not DEBUG
CSRF_COOKIE_SAMESITE='Lax'
SESSION_COOKIE_AGE=86400
LANGUAGE_CODE='en-in'
TIME_ZONE='Asia/Kolkata'
USE_TZ=True
STATIC_URL='/static/'
STATIC_ROOT=BASE_DIR/'runtime'/'static'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
TEMPLATES=[]
REST_FRAMEWORK={'DEFAULT_AUTHENTICATION_CLASSES':[], 'DEFAULT_PERMISSION_CLASSES':['rest_framework.permissions.AllowAny'],'UNAUTHENTICATED_USER':None,'DEFAULT_RENDERER_CLASSES':['rest_framework.renderers.JSONRenderer'],'DEFAULT_PARSER_CLASSES':['rest_framework.parsers.JSONParser']}
DATA_UPLOAD_MAX_MEMORY_SIZE=16384
SECURE_CONTENT_TYPE_NOSNIFF=True
X_FRAME_OPTIONS='DENY'

# GitHub Codespaces development configuration
if os.getenv("CODESPACE_NAME"):
    codespace_host = (
        f"{os.environ['CODESPACE_NAME']}-8000."
        f"{os.environ['GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN']}"
    )
    ALLOWED_HOSTS.append(codespace_host)
    CSRF_TRUSTED_ORIGINS = [f"https://{codespace_host}"]