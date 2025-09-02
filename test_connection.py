import spotipy
from spotipy.oauth2 import SpotifyOAuth

# --- Explicación del Código ---
# 1. El "Qué": Definimos el "alcance" (scope) de los permisos que nuestra app solicitará.
#    El "Porqué": No queremos pedir más permisos de los necesarios. Aquí solicitamos leer
#    playlists, el historial de escucha y la biblioteca, y también modificar playlists
#    privadas para cuando lleguemos a la Fase 4.
SCOPE = "playlist-read-private user-read-recently-played user-library-read playlist-modify-private"

# 2. El "Qué": Creamos nuestro objeto principal de Spotipy.
#    El "Porqué": Esta es la pieza central que gestionará la autenticación.
#    - Le pasamos el 'scope' para que sepa qué permisos pedir.
#    - Le indicamos el 'redirect_uri' que debe COINCIDIR EXACTAMENTE con el que pusimos
#      en el Developer Dashboard de Spotify. Spotipy buscará automáticamente las
#      variables de entorno SPOTIPY_CLIENT_ID y SPOTIPY_CLIENT_SECRET.
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    scope=SCOPE,
    redirect_uri="http://127.0.0.1:8888"
))

# 3. El "Qué": Intentamos hacer una llamada simple a la API para obtener info del usuario actual.
#    El "Porqué": Es la forma más sencilla de verificar que la autenticación ha funcionado.
#    Si esta línea se ejecuta sin errores, ¡estamos dentro!
try:
    current_user = sp.current_user()
    display_name = current_user['display_name']
    print(f"¡Conexión exitosa! Autenticado como: {display_name}")
    print("Fase 0 completada. ¡Estamos listos para empezar a extraer datos!")
except Exception as e:
    print(f"Error durante la autenticación: {e}")


