from channels.routing import route#,ProtocolTypeRouter
from .consumers import ws_message



#application = ProtocolTypeRouter({
    # Empty for now (http->django views is added by default)
#})


from channels.routing import route
channel_routing = [
    route("websocket.connect", ws_message),
    #route("websocket.receive", ws_message),
]

