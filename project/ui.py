from nicegui import ui, run
from nicegui.events import ValueChangeEventArguments
import requests
import json
import websocket
import threading
from threading import Event
import random
import asyncio
from functools import partial
import socket
import datetime
import multiprocessing
import sys
import os
import time
from killport import kill_ports

global grupos, grupo_selecionado, mensagens, cursor, limite, data_inicial, hora_inicial, ws, nickname, idemKey, backingOff, mensagens_pendentes, tasks, port, websocket_thread
cursor = '2000-01-01T00:00:00'
data_inicial = '2000-01-01'
hora_inicial = '00:00'
limite = 5
grupo_selecionado = None
mensagens = []
nickname = None
idemKey =  datetime.datetime.now().timestamp()
backingOff = True
mensagens_pendentes = []
tasks = []
session_id = []
websocket_started = False
fechar_evento = threading.Event()
ws = None

def gerar_nova_idemKey():
    global idemKey
    idemKey += 0.0001

def check_port(port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    res = sock.connect_ex(('localhost', port))
    sock.close()
    return res == 0

def fechar_UI():
    print("Você foi desconectado.")
    # sys.exit(0)
    global websocket_thread
    
    # os._exit(0)
    # fechar_evento.set()

def websocket_thread_function():
    def on_message(ws, message):
        # print(message)
        global session_id

        if 'MESSAGE' in message:
            if "destination:/topic" in message:
                # é uma mensagem de chat
                global mensagens, grupo_selecionado
                # print(message)
                cleaned_message = message.split()[-1].replace('\x00','').replace("\"","'")
                # mensagem = json.loads(cleaned_message)
                if "grupoId':{}".format(grupo_selecionado['id']) in cleaned_message:
                # if(mensagem['grupoId'] == grupo_selecionado['id']):
                    mensagens = carregar_mensagens()
                    carregar_chat.refresh()
            if "destination:/control" in message:
                # é uma mensagem de controle
                id_enviado = message.split()[-1].replace('\x00','')

                if "FORCE-DISCONNECT" in message:
                    if id_enviado in session_id:
                        # é a desconexão desse usuário
                        # ws.send("DISCONNECT\nreceipt:disconnect-123\n\n\x00")
                        ws.close()           
                else:
                    if len(session_id) == 0:
                        session_id.append(id_enviado)
        
        print(session_id)

    def on_error(ws, error):
        print(f"Error: {error}")



    def on_open(ws):
        print(f"Opening WebSocket connection from thread: {threading.get_ident()}")
        ws.send("CONNECT\naccept-version:1.2\nheart-beat:10000,10000\n\n\x00")
        print("Connection opened")
        subscribe_frame = "SUBSCRIBE\nid:sub-0\ndestination:/control/\nack:auto\n\n\x00"
        ws.send(subscribe_frame)

    def start_connection():
        ws_url = "ws://localhost:8080/chat" 
        global ws
        
        ws = websocket.WebSocketApp(ws_url,
                                    on_open=on_open,
                                    on_message=on_message,
                                    on_error=on_error,
                                    on_close=on_close)
        
        ws.run_forever(reconnect=1)

    def on_close(ws, close_status_code, close_msg):
        print(f"Closed: {close_status_code} - {close_msg}")
        # fechar_UI()
        global websocket_started, session_id
        websocket_started = False
        session_id = []
        time.sleep(5)
        websocket_started = True
        start_connection()
    
    start_connection()

def carregar_grupos():
    response = requests.get("http://localhost:8080/grupos/")
    response.raise_for_status()
    return response.json()

def carregar_mensagens():
    global grupo_selecionado, cursor, limite
    print("http://localhost:8080/grupos/{}/mensagens/{}/{}".format(grupo_selecionado["id"], cursor, limite))
    response = requests.get("http://localhost:8080/grupos/{}/mensagens/{}/{}".format(str(grupo_selecionado["id"]), str(cursor), str(limite)))
    # response.raise_for_status()
    return response.json()

def selecionar_grupo(index):
    global grupo_selecionado, grupos, mensagens, ws
    grupo_selecionado = grupos[index]
    subscribe_frame = "SUBSCRIBE\nid:sub-0\ndestination:/topic/{}\nack:auto\n\n\x00".format(str(grupo_selecionado['id']))
    ws.send(subscribe_frame)

    mensagens = carregar_mensagens()
    carregar_UI.refresh()

def criar_grupo(nome_novo_grupo):
    novo_grupo = {"nome":nome_novo_grupo.value}
    headers = {"Content-Type": "application/json"} 
    requests.post("http://localhost:8080/grupos/", data=json.dumps(novo_grupo), headers=headers)
    carregar_UI.refresh()

def show(event: ValueChangeEventArguments):
    name = type(event.sender).__name__
    ui.notify(f'{name}: {event.value}')

def atualizar_limite(event):
    global limite, mensagens
    limite = event.value
    mensagens = carregar_mensagens()
    carregar_chat.refresh()

def atualizar_data_inicial(event):
    global data_inicial
    data_inicial = event.value

def atualizar_hora_inicial(event):
    global hora_inicial
    hora_inicial = event.value

def atualizar_cursor():
    global data_inicial, hora_inicial, cursor, mensagens
    cursor = '{}T{}'.format(data_inicial, hora_inicial)
    mensagens = carregar_mensagens()
    carregar_chat.refresh()

@ui.refreshable
def carregar_UI_menus():
    global grupos, nickname
    grupos = carregar_grupos()    
    with ui.column():
        ui.label('Grupos').classes('text-h6')

        # menu de grupos
        with ui.row():
            nome_novo_grupo = ui.input('Novo grupo')
            ui.button(icon='add', on_click=lambda: criar_grupo(nome_novo_grupo))

        with ui.scroll_area().classes('w-64 h-180 border'):    
            with ui.list().props('separator').classes('w-56 h-100 items-stretch'):
                for index, g in enumerate(grupos):
                    with ui.item(on_click=lambda i=index: selecionar_grupo(i)):
                        with ui.item_section():
                            ui.label(g['id'])
                        with ui.item_section():
                            ui.label(g['nome'])
                    ui.separator()

        # filtros de mensagens
        global grupo_selecionado
        if(grupo_selecionado != None):
            with ui.row().classes('w-64 h-20'):
                ui.label('Limite').classes('h-2')
                slider = ui.slider(min=0, max=10, value=5).on_value_change(atualizar_limite).classes('h-3')
                ui.label().bind_text_from(slider, 'value')
            with ui.row():
                ui.label('Cursor').classes('h-2')
            with ui.row():
                with ui.input('Data') as date:
                    with ui.menu().props('no-parent-event') as menu:
                        with ui.date().bind_value(date):
                            with ui.row().classes('justify-end'):
                                ui.button('Close', on_click=menu.close).props('flat')
                    with date.add_slot('append'):
                        ui.icon('edit_calendar').on('click', menu.open).classes('cursor-pointer')
                    date.on_value_change(atualizar_data_inicial)
            with ui.row():
                with ui.input('Hora') as time:
                    with ui.menu().props('no-parent-event') as menu:
                        with ui.time().bind_value(time):
                            with ui.row().classes('justify-end'):
                                ui.button('Close', on_click=menu.close).props('flat')
                    with time.add_slot('append'):
                        ui.icon('access_time').on('click', menu.open).classes('cursor-pointer')
                    time.on_value_change(atualizar_hora_inicial)
            with ui.row():
                ui.button('Atualizar',  on_click=lambda: atualizar_cursor())

            # nickname
            with ui.row():
                nickname = ui.input('Nickname').classes('w-64')
                  
@ui.refreshable
def carregar_chat():
    global grupo_selecionado, mensagens, nickname

    # só carrega o chat se houver grupo selecionado
    if(grupo_selecionado != None):
        with ui.column().style('width: 400px;'):
            with ui.row():
                ui.label('Grupo '+grupo_selecionado['nome'])

            # chat
            with ui.row():
                scroll = ui.scroll_area().style('width: 400px; height:400px; background-color: #f9f9f9;')
                scroll.scroll_to(percent=1)
                with scroll:
                    for index, m in enumerate(mensagens):
                        ui.chat_message(m['conteudo'],
                        name=m['nickname'],
                        stamp=m['timestamp'])
            
            # input
            with ui.row().style('width: 400px;'):
                mensagem = ui.input('Nova mensagem').style('width: 300px;')
                ui.button('Enviar', on_click=lambda: criar_mensagem(mensagem))

@ui.refreshable
def carregar_UI():
    with ui.row().classes('w-full'):
        with ui.column():
            carregar_UI_menus()

        carregar_chat()

async def enviar_mensagem(loop, mensagem):

    print("Enviando requisição...", mensagem)
    global backingOff, mensagens_pendentes, mensagens
    headers = {"Content-Type": "application/json"} 
    mensagem = json.loads(json.dumps(mensagem))
    response = await loop.run_in_executor(
        None,
        partial(requests.post, "http://localhost:8080/mensagem", json=mensagem, headers=headers)
    )

    print(response.text, response.status_code)
    if response.status_code == 200:
        backingOff = False
        mensagens_pendentes.remove(mensagem['idemKey'])
        gerar_nova_idemKey()
        # mensagens = carregar_mensagens()
        # carregar_chat.refresh()

async def criar_mensagem(message):
    global nickname, grupo_selecionado, idemKey, backingOff, mensagens_pendentes, tasks
    
    # 5 segundos de espera padrão inicial
    tempo_de_espera = 5
    loop = asyncio.get_running_loop()
    
    # print(mensagens_pendentes)
    # if mensagens_pendentes != None:
        # ui.notify("Aguarde o envio da última mensagem")
        # return

    tasks = []
    if nickname != None:
        if nickname.value != '' and message.value != '':
            subscribe_frame = "SUBSCRIBE\nid:sub-0\ndestination:/topic/{}\nack:auto\n\n\x00".format(str(grupo_selecionado['id']))
            ws.send(subscribe_frame)
            mensagem = {"conteudo": message.value,"nickname": nickname.value, "grupoId": grupo_selecionado["id"], "idemKey":idemKey, "timestamp":None}
            mensagens_pendentes.append(mensagem['idemKey'])
            while mensagem['idemKey'] in mensagens_pendentes:
                task = asyncio.create_task(enviar_mensagem(loop, mensagem))
                tasks.append(task)

                tempo_de_espera *= 2
                jitter = random.uniform(0, 2)
                await asyncio.sleep(tempo_de_espera + jitter)
            
            tempo_de_espera = 5
            # backingOff = True
            # print("Mensagem enviada.")
        else:
            ui.notify("Preencha todos os campos necessários (nickname e mensagem)")
    else:
        ui.notify("Preencha o nickname")

def safe_start_websocket():
    global websocket_started, websocket_thread
    # print(websocket_started)
    if not websocket_started:
        websocket_started = True
        websocket_thread = threading.Thread(target=websocket_thread_function, daemon=True)
        websocket_thread.start()

# def main():
#     safe_start_websocket()

def checar_evento():
    global websocket_started, websocket_thread, port
    if not(websocket_started):
        # if not(websocket_thread.is_alive):
        ui.notify("Você está desconectado")

possiveis_portas = list(range(8000, 8200))
port = random.choice(possiveis_portas)
while check_port(port):
    port = random.choice(possiveis_portas)

# websocket_thread = threading.Thread(target=websocket_thread_function, daemon=True)
# websocket_thread.start()
safe_start_websocket()
ui.timer(interval=1, callback=checar_evento)
carregar_UI()
ui.run(port=port, show=True, reload=False)


