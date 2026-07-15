# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from .forms import RegisterForm
from django.shortcuts import render
from django.contrib.auth import login,authenticate
from django.http import HttpResponse, HttpResponseRedirect,JsonResponse
from django.contrib.auth.models import User
import subprocess
import os
import pickle
import base64
import jsonpickle
import yaml
import urllib
import urllib2
from django.contrib.auth.decorators import login_required, user_passes_test
from django.conf import settings
import pymongo
# Create your views here.

from rest_framework import status
from rest_framework.decorators import api_view
from django.contrib.auth.models import User, Group
from rest_framework import viewsets
from .serializers import UserSerializer, GroupSerializer,YAMLConfigSerializer,ConfigurationItemSerializer,ServerSerializer
from rest_framework.renderers import JSONRenderer
from rest_framework.parsers import JSONParser
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers,vary_on_cookie
from django.views.decorators.cache import cache_control,never_cache
from .models import Server, ConfigurationItem, YAMLConfig
from oauth2_provider.views.generic import ProtectedResourceView
import jwt


class ServerViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    query = "select * from vulnerable_server"
    queryset = Server.objects.raw(query)

    #queryset = User.objects.all().order_by('-date_joined')
    serializer_class = ServerSerializer

class YAMLConfigViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    query = "select * from vulnerable_yamlconfig"
    queryset = YAMLConfig.objects.raw(query)

    #queryset = User.objects.all().order_by('-date_joined')
    serializer_class = YAMLConfigSerializer



class ConfigurationItemViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    query = "select * from vulnerable_configurationitem"
    queryset = ConfigurationItem.objects.raw(query)

    #queryset = User.objects.all().order_by('-date_joined')
    serializer_class = ConfigurationItemSerializer





def user_token_lookup(request):
    try:
        token = request.GET.get('token')
        decoded = jwt.decode(token,verify=False)
        id = decoded['id']
        query = "select id,username, last_login, is_staff,is_superuser,password from auth_user where id='%s'" %id
        user = User.objects.raw(query)

        return render(request,'jwtquery.html',{'userobject': user})
    except Exception as e:
        print e
        return render(request,'jwtquery.html',{'error': e})
@csrf_exempt
def configurationitems_list(request):
    """
    List all config items, or create a new one.
    """
    if request.method == 'GET':
        items = ConfigurationItem.objects.all()
        serializer = ConfigurationItemSerializer(items, many=True,context={'request': request})
        return JsonResponse(serializer.data, safe=False)

    elif request.method == 'POST':
        if True:#if request.user.is_superuser:
            data = JSONParser().parse(request)
            serializer = ConfigurationItemSerializer(data=data,context={'request': request})
            if serializer.is_valid():
                serializer.save()
                return JsonResponse(serializer.data, status=status.HTTP_201_CREATED)
            return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return JsonResponse(status=status.HTTP_403_FORBIDDEN)


@csrf_exempt
def servers_list(request):
    """
    List all server items, or create a new one.
    """
    if request.method == 'GET':
        servers = Server.objects.all()
        serializer = ServerSerializer(servers, many=True,context={'request': request})
        return JsonResponse(serializer.data, safe=False)

    elif request.method == 'POST':
        if True:#if request.user.is_superuser:
            data = JSONParser().parse(request)
            serializer = ServerSerializer(data=data,context={'request': request})
            if serializer.is_valid():
                serializer.save()
                return JsonResponse(serializer.data, status=status.HTTP_201_CREATED)
            return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return JsonResponse(status=status.HTTP_403_FORBIDDEN)


@csrf_exempt
def yamlconfig_list(request):
    """
    List all yaml config items, or create a new one.
    """
    if request.method == 'GET':
        yamlconfigs = YAMLConfig.objects.all()
        serializer = YAMLConfigSerializer(yamlconfigs, many=True,context={'request': request})
        return JsonResponse(serializer.data, safe=False)

    elif request.method == 'POST':
        if True:#if request.user.is_superuser:
            data = JSONParser().parse(request)
            serializer = YAMLConfigSerializer(data=data,context={'request': request})
            if serializer.is_valid():
                serializer.save()
                return JsonResponse(serializer.data, status=status.HTTP_201_CREATED)
            return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return JsonResponse(status=status.HTTP_403_FORBIDDEN)



