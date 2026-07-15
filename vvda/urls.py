# -*- coding: utf-8 -*-
"""vvda URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/1.11/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  url(r'^$', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  url(r'^$', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.conf.urls import url, include
    2. Add a URL to urlpatterns:  url(r'^blog/', include('blog.urls'))
"""
from django.conf.urls import url, include
from django.contrib import admin
from filebrowser.sites import site
from django.conf import settings
from django.conf.urls.static import static
from django_jinja import views as jinjaviews
from vulnerable import views as vulnviews
from rest_framework import routers
from graphene_django.views import GraphQLView
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import views as auth_views
import os
from rest_framework_swagger.views import get_swagger_view

from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

router = routers.DefaultRouter()
router.register(r'users', vulnviews.UserViewSet)
router.register(r'groups', vulnviews.GroupViewSet)
router.register(r'configurationitems',vulnviews.ConfigurationItemViewSet)
router.register(r'server', vulnviews.ServerViewSet)
router.register(r'yamlconfigs', vulnviews.YAMLConfigViewSet)


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_ROOT = os.path.join(BASE_DIR,"static/")

api_schema_view = get_swagger_view(title='VVDA API')

schema_view = get_schema_view(
   openapi.Info(
      title="VVDA API",
      default_version='v1',
      description="Test description",
      terms_of_service="http://localhost",
      contact=openapi.Contact(email="student@example.com"),
      license=openapi.License(name="BSD License"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)


urlpatterns = [
    url(r'^$',vulnviews.index,name='index'),
    url(r'^api/swagger$',api_schema_view),
    url(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    url(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    url(r'^redoc/$', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    #url(r'^docs/', include('rest_framework_swagger.urls')),
    url(r'^registeruser/$', vulnviews.registeruser, name='registeruser'),
    url(r'^login/$', auth_views.login,{'template_name': 'login.html'} ,name='login'),
    url(r'^accounts/login/$', auth_views.login,{'template_name': 'login.html'} ,name='login'),
    url(r'^logout/$', auth_views.logout,{'next_page': '/'}, name='logout'),
    url(r'^userquery/$',vulnviews.userquery,name='userquery'),
    url(r'^jwtquery/$',vulnviews.user_token_lookup,name='user_token_lookup'),
    url(r'^userquery2/$',vulnviews.userquery2,name='userquery2'),
    url(r'^userprocesses/$',vulnviews.userprocesses,name='userprocesses'),
    url(r'^network_troubleshooter/$',vulnviews.network_troubleshooter,name='network_troubleshooter'),
    url(r'^mathcalculator/$',vulnviews.mathcalculator,name='mathcalculator'),
    url(r'^verify_token_json/$',vulnviews.verify_token_json,name='verify_token_json'),
    url(r'^verify_token/$',vulnviews.verify_token,name='verify_token'),
    url(r'^yaml_config_parser/$',vulnviews.yaml_config_parser,name='yaml_config_parser'),
    url(r'^secure_file_downloader/$',vulnviews.secure_file_downloader,name='secure_file_downloader'),
    url(r'^check_tasks/$',vulnviews.check_tasks,name='check_tasks'),
    url(r'^api/v1/api-auth/',include('rest_framework.urls', namespace='rest_framework')),
#### REST API
    url(r'^api/v1/',include(router.urls)),
    url(r'^api/v1/users_list/',vulnviews.users_list,name='users_list'),
    url(r'^api/v1/servers_list/',vulnviews.servers_list,name='servers_list'),
    url(r'^api/v1/yamlconfigs_list/',vulnviews.yamlconfig_list,name='yamlconfig_list'),
    url(r'^api/v1/configurationitems_list/',vulnviews.configurationitems_list,name='configurationitems_list'),
    url(r'^api/v1/user_detail/(?P<id>.+)/',vulnviews.user_detail,name='user_detail'),
    url(r'^api/v1/server_detail/(?P<id>.+)/',vulnviews.server_detail,name='server_detail'),
    url(r'^api/v1/yamlconfig_detail/(?P<id>.+)/',vulnviews.yamlconfig_detail,name='yamlconfig_detail'),
    url(r'^api/v1/verify_token/',vulnviews.verify_token_api,name='verify_token_api'),
### GraphQL
    url(r'^graphql', csrf_exempt(GraphQLView.as_view(graphiql=True))),
### Websockets
    url(r'^check_your_hash',vulnviews.websocket_test,name="websocket_test"),
### cache security
    url(r'^your_info',vulnviews.your_info,name="your_info"),
    url(r'^your_info_private',vulnviews.your_info_private,name="your_info_private"),

    url(r'^admin/filebrowser/', site.urls),
    url(r'^grappelli/', include('grappelli.urls')),
    url(r'^admin/', admin.site.urls),
    url(r'^media/filebrowser/private/(?P<filename>.+)',vulnviews.download_admin_file,name='download_admin_file'),
    url(r'^o/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    url(r'^api/hello', vulnviews.ApiEndpoint.as_view()),
    url(r'^secret$', vulnviews.secret_page.as_view())
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + static(settings.STATIC_URL, document_root=STATIC_ROOT) 
handler400 = jinjaviews.BadRequest.as_view()
handler403 = jinjaviews.PermissionDenied.as_view()
handler404 = jinjaviews.PageNotFound.as_view()
handler500 = jinjaviews.ServerError.as_view()

