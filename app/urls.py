from django.contrib import admin
from django.urls import path, include

from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="Investmoney API",
        default_version='v1',
        description="Gestão de contrato e analise de crédito",
        terms_of_service="#",
        contact=openapi.Contact(email="contato@investmoneysa.com.br"),
        license=openapi.License(name="Licença BSD"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('authentication.urls')),
    path('api/v1/', include('drawee.urls')),
    path('api/v1/', include('assignor.urls')),
    path('api/v1/', include('file_manager.urls')),
    path('api/v1/', include('messages.urls')),
    path('api/v1/', include('contracts.urls')),
    path('api/v1/', include('billing.urls')),
    path('api/v1/', include('geolocalization.urls')),
    path('api/v1/', include('inquiries.urls')),
    path('api/v1/', include('dashboard.urls')),
    # DOCS API
    path('', schema_view.with_ui('swagger', cache_timeout=0),
         name='schema-swagger-ui'),
    path('api/docs/', schema_view.with_ui('redoc',
         cache_timeout=0), name='schema-redoc'),

]