@csrf_exempt
def users_list(request):
    """
    List all users, or create a new user.
    """
    if request.method == 'GET':
        users = User.objects.all()
        serializer = UserSerializer(users, many=True,context={'request': request})
        return JsonResponse(serializer.data, safe=False)

    elif request.method == 'POST':
        if True:#if request.user.is_superuser:
            data = JSONParser().parse(request)
            serializer = UserSerializer(data=data,context={'request': request})
            if serializer.is_valid():
                serializer.save()
                return JsonResponse(serializer.data, status=status.HTTP_201_CREATED)
            return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return JsonResponse(status=status.HTTP_403_FORBIDDEN)

@csrf_exempt
@api_view(['GET', 'PUT', 'DELETE','PATCH'])
def yamlconfig_detail(request, id):
    """
    Retrieve, update or delete a yamlconfig.
    """
    try:
        query = "select * from vulnerable_yamlconfig where id='%s'" %id
        yamlconfig = YAMLConfig.objects.raw(query)[0]
    except YAMLConfig.DoesNotExist:
        return HttpResponse(status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return HttpResponse(e)

    if request.method == 'GET':
        serializer = YAMLConfigSerializer(yamlconfig,context={'request': request})
        return JsonResponse(serializer.data)

    elif request.method == 'PUT':
        data = JSONParser().parse(request)
        serializer = YAMLConfigSerializer(yamlconfig, data=data,context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'PATCH':
        data = JSONParser().parse(request)
        serializer = YAMLConfigSerializer(yamlconfig, data=data,context={'request': request},partial=True)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        yamlconfig.delete()
        return HttpResponse(status=status.HTTP_204_NO_CONTENT)
    else:
        return HttpResponse(status=status.HTTP_405_METHOD_NOT_ALLOWED)



@csrf_exempt
@api_view(['GET', 'PUT', 'DELETE','PATCH'])
def server_detail(request, id):
    """
    Retrieve, update or delete a server.
    """
    try:
        query = "select * from vulnerable_server where id='%s'" %id
        server = Server.objects.raw(query)[0]
    except Server.DoesNotExist:
        return HttpResponse(status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return HttpResponse(e)

    if request.method == 'GET':
        serializer = ServerSerializer(server,context={'request': request})
        return JsonResponse(serializer.data)

    elif request.method == 'PUT':
        data = JSONParser().parse(request)
        serializer = ServerSerializer(server, data=data,context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'PATCH':
        data = JSONParser().parse(request)
        serializer = ServerSerializer(server, data=data,context={'request': request},partial=True)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        server.delete()
        return HttpResponse(status=status.HTTP_204_NO_CONTENT)
    else:
        return HttpResponse(status=status.HTTP_405_METHOD_NOT_ALLOWED)


@csrf_exempt
@api_view(['GET', 'PUT', 'DELETE','PATCH'])
def user_detail(request, id):
    """
    Retrieve, update or delete a user.
    """
    try:
        query = "select id,username, last_login, is_staff,is_superuser,password from auth_user where id='%s'" %id
        user = User.objects.raw(query)[0]
    except User.DoesNotExist:
        return HttpResponse(status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return HttpResponse(e)

    if request.method == 'GET':
        serializer = UserSerializer(user,context={'request': request})
        return JsonResponse(serializer.data)

    elif request.method == 'PUT':
        data = JSONParser().parse(request)
        serializer = UserSerializer(user, data=data,context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'PATCH':
        data = JSONParser().parse(request)
        serializer = UserSerializer(user, data=data,context={'request': request},partial=True)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        user.delete()
        return HttpResponse(status=status.HTTP_204_NO_CONTENT)
    else:
        return HttpResponse(status=status.HTTP_405_METHOD_NOT_ALLOWED)

class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    query = "select id,username, last_login, is_staff,is_superuser,password from auth_user"
    queryset = User.objects.raw(query)

    #queryset = User.objects.all().order_by('-date_joined')
    serializer_class = UserSerializer


class GroupViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows groups to be viewed or edited.
    """
    queryset = Group.objects.all()
    serializer_class = GroupSerializer


def registeruser(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request,user)
            return HttpResponseRedirect("/")
        else:
            print "ERROR: "
            print form.errors

    else:
        form = RegisterForm()
    print "in register"
    return render(request,'registeruser.html',{'form': form})





def userquery(request):
    try:
######vuln: SQL injection due to raw query
######ref: https://docs.djangoproject.com/en/1.11/topics/db/sql/
        username = request.GET.get('username')

        query = "select id,username, last_login, is_staff,is_superuser,password from auth_user where username='%s'" %username
        user = User.objects.raw(query)

        print user
	
        return render(request,'userquery.html',{'userobject': user[0]})
        #return HttpResponse(user)
    except Exception as e:
        print e
        return render(request,'userquery.html',{'error': e})
    return HttpResponse("Wrong call")


def userquery2(request):
    try:
######vuln: SQL injection due to extra() function query
######ref:https://docs.djangoproject.com/en/1.11/ref/models/querysets/#django.db.models.query.QuerySet.extra
        username = request.GET.get('username')
        query = "select id,username, last_login, is_staff,is_superuser from auth_user where username='%s'" %username
        user = User.objects.extra(where=["username='%s'" %username])
        return render(request,'userquery.html',{'userobject': user[0]})
    except Exception as e:
        print e
        return render(request,'userquery.html',{'error': e})
    return HttpResponse("Wrong call")
def userprocesses(request):
    username = request.GET.get('username')
    command = "echo q | htop -u %s | aha --black --line-fix" %username
    print "username"
    print username
    output = subprocess.Popen(command, shell=True,stdout=subprocess.PIPE,env=dict(os.environ, COLUMNS="400"))
    out,err = output.communicate()
    out = out.replace('\n','</br>')
    return HttpResponse(out)

def mathcalculator(request):
    from jinja2 import Environment, BaseLoader 
    expression = request.GET.get('expression')
######vuln: server side template injection
######ref: https://pequalsnp-team.github.io/cheatsheet/flask-jinja2-ssti
######ref: https://github.com/swisskyrepo/PayloadsAllTheThings/tree/master/Server%20Side%20Template%20injections#jinja2
######ref: https://portswigger.net/blog/server-side-template-injection
    global body
    string = body %expression
    #string = 'result: {{%s}}' %expression
    template = Environment(loader=BaseLoader).from_string(string)
    data = template.render(user=request.user)
    print expression
    return HttpResponse(data)


@csrf_exempt
@api_view(['POST'])
def verify_token_api(request):
    if request.method == "POST":
        data = JSONParser().parse(request)
        if "token" in data:
            pickled_object = data["token"]
            token = pickle.loads(base64.b64decode(pickled_object))
            if "key" in token and token['key'] == 'exists':
                return JsonResponse({'token':token,'message':'Token is valid.'})
            else:
                return JsonResponse({'message':'Token is invalid.','token':token})

    return JsonResponse({'message':'error, check your data'})


def verify_token(request):

    if request.method == "POST":
        try:
            key = request.POST.get('key')
            print key
######vuln: Insecure pickle deserialization can lead to remote code execution
######ref: https://docs.python.org/3/library/pickle.html
######ref: https://blog.nelhage.com/2011/03/exploiting-pickle/
            token = pickle.loads(base64.b64decode(key))

            if 'key' in token and token['key'] == 'exists':
                return render(request, 'verifytoken.html',{'token':token,'message':'Token is valid.'})

            else:
                return render(request, 'verifytoken.html',{'message':'Token is invalid.','token':token})
        except Exception as e:
            print e
            return render(request, 'verifytoken.html',{'message':e})

    return render(request, 'verifytoken.html',{'message':'Please enter a base64 encoded token'})

def verify_token_json(request):

    if request.method == "POST":
        try:
            key = request.POST.get('key')
            print key
######vuln: Insecure jsonpickle deserialization can lead to remote code execution
######ref: https://jsonpickle.github.io/
######ref: https://versprite.com/blog/application-security/into-the-jar-jsonpickle-exploitation/
            token = jsonpickle.decode(base64.b64decode(key))
            if token['key'] == 'exists':
                return render(request, 'verifyjsontoken.html',{'token':token,'message':'Token is valid.'})
                return HttpResponse("Token is valid")
            return render(request, 'verifyjsontoken.html',{'message':'Token is invalid.'})
        except Exception as e:
            print e
            return render(request, 'verifyjsontoken.html',{'message':e})
            return HttpResponse(e)
    return render(request, 'verifyjsontoken.html',{})

def yaml_config_parser(request):
    if request.method == "POST":
        yamldata = request.POST.get('yamldata')
######vuln: Insecure YAML Deserialization can lead to Remote Code Execution
######ref: https://www.owasp.org/index.php/Deserialization_Cheat_Sheet#Python
######ref: https://en.wikipedia.org/wiki/YAML
        parsed = yaml.load(yamldata)
        print parsed
        return render(request, "yamlparser.html",{'parsed':parsed})

    return render(request,"yamlparser.html",{})

def index(request):
    return render(request,"index.html",{})


@user_passes_test(lambda u: u.is_superuser)
def download_admin_file(request,filename):

    response = HttpResponse(status=200)
    print request.path

    response["Content-Disposition"] = "attachment; filename={0}".format(filename)
    response['X-Accel-Redirect'] = '/protectedMedia/'+filename
    print response
    return response


def network_troubleshooter(request):
    try:
        checkurl = request.GET.get('url')
        if checkurl == None:
            return render(request,'network_troubleshooter.html',{})
        req = urllib2.Request(checkurl)
        req.add_header('User-Agent','Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:65.0) Gecko/20100101 Firefox/65.0')
        res = urllib2.urlopen(req)
        response = res.read()

        response = base64.b64encode(response)

        return render(request,'network_troubleshooter.html',{'response': response})
    except Exception as e:

        return render(request,"network_troubleshooter.html",{'Error':e})


def websocket_test(request):
    return render(request,"ws-test.html",{})


def secure_file_downloader(request):
    filename = request.GET.get('filename')
    
    if filename == '' or filename is None:
        return render(request,"secure_file_downloader.html",{'Error':'File name is empty.'})
    filename = settings.PATH_FILEBROWSER_MEDIA + filename
    try:
        with open(filename) as requested_file:
            response = HttpResponse(requested_file.read(), content_type="application/octet-stream")
            response['Content-Disposition'] = 'inline; filename=' + os.path.basename(filename)
            return response
    except:
        return render(request,"secure_file_downloader.html",{'Error':'No such file exists.'})
    
@login_required
def check_tasks(request):
    task_name = request.GET.get('task_name')
    if task_name == '' or task_name is None:
        return render(request,"check_tasks.html",{})
    client = pymongo.MongoClient('localhost', 27018)
    db = client.collections
    tasks = db.posts.find({"$where": "function() {return (this.task_name == '%s');}"%task_name})
		#{"task_name":task_name})
    if tasks.count() == 0:
        tasks = None


    response = render(request,"check_tasks.html",{'tasks':tasks,'task_name':task_name})
    response['Cache-Control'] = 'no-cache'
    response['Surrogate-Control'] = 'content="ESI/1.0"'
    return response


@cache_page(60 * 5)
def your_info(request):
    user = request.user
    return render(request,"userinfo.html",{'user':user})

from django.utils.cache import patch_vary_headers


@never_cache
@cache_page(60 * 5)
def your_info_private(request):
    user = request.user
    response = render(request,"userinfo.html",{'user':user})
    return response


class ApiEndpoint(ProtectedResourceView):
    def get(self, request, *args, **kwargs):
        return HttpResponse('Hello, OAuth2!')



class secret_page(ProtectedResourceView):
    def get(self, request, *args, **kwargs):
        return HttpResponse('Secret contents!', status=200)


body = """<!DOCTYPE html>
<html>
<head>
	<title>Calculator</title>
	<link rel='stylesheet' href='/static/bootstrap.min.css'>
	<link rel='stylesheet' type='text/css' href='/static/calc.css'>
	<script src='/static/jquery.min.js'></script>
<link href="/static/googlefonts.css" rel="stylesheet" />
<link href="/static/default.css" rel="stylesheet" type="text/css" media="all" />
<link href="/static/fonts.css" rel="stylesheet" type="text/css" media="all" />

<link href="/static/floating.css" rel="stylesheet" type="text/css" media="all" />
<script src="/static/jquery.min.js"></script>
  	

<script>
/******************************************************************************
* Feel free to use this code.  Leave my comments in place please.
* JavaScript Subnet Calculator written by John Thaemltiz
******************************************************************************/

/******************************************************************************
* You can see the use of all the available functions in displayInfo()
*
* All the values are calculated based on only 2 array variables.
*	nAddr = This is your network address.  It's a 4 element array of
*		integers.  Each integer is an octet of the IP Address.
*	nMask = This is your network mask.  Same kind of 4 element array
*		to hold your mask.
*
* That's all you need to calculate the rest of the values you see.
* Note I kick off all the calculations by calling calculateClass('A') onload.
******************************************************************************/

/******************************************************************************
* Declare our network address and mask.
******************************************************************************/
	var nAddr = new Array(10,0,0,0);
	var nMask = new Array(255,0,0,0);
	
/******************************************************************************
* displayInfo() performs calculations and populates our HTML elements.
*
* I declare variables with the result of each calculation I do.  Hence the real
* code, the calculation functions, are not dependent on HTML form elements.
******************************************************************************/
	function displayInfo() {
		try {
			document.getElementById("network").value = nAddr[0]+"."+nAddr[1]+"."+nAddr[2]+"."+nAddr[3];
			document.getElementById("mask").value = nMask[0]+"."+nMask[1]+"."+nMask[2]+"."+nMask[3];
			var wc = wildcardMask(nMask);
			document.getElementById("wildcard").value = wc[0]+"."+wc[1]+"."+wc[2]+"."+wc[3];
			var cidr = octet2cidr(nMask);
			document.getElementById("maskbits").value = cidr;
			document.getElementById("bitmap").value = subnetBitmap(nAddr,nMask);
			document.getElementById("hosts").value = hostCount(nMask);
			var aSubnet = subnetID(nAddr,nMask);
			document.getElementById("subnetID").value = aSubnet[0]+"."+aSubnet[1]+"."+aSubnet[2]+"."+aSubnet[3];
			var aBcast = broadcast(nAddr,wc);
			document.getElementById("broadcast").value = aBcast[0]+"."+aBcast[1]+"."+aBcast[2]+"."+aBcast[3];
			var aStart = startingIP(nAddr,nMask);
			document.getElementById("startIP").value = aStart[0]+"."+aStart[1]+"."+aStart[2]+"."+aStart[3];
			var aEnd = endingIP(nAddr,wc);
			document.getElementById("endIP").value = aEnd[0]+"."+aEnd[1]+"."+aEnd[2]+"."+aEnd[3];
			populateMaskSelect( document.getElementById('maskSelect'), nAddr, nMask[0]+"."+nMask[1]+"."+nMask[2]+"."+nMask[3]);
			populateHostsSelect( document.getElementById('hostsSelect'), nAddr,cidr);
		} catch(e) {
			if( confirm("Error: Debug the stack trace?") ) {
				stackTrace(e);
			}
		}
	}

/******************************************************************************
* These are the real functions that do all the work.  These functions are
* called from displayInfo which then displays the calculated info.
******************************************************************************/
// Returns the wildcard mask from the subnet mask.  The wild card mask is
//	the subnet mask with the bits flipped.  Hence you just need to pass
//	in the subnet mask.
	function wildcardMask(aMask){
		var a = new Array(0,0,0,0);
		for(var i=0;i<4;i++){
			a[i] = 255 - aMask[i];
		}
		return a;
	}
// Calculate the last available ip address in the network and return it as
//	an int array.  This is basically one less than the broadcast address.
//	We need the network address and the wildcard mask for this.
	function endingIP(aNet,aWild){
		// work around int32
		var a = new broadcast(aNet,aWild);
		var d = octet2dec(a);
		d = d-1;
		return dec2octet(d);
	}
// Calculate the broadcast address (the last ip address in the network) and
//	return it as an int array.
//	We need the network address and the wildcard mask for this.
	function broadcast(aNet,aWild){
		// work around int32
		var a = new Array(0,0,0,0);
		for(var i=0;i<4;i++){
			a[i] = aNet[i] | aWild[i];
		}
		return a;
	}
// Calculate the subnet id available address in the network and return it as an
//	int array.  This is basically one more than the network address (subnet ID).
//	We need the network address and the subnet mask for this.
	function startingIP(aNet,aMask){
		var a = subnetID(aNet,aMask);
		var d = octet2dec(a);
		d = d+1;
		return dec2octet(d);
	}
// Calculate the subnet id  (the first address in the network) and return it as an
//	int array.
//	We need the network address and the subnet mask for this.
	function subnetID(aNet,aMask){
		var a = new Array(0,0,0,0);
		for(var i=0;i<4;i++){
			a[i] = aNet[i] & aMask[i];
		}
		return a;
	}
// Count the number of hosts based on a subnet mask
	function hostCount(aMask) {
		var bits = 32 - octet2cidr(aMask);
		// get # of addresses in network and subtract 2
		return Math.pow(2,bits) -2;
	}
// Convert a subnet mask array into CIDR (# of bits) (255.255.255.0 = 24 etc.)
	function octet2cidr(aMask) {
		var mask = octet2dec(aMask);
		// get binary string
		mask = mask.toString(2);
		// return mask length
		return mask.indexOf(0);
	}
// calculate all available bits in and return it as a string.
//	1 and 0 are hard coded by Class as defined by the IEEE
//	n = network mask as defined by Class
//	s = subnet mask based
//	h = available host IP addresses
	function subnetBitmap(aNet,aMask){
		var map = "";
		var i = 0;
		var cidr = octet2cidr(aMask);
		if( aNet[0] >= 1 && aNet[0] <= 126 ) {
			//class A
			map = "0nnnnnnn";
			i = map.length;
		} else if( aNet[0] >= 128 && aNet[0] <= 191 ){
			//class B
			map = "10nnnnnn.nnnnnnnn";
			i = map.length-1;
		} else if( aNet[0] >= 192 && aNet[0] <= 223 ){
			//class C
			map = "110nnnnn.nnnnnnnn.nnnnnnnn";
			i = map.length-2;
		}
		// subnet bits
		while(i < cidr) {
			if(i%%8 == 0) map+=".";
			map += "s";
			i++;
		}
		// host bits
		while(i < 32) {
			if(i%%8 == 0) map+=".";
			map += "h";
			i++;
		}

		return map;
	}
// Convert CIDR to array of 4 ints (Classless Inter Domain Routing)
	function cidr2octet(bits) {
		var bits = parseInt(bits);
		if( bits < 0 | bits > 32 ) {
			alert("Invalid 32 bit DIDR mask.  You entered "+bits);
			return false;
		}
		// make up our mask
		var ones = "11111111111111111111111111111111";
		var mask = parseInt(ones.substring(0,bits),2);
		var shift = 32-bits;
		// poor mans bit shift because javascript uses 32 bit integers
		mask = mask * Math.pow(2,shift);

		return dec2octet(mask);
	}
// Convert our array of 4 ints into a decimal (watch out for 16 bit JS integers here)
	function octet2dec(a){

		// poor mans bit shifting (Int32 issue)
		var d = 0;
		d = d + parseInt(a[0]) * 16777216 ;  //Math.pow(2,24);
		d = d + a[1] * 65536;	  //Math.pow(2,16);
		d = d + a[2] * 256;	   //Math.pow(2,8);
		d = d + a[3];
		return d;
	}
// Convert decimal to our array of 4 ints.
	function dec2octet(d){
		//alert("d="+d+" "+d.toString(2)+"="+d.toString(2).substring(0,8)+"="+parseInt(d.toString(2).substring(0,8),2));
		var zeros = "00000000000000000000000000000000";
		var b = d.toString(2);
		var b = zeros.substring(0,32-b.length) + b;
		var a = new Array(
			parseInt(b.substring(0,8),2)	// 32 bit integer issue (d & 4278190080)/16777216   //Math.pow(2,32) - Math.pow(2,24);
			, (d & 16711680)/65536	  //Math.pow(2,24) - Math.pow(2,16);
			, (d & 65280)/256		 //Math.pow(2,16) - Math.pow(2,8);
			, (d & 255)
			);		  //Math.pow(2,8);
		return a;
	}
// convert decimal to binary string representation
	function dec2bin(d) {
		var b = d.toString(2);
		return b;
	}
// convert binary string to decimal
	function bin2dec(b) {
		return parseInt(b,2);
	}
	function calculateClass( c ) {
		switch(c)
		{
			case "B":
				nAddr = new Array(172,168,0,1);
				nMask = new Array(255,255,0,0);
				break;
			case "C":
				nAddr = new Array(192,168,0,1);
				nMask = new Array(255,255,255,0);
				break;
			default:
				// default to class A
				nAddr = new Array(10,0,0,1);
				nMask = new Array(255,0,0,0);
				break;
		}
		displayInfo();
	}

/******************************************************************************
* The functions below just set the values in our HTML form elements.  These
*	elements can be submitted to a server side script for database storage.
*	These functions are linked to onload, onchange, etc. in our HTML.
******************************************************************************/
	function calculateIPCIDR(ip) {
		/*
		var x = mask.value;
		var re = new RegExp("^([0-9]{1,3}\.){3}[0-9]{1,3}(( ([0-9]{1,3}\.){3}[0-9]{1,3})|(/[0-9]{1,2}))$");
		if( !re.test(mask.value) ) {
			var s = "Use IP & CIDR Netmask: 10.0.0.1/22";
			s += "\\nOr IP & Netmask: 10.0.0.1 255.255.252.0";
			//s += "\\nOr IP & Wildcard Mask: 10.0.0.1 0.0.3.255";
			mask.focus();
			mask.select();
			return false;
		}
		*/

		var ipa = ip.split('/');
		if( ipa.length = 2 ) {
			var a = ipa[0].split('.');
			nAddr[0] = parseInt(a[0]);
			nAddr[1] = parseInt(a[1]);
			nAddr[2] = parseInt(a[2]);
			nAddr[3] = parseInt(a[3]);
			nMask = cidr2octet(ipa[1]);
		} else {
			nAddr = ip.split('.');
		}
		displayInfo();
	}
	
	function calculateSubnet(mask) {
		var a = mask.split('.');
		nMask[0] = parseInt(a[0]);
		nMask[1] = parseInt(a[1]);
		nMask[2] = parseInt(a[2]);
		nMask[3] = parseInt(a[3]);
		displayInfo();
	}
	function calculateHosts(cidr) {
		nMask = cidr2octet(cidr);
		displayInfo();
	}

	// functions to build drop downs
	function populateMaskSelect( s, aNet, maskString) {
		s.length = 0;
		var a = new Array(0,0,0,0);
		var i = 0;
		if( aNet[0] >= 1 && aNet[0] <= 126 ) {
			//class A
			a[i++] = 255;
		} else if( aNet[0] >= 128 && aNet[0] <= 191 ){
			//class B
			a[i++] = 255;
			a[i++] = 255;
		} else if( aNet[0] >= 192 && aNet[0] <= 223 ){
			//class C
			a[i++] = 255;
			a[i++] = 255;
			a[i++] = 255;
		}

		while( i < 4 ) {
			var t = a[0]+"."+a[1]+"."+a[2]+"."+a[3];
			addOption(s,t,t);
			var pow = 7;
			while(pow >= 0 && !(i==3 && pow<2 )) {
				a[i] = a[i] + Math.pow(2,pow);
				t = a[0]+"."+a[1]+"."+a[2]+"."+a[3];
				addOption(s,t,t);
				pow--;
			}
			i++;
		}
		selectOption(s,maskString);
	}
	function populateHostsSelect(s,aNet,cidr){
		s.length = 0;
		var pow = 8;
		if( aNet[0] >= 1 && aNet[0] <= 126 ) {
			//class = 'A';
			pow = 24;
		} else if( aNet[0] >= 128 && aNet[0] <= 191 ){
			//class = 'B';
			pow = 16;
		} else if( aNet[0] >= 192 && aNet[0] <= 223 ){
			//class = 'C';
			pow = 8;
		}
		var t = 2;
		while(pow >= 2 ) {
			t = Math.pow(2,pow) -2;
			addOption(s,t,32-pow);
			pow--;
		}
		selectOption(s,cidr);
	}
	function addOption(s,t,v){
		var o = document.createElement('option');
		o.text = t;
		o.value = v;
		try {
			s.add(o, null); // standards compliant; doesn't work in IE
		} catch(e) {
			s.add(o); // IE only
		}
	}
	function selectOption(s,v){
		for (var i=0;i<s.length;i++){
			if(s[i].value == v){
				s.selectedIndex = i;
				break;
			}
		}
	}
	
	// displays a stack trace for an exception
	function stackTrace( e ) {
		var r = '';
		for (var p in e) {
			r += p + ': ' + e[p] + '\\n';
		}
		alert(r);
		//console.log, console.debug, console.info, console.warn, and console.error.
	}
</script>
<style type="text/css">
	input[readonly]
	{
		background-color: #dcdcdc;
		color: #000000;
		cursor: default;
	}
</style>
<script type="text/javascript">
	// This will build a html table of ipaddresses, you can just ignore it.
	// The idea is if you want a print the subnet you calculated.
	function tableBuilder(div){
		var d = document.getElementById(div);
		d.innerHTML = "";
		var t = document.createElement("table");
		t.border = 1;
		var b = document.createElement("tbody");
		var r = null;
		var c = null;
		d.appendChild(t);
		for(var i=0;i<10;i++) {
			r = document.createElement("tr");
			for(var j=0;j<8;j++){
				c=document.createElement("td");
				var txt = document.createTextNode(i+":"+j);
				c.appendChild(txt);
				r.appendChild(c);
			}
			b.appendChild(r);
		}
		t.appendChild(b);
		d.appendChild(t);
	}
</script>

</head>
<body onload="calculateClass('A');">


<div id="header-wrapper">
	<div id="header" class="container">
		<div id="logo">
			<h1>Vulnerable Django Server Toolbox!</h1>
{%% if user.is_authenticated %%}
			<span>Welcome {{user.username}}</span> 
{%% endif %%}
</div>
		<div id="menu">
			<ul>
				<li class="current_page_item"><a href="/" accesskey="1" title="">Homepage</a></li>
{%% if user.is_authenticated %%}
<li><a href="/userquery?username={{user.username}}" accesskey="2" title="">User Info</a></li>
				<li><a href="/userprocesses?username=student" accesskey="3" title="">User Processes</a></li>

{%%else %%}
				<li><a href="/registeruser" accesskey="2" title="">Register</a></li>
				<li><a href="/login" accesskey="3" title="">Login</a></li>
{%%endif%%}

			</ul>
		</div>
	</div>
</div>

	<div class='container'>
		<div class='jumbotron'>
			<h1 class='display-3'>Network Math and Subnet Calculator App</h1>
			<p class='lead'>Python Simple Calculator for Math and Subnets!
                        <h6>based on https://github.com/CAVIND46016/Simple-Calculator-Web-app and http://www.thaemlitz.com/john/javascript-ip-subnet-calculator.html</h6></p>
			<hr class='my-4'>
		</div>
</br>
<textarea readonly  rows='3' cols='48'>Calculation Result: {{%s}}
</textarea>
		<textarea id='resultArea' readonly rows='2' cols='21'></textarea>

		<table>
			<tr>
				<td></td>
				<td></td>
				<td><button id='clrTxt' class='btn btn-danger'>C</button></td>
				<td><button id='del' class='btn btn-default'>&#9746;</button></td>
			</tr>

			<tr>
				<td><button id='num7' class='btn btn-default'>7</button></td>
				<td><button id='num8' class='btn btn-default'>8</button></td>
				<td><button id='num9' class='btn btn-default'>9</button></td>
				<td><button id='op3' class='btn btn-default'>&div;</button></td>
			</tr>

			<tr>
				<td><button id='num4' class='btn btn-default'>4</button></td>
				<td><button id='num5' class='btn btn-default'>5</button></td>
				<td><button id='num6' class='btn btn-default'>6</button></td>
				<td><button id='op2' class='btn btn-default'>&times;</button></td>
			</tr>

			<tr>
				<td><button id='num1' class='btn btn-default'>1</button></td>
				<td><button id='num2' class='btn btn-default'>2</button></td>
				<td><button id='num3' class='btn btn-default'>3</button></td>
				<td><button id='op1' class='btn btn-default'>&minus;</button></td>
			</tr>

			<tr>
				<td><button id='decp' class='btn btn-default'>.</button></td>
				<td><button id='num0' class='btn btn-default'>0</button></td>
				<td><button id='eq' class='btn btn-default'>=</button></td>
				<td><button id='op0' class='btn btn-default'>&plus;</button></td>
			</tr>
		</table>
	</div>
	<script type='text/javascript' src='/static/calc.js'></script>




<div class="container">


<div class="panel panel-default">
<div class="panel-heading">javascript Subnet Calculator @ thaemlitz.com</div>


<div class="row">
<div class="col-sm-8">
	<form name="SCForm" action="#" id="SCForm" role="form" class="form-horizontal">
	<div class="form-group">
		<label class="control-label col-sm-2">Class</label>
		<div class="col-sm-10">
		<label class="radio-inline"><input type="radio" name="class" value="A" checked="true" onclick="calculateClass('A');" />A</label>
		<label class="radio-inline"><input type="radio" name="class" value="B" onclick="calculateClass('B');" />B</label>
		<label class="radio-inline"><input type="radio" name="class" value="C" onclick="calculateClass('C');" />C</label>
		</div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="network">Network IP</label>
		<div class="col-sm-10"><input id="network" type="text" onchange="calculateIPCIDR(this.value);" /></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="mask">Subnet Mask</label>
		<div class="col-sm-6"><input id="mask" type="text" onchange="calculateSubnet(this.value);" /></div>
		<div class="col-sm-4"><select id="maskSelect" onchange="calculateSubnet(this.options[this.selectedIndex].value);"><option value="255.0.0.0">loading...</select></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="wildcard">Wildcard Mask</label>
		<div class="col-sm-10"><input id="wildcard" type="text" readonly="readonly" /></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="maskbits">Mask Bits</label>
		<div class="col-sm-10"><input id="maskbits" type="text" readonly="readonly" /></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="hosts">Hosts</label>
		<div class="col-sm-6"><input id="hosts" type="text" readonly="readonly" /></div>
		<div class="col-sm-4"><select id="hostsSelect" onchange="calculateHosts(this.options[this.selectedIndex].value);"><option value="2">loading...</select></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="subnetID">Subnet ID</label>
		<div class="col-sm-10"><input id="subnetID" type="text" readonly="readonly" /></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="startIP">Start</label>
		<div class="col-sm-10"><input id="startIP" type="text" readonly="readonly" /></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="endIP">End</label>
		<div class="col-sm-10"><input id="endIP" type="text" readonly="readonly" /></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="broadcast">Broadcast</label>
		<div class="col-sm-10"><input id="broadcast" type="text" readonly="readonly" /></div>
	</div>
	<div class="form-group">
		<label class="control-label col-sm-2" for="bitmap">Bitmap</label>
		<div class="col-sm-10"><input id="bitmap" type="text" size="35" disabled="disabled" /></div>
	</div>
	</form>
{{user.username}}
	<!-- div id="dynTable">
		loading...
	</div -->
</div>
</body>
</html>
"""
