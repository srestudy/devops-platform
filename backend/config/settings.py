"""
DevOps Platform - Django Settings
"""

from pathlib import Path
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-devops-platform-secret-key-2024'

DEBUG = True

ALLOWED_HOSTS = ['*']

# 自定义用户模型
AUTH_USER_MODEL = 'system.User'

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # 第三方
    'rest_framework',
    'rest_framework_simplejwt',
    'django_filters',
    'corsheaders',
    
    # 业务应用
    'apps.system',
    'apps.jenkins',
    'apps.repository',
    'apps.cicd',
    'apps.cmdb',
    'apps.deploy',
    'apps.tests',
    'apps.alert',
    'apps.quality',
    'apps.cost',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    
    # 自定义中间件
    'apps.system.middlewares.IPWhitelistMiddleware',
    'apps.system.middlewares.OperationLogMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Database - 默认SQLite，生产环境切PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

# Static & Media
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'static'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# =============================================================================
# DRF 配置
# =============================================================================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'common.pagination.StandardPagination',
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'common.renderers.CustomJSONRenderer',
    ],
    'EXCEPTION_HANDLER': 'common.exceptions.custom_exception_handler',
}

# =============================================================================
# JWT 配置
# =============================================================================
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
}

# =============================================================================
# CORS 配置
# =============================================================================
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = [
    '*',
    'content-type',
    'authorization',
    'x-requested-with',
]

# =============================================================================
# Redis 配置
# =============================================================================
import os

def _env(key, default=None, cast=None):
    """获取环境变量"""
    value = os.environ.get(key, default)
    if value is None:
        return default
    if cast:
        try:
            return cast(value)
        except (ValueError, TypeError):
            return default
    return value

# Redis 模式: single | sentinel | cluster
REDIS_MODE = _env('REDIS_MODE', 'single')

# 单机模式配置
REDIS_HOST = _env('REDIS_HOST', '127.0.0.1')
REDIS_PORT = _env('REDIS_PORT', 6379, int)
REDIS_DB = _env('REDIS_DB', 0, int)
REDIS_PASSWORD = _env('REDIS_PASSWORD', None)

# Sentinel 模式配置
REDIS_SENTINELS = _env('REDIS_SENTINELS', '')  # 格式: "host1:port1,host2:port2"
REDIS_SENTINEL_SERVICE_NAME = _env('REDIS_SENTINEL_SERVICE_NAME', 'mymaster')

# Cluster 模式配置
REDIS_CLUSTER_NODES = _env('REDIS_CLUSTER_NODES', '')  # 格式: "host1:port1,host2:port2"

# Redis 连接池配置
REDIS_MAX_CONNECTIONS = _env('REDIS_MAX_CONNECTIONS', 20, int)
REDIS_SOCKET_TIMEOUT = _env('REDIS_SOCKET_TIMEOUT', 5, int)
REDIS_SOCKET_CONNECT_TIMEOUT = _env('REDIS_SOCKET_CONNECT_TIMEOUT', 5, int)


def get_redis_url():
    """获取Redis连接URL"""
    if REDIS_PASSWORD:
        return f"redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
    return f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"


CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': get_redis_url(),
    }
}

# =============================================================================
# Celery 配置
# =============================================================================
CELERY_BROKER_URL = get_redis_url().replace(f'/{REDIS_DB}', '/1')
CELERY_RESULT_BACKEND = get_redis_url().replace(f'/{REDIS_DB}', '/2')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
CELERY_ENABLE_UTC = True

# =============================================================================
# 日志配置
# =============================================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'maxBytes': 1024 * 1024 * 10,  # 10MB
            'backupCount': 10,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
        'apps': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}

# 创建日志目录
import os
os.makedirs(BASE_DIR / 'logs', exist_ok=True)
