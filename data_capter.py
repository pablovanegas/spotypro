import spotipy
from spotipy.oauth2 import SpotifyOAuth
import sys

# Mantenemos el SCOPE amplio para no tener futuros problemas de permisos.
SCOPE = "playlist-read-private user-library-read user-read-private"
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
    # --- LA LÍNEA CLAVE DEL CAMBIO ---
    # El "Porqué": Al especificar 'market="CO"', le pedimos a Spotify que nos dé la información
    # de las canciones tal como están disponibles en Colombia. Esto resuelve los errores 403
    # que ocurren cuando la API no está segura de la disponibilidad del contenido.
    tracks_response = sp.playlist_tracks(playlist_id, market="CO")
    tracks_items = tracks_response['items']

    # --- CAMBIO DE LÓGICA: PROCESAMIENTO UNO POR UNO ---
    print(f"\n--- Analizando canciones en '{playlist_name}' (puede tardar un momento) ---")

    # 5. El "Qué": Creamos listas vacías para guardar los datos buenos que encontremos.
    #    El "Porqué": Al procesar uno por uno, necesitamos un lugar para almacenar los resultados válidos.
    valid_tracks_info = []
    
    # 6. El "Qué": Recorremos cada item de la playlist para analizarlo individualmente.
    for item in tracks_items:
        track = item.get('track')

        # Si el track no existe o es un archivo local, lo saltamos.
        if not track or track.get('is_local') or not track.get('id'):
            continue
        
        try:
            # 7. El "Qué": Pedimos las 'audio_features' para UNA SOLA canción.
            #    El "Porqué": Esto aísla los errores. Si esta canción falla, el programa no se detendrá.
            features = sp.audio_features([track['id']])[0]
            
            # Si la API devuelve características válidas, guardamos la información que necesitamos.
            if features:
                track_info = {
                    "name": track['name'],
                    "artist": track['artists'][0]['name'],
                    "danceability": features['danceability'],
                    "energy": features['energy'],
                    "valence": features['valence']
                }
                valid_tracks_info.append(track_info)

        except Exception as e:
            # Si una canción específica da un error, lo notificamos y continuamos.
            print(f"ADVERTENCIA: No se pudieron obtener datos para '{track['name']}'. Error: {e}")
            continue

    # --- FIN DEL CAMBIO DE LÓGICA ---

    if not valid_tracks_info:
        print("\nNo se encontraron canciones analizables en esta playlist.")
        sys.exit()

    # 8. Mostramos los resultados que sí pudimos obtener.
    print("\n--- Resultados del Análisis ---")
    for i, info in enumerate(valid_tracks_info):
        print(f"\n{i+1}. {info['name']} - {info['artist']}")
        print(f"   Bailabilidad: {info['danceability']:.2f} | Energía: {info['energy']:.2f} | Valencia: {info['valence']:.2f}")

    print("\n--------------------------------------------------")

except Exception as e:
    print(f"Ocurrió un error general: {e}")

