from django.http import HttpResponse
from channels.handler import AsgiHandler
from django.contrib.auth.models import User, Group
from django.contrib.sessions.models import Session
from channels.auth import http_session_user, channel_session_user, transfer_user,channel_session_user_from_http
from channels.exceptions import DenyConnection



allowed_origins = ['http://localhost','https://localhost']
@channel_session_user_from_http
def ws_message(message):
    userx = message.user


    headers = message.content['headers']
    #for header in headers:
    #    if header[0].lower() == 'origin':
    #        origin = header[1].lower()
    #        if origin not in allowed_origins:
    #            print("Denying connection, unauthorized origin")
    #            raise DenyConnection("Unauthorized origin")
    try:        
        message.reply_channel.send({
        "text": str(userx.password),
    })
    except:
        message.reply_channel.send({
        "text": 'None',
    })

