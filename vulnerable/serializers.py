# -*- coding: utf-8 -*-
from django.contrib.auth.models import User, Group
from rest_framework import serializers
from .models import YAMLConfig, ConfigurationItem, Server

class UserSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = ('id','url', 'username', 'email', 'groups')


class ServerSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Server
        fields = ('id','ip', 'username', 'password', 'OS')


class ConfigurationItemSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = ConfigurationItem
        fields = ('id','name','value')

class YAMLConfigSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = YAMLConfig
        fields = ('id','config')


class GroupSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Group
        fields = ('url', 'name')
