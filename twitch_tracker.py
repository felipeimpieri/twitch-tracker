import time
import csv
import requests
from datetime import datetime

# Ruta base correcta a tu carpeta
RUTA_BASE = r'C:\Users\felip\TwitchTracker'

# Leer lista de streamers
with open(f'{RUTA_BASE}\\streamers.txt', 'r', encoding='utf-8') as f:
    streamers = [line.strip().lower() for line in f if line.strip()]

# Leer config
config = {}
with open(f'{RUTA_BASE}\\config.txt', 'r', encoding='utf-8') as f:
    for line in f:
        if '=' in line:
            key, value = line.strip().split('=', 1)
            config[key.strip()] = value.strip()

CLIENT_ID = config['CLIENT_ID']
CLIENT_SECRET = config['CLIENT_SECRET']

# Token de acceso a Twitch
def get_token(client_id, client_secret):
    url = "https://id.twitch.tv/oauth2/token"
    params = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "client_credentials"
    }
    response = requests.post(url, params=params)
    response.raise_for_status()
    return response.json()['access_token']

# Saber si un streamer está online
def is_online(streamer, client_id, token):
    url = f"https://api.twitch.tv/helix/streams?user_login={streamer}"
    headers = {
        "Client-ID": client_id,
        "Authorization": f"Bearer {token}"
    }
    response = requests.get(url, headers=headers)
    data = response.json()
    return len(data.get('data', [])) > 0

# Inicializar log si no existe
def init_log():
    try:
        with open(f'{RUTA_BASE}\\stream_log.csv', 'x', newline='', encoding='utf-8') as logfile:
            writer = csv.writer(logfile)
            writer.writerow(['Streamer', 'Hora inicio', 'Hora fin', 'Duración (min)'])
    except FileExistsError:
        pass

def main():
    init_log()
    token = get_token(CLIENT_ID, CLIENT_SECRET)
    last_status = {streamer: False for streamer in streamers}
    start_times = {}

    while True:
        for streamer in streamers:
            online = is_online(streamer, CLIENT_ID, token)
            ahora = datetime.now()
            if online and not last_status[streamer]:
                # Prendió recién
                start_times[streamer] = ahora
                print(f"{streamer} prendió a las {ahora.strftime('%Y-%m-%d %H:%M:%S')}")
            elif not online and last_status[streamer]:
                # Apagó recién
                start = start_times.pop(streamer, None)
                if start:
                    fin = ahora
                    duracion = round((fin - start).total_seconds() / 60, 2)
                    print(f"{streamer} apagó a las {fin.strftime('%Y-%m-%d %H:%M:%S')} (duración: {duracion} min)")
                    with open(f'{RUTA_BASE}\\stream_log.csv', 'a', newline='', encoding='utf-8') as logfile:
                        writer = csv.writer(logfile)
                        writer.writerow([streamer, start.strftime('%Y-%m-%d %H:%M:%S'), fin.strftime('%Y-%m-%d %H:%M:%S'), duracion])
            last_status[streamer] = online
        time.sleep(60)

if __name__ == '__main__':
    main()
