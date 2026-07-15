from graphene_django import DjangoObjectType
import graphene
from django.contrib.auth.models import User, Group
from .models import Server, YAMLConfig, ConfigurationItem

class UserGraphQLModel(DjangoObjectType):
    class Meta:
        model = User


class ServerGraphQLModel(DjangoObjectType):
    class Meta:
        model = Server

class ConfigurationItemGraphQLModel(DjangoObjectType):
    class Meta:
        model = ConfigurationItem

class YAMLConfigGraphQLModel(DjangoObjectType):
    class Meta:
        model = YAMLConfig

class GroupGraphQLModel(DjangoObjectType):
    class Meta:
        model = Group

class GroupInput(graphene.InputObjectType):  
    id = graphene.ID()
    name = graphene.String()

class UserInput(graphene.InputObjectType):  
    id = graphene.ID()
    username = graphene.String()
    email = graphene.String()
    groups = graphene.List(GroupInput)





class CreateUser(graphene.Mutation):  
    class Arguments:
        input = UserInput(required=True)

    ok = graphene.Boolean()
    user = graphene.Field(UserGraphQLModel)

    @staticmethod
    def mutate(root, info, input=None):
        ok = True
        user_instance = User(username=input.username,email=input.email)
        user_instance.save()
        return CreateUser(ok=ok, user=user_instance)

class UpdateUser(graphene.Mutation):  
    class Arguments:
        id = graphene.Int(required=True)
        input = UserInput(required=True)

    ok = graphene.Boolean()
    user = graphene.Field(UserGraphQLModel)

    @staticmethod
    def mutate(root, info, id, input=None):
        ok = False
        user_instance = User.objects.get(pk=id)
        if user_instance:
            ok = True
            user_instance.username = input.username
            user_instance.email = input.email
            user_instance.save()
            return UpdateUser(ok=ok, user=user_instance)
        return UpdateUser(ok=ok, user=None)

class DeleteUser(graphene.Mutation):  
    class Arguments:
        id = graphene.Int(required=True)

    ok = graphene.Boolean()
    user = graphene.Field(UserGraphQLModel)

    @staticmethod
    def mutate(root, info, id, input=None):
        ok = False
        user_instance = User.objects.get(pk=id)
        if user_instance:
            ok = True
            user_instance.delete()
            return DeleteUser(ok=ok)
        return DeleteUser(ok=ok)

class Mutation(graphene.ObjectType):  
    create_user = CreateUser.Field()
    update_user = UpdateUser.Field()
    delete_user = DeleteUser.Field()

class Query(graphene.ObjectType):
    users = graphene.List(UserGraphQLModel)
    user = graphene.List(UserGraphQLModel,id=graphene.String())
    groups = graphene.List(GroupGraphQLModel)
    admins = graphene.List(UserGraphQLModel)
    servers = graphene.List(ServerGraphQLModel)
    configurationitems = graphene.List(ConfigurationItemGraphQLModel)
    yamlconfigs = graphene.List(YAMLConfigGraphQLModel)

    def resolve_servers(self, info):
        return Server.objects.all()

    def resolve_configurationitems(self,info):
        return ConfigurationItem.objects.all()

    def resolve_yamlconfigs(self,info):
        return YAMLConfig.objects.all()

    def resolve_users(self, info):
        return User.objects.all()

    def resolve_admins(self,info):
        return User.objects.filter(is_superuser=True)

    def resolve_groups(self,info):
        return Group.objects.all()


    def resolve_configurationitem(self,info,**kwargs):
        id = kwargs.get('id')

        if id is not None:
            return ConfigurationItem.objects.get(id=id)
        return None


    def resolve_user(self, info, **kwargs):
        id = kwargs.get('id')

        if id is not None:
            query = "select id,username, last_login, is_staff,is_superuser,password from auth_user where id='%s'" %id
            user = User.objects.raw(query)
            return user

        return None

schema = graphene.Schema(query=Query,mutation=Mutation)
