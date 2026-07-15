# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.contrib import admin

from .models import YAMLConfig, Server, ConfigurationItem
# Register your models here.


admin.site.register(YAMLConfig)
admin.site.register(Server)
admin.site.register(ConfigurationItem)
