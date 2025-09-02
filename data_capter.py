import spotipy
from spotipy.oauth2 import SpotifyOAuth
import sys

# EL CAMBIO ESTÁ AQUÍ. Ampliamos el scope para tener más permisos de lectura.
SCOPE = "playlist-read-private user-library-read"
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    scope=SCOPE,
    redirect_uri="http://127.0.0.1:8888"
))

try:
    # 1. Obtenemos las playlists.
    results = sp.current_user_playlists(limit=50)
    playlists = results['items']

    print("--- Tus Playlists ---")
    for i, playlist in enumerate(playlists):
        print(f"{i+1}. {playlist['name']}")
    print("---------------------")

    # 2. Pedimos al usuario que elija una.
    choice = input("Elige el número de la playlist que quieres explorar: ")
    
    if not choice.isdigit() or not (1 <= int(choice) <= len(playlists)):
        print("Entrada inválida. Por favor, ejecuta de nuevo el script y elige un número de la lista.")
        sys.exit()

    # 3. Obtenemos el ID de la playlist seleccionada.
    selected_playlist_index = int(choice) - 1
    selected_playlist = playlists[selected_playlist_index]
    playlist_id = selected_playlist['id']
    playlist_name = selected_playlist['name']

    # 4. Obtenemos las canciones de esa playlist.
    tracks_response = sp.playlist_tracks(playlist_id)
    tracks = tracks_response['items']

    # --- NUEVO CÓDIGO PARA AUDIO FEATURES ---

    # 5. El "Qué": Creamos una lista solo con los IDs de las canciones válidas.
    #    El "Porqué": La función que pide las características de audio es muy eficiente
    #    y prefiere recibir una lista de hasta 100 IDs a la vez.
    track_ids = [item['track']['id'] for item in tracks if item['track'] and item['track']['id']]

    # 6. El "Qué": Hacemos la llamada a la API para obtener las características de audio.
    #    El "Porqué": Esta es la información cuantitativa que usaremos para nuestro algoritmo.
    audio_features = sp.audio_features(track_ids)

    print(f"\n--- Análisis de Canciones en '{playlist_name}' ---")

    # 7. El "Qué": Recorremos ambas listas (canciones y características) para mostrar todo junto.
    #    El "Porqué": Queremos combinar la información básica (nombre, artista) con
    #    sus nuevas características numéricas para tener una vista completa.
    for i, item in enumerate(tracks):
        track = item['track']
        features = audio_features[i]

        if not track or not features:
            continue

        artist_name = track['artists'][0]['name']
        track_name = track['name']
        
        print(f"\n{i+1}. {track_name} - {artist_name}")
        print(f"   Bailabilidad: {features['danceability']:.2f} | Energía: {features['energy']:.2f} | Valencia: {features['valence']:.2f}")
    
    print("\n--------------------------------------------------")


except Exception as e:
    print(f"Ocurrió un error: {e}")

