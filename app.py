import spotipy
import pandas as pd
import matplotlib.pyplot as plt
from spotipy.oauth2 import SpotifyClientCredentials
from config import CLIENT_ID, CLIENT_SECRET

def conectar_spotify():
    auth_manager = SpotifyClientCredentials(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET)
    sp = spotipy.Spotify(auth_manager=auth_manager)
    return sp

def buscar_canciones_(sp, consulta, limite=10):
    limite = int(limite)
    resultados = sp.search(q=consulta, type='track', limit=limite, market='CL')
    return resultados['tracks']['items']

def mostrar_canciones(canciones):
    for i, cancion in enumerate(canciones, start=1):
        nombre = cancion["name"]
        artista = cancion["artists"][0]["name"]
        album = cancion["album"]["name"]
        print(f"{i}. {nombre} - {artista} | Álbum: {album}")
        
def convertir_a_dataframe(sp, canciones):
    datos = []

    for cancion in canciones:
        track_id = cancion["id"]
        detalle = sp.track(track_id)

        fila = {
            "id": detalle["id"],
            "nombre": detalle["name"],
            "artista": detalle["artists"][0]["name"],
            "album": detalle["album"]["name"],
            "popularidad": detalle.get("popularity"),
            "fecha_lanzamiento": detalle["album"]["release_date"],
            "duracion_min": round(detalle["duration_ms"] / 60000, 2),
            "explicito": detalle["explicit"]
        }
        datos.append(fila)

    df = pd.DataFrame(datos)

    # convertir popularidad a número
    df["popularidad"] = pd.to_numeric(df["popularidad"], errors="coerce")

    return df

def graficar_top_populares(df):
    df_limpio = df.dropna(subset=["popularidad"]).copy()

    if df_limpio.empty:
        print("No se puede graficar porque Spotify no devolvió datos de popularidad.")
        return

    top = df_limpio.sort_values(by="popularidad", ascending=False).head(10)

    plt.figure(figsize=(10, 6))
    plt.bar(top["nombre"], top["popularidad"])
    plt.xticks(rotation=45, ha="right")
    plt.title("Top 10 canciones por popularidad")
    plt.xlabel("Canción")
    plt.ylabel("Popularidad")
    plt.tight_layout()
    plt.show()
    
def analisis_basico(df):
    print("ANÁLISIS")
    print(f"Total de canciones: {len(df)}")

    if df["popularidad"].notna().any():
        print(f"Popularidad promedio: {df['popularidad'].mean():.2f}")
    else:
        print("Popularidad promedio: no disponible")

    print(f"Duración promedio: {df['duracion_min'].mean():.2f} minutos")

    print("\nTop 5 canciones más populares:")
    if df["popularidad"].notna().any():
        top = df.dropna(subset=["popularidad"]).sort_values(
            by="popularidad",
            ascending=False
        )[["nombre", "artista", "popularidad"]].head(5)
        print(top)
    else:
        print("No hay datos de popularidad disponibles.")
        
def main():
    sp = conectar_spotify()
    canciones = buscar_canciones_(sp, "Arcangel", 10)
    df = convertir_a_dataframe(sp, canciones)
    mostrar_canciones(canciones)
    print(df.head())
    analisis_basico(df)
    graficar_top_populares(df)
    
if __name__ == "__main__":
    main()