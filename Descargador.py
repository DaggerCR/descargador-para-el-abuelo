import os
from pytubefix import YouTube
from pytube import Search
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
import subprocess
import time

carpeta = Path.home() / "Music"
llave_maya = "D:\\"
llave_maya_alt =  "E:\\"
#test

def convertir_audio(archivo_entrada, archivo_salida, bitrate="128k"):
    try:
        comando = [
            "C:\\Users\\danie\\OneDrive\\Documentos\\ffmpeg\\bin\\ffmpeg.exe",  # Ruta completa a FFmpeg
            "-y",
            "-i", archivo_entrada,
            "-b:a", bitrate,
            "-vn",
            archivo_salida
        ]
        subprocess.run(comando, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"Archivo convertido a {bitrate}: {archivo_salida}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error al convertir el archivo: {e}")
        return False



def convertir_carpeta_a_128kbps(modo):
    carpeta = obtener_carpeta_descargas(modo)

    # Crear la carpeta "temporal" si no existe (solo en modo Llave Maya)
    if modo and not os.path.exists(carpeta):
        os.makedirs(carpeta)

    # Obtener todos los archivos .mp3 de la carpeta
    archivos_mp3 = [f for f in os.listdir(carpeta) if f.endswith(".mp3")]

    if not archivos_mp3:
        print("No se encontraron archivos .mp3 en la carpeta especificada.")
        text_log.insert(tk.END, "No hay canciones nuevas para convertir.\n", ("big",))
        return

    for archivo in archivos_mp3:
        ruta_entrada = os.path.join(carpeta, archivo)
        ruta_salida = os.path.join(carpeta, f"temp_{archivo}")

        # Convertir el archivo
        if convertir_audio(ruta_entrada, ruta_salida, bitrate="128k"):
            # Si la conversión fue exitosa, reemplazar el archivo original
            os.remove(ruta_entrada)  # Eliminar archivo original
            os.rename(ruta_salida, ruta_entrada)  # Renombrar el archivo convertido
            print(f"Archivo original reemplazado: {archivo}")
        else:
            # Eliminar el archivo temporal en caso de error
            if os.path.exists(ruta_salida):
                os.remove(ruta_salida)

    # Mover los archivos convertidos a la raíz del disco D:
    if modo:
        for archivo in archivos_mp3:
            ruta_actual = os.path.join(carpeta, archivo)
            nueva_ruta = os.path.join(llave_maya, archivo)
            try:
                os.rename(ruta_actual, nueva_ruta)  # Mover archivo a la raíz del disco
                print(f"Archivo movido a la raíz: {nueva_ruta}")
            except FileExistsError:
                print(f"Error: El archivo '{archivo}' ya existe en la carpeta raíz y no se pudo mover.")
                os.remove(ruta_actual)
            except Exception as e:
                print(f"Error inesperado al mover '{archivo}': {e}")

    print("Conversión completada para todos los archivos .mp3 en la carpeta.")
    text_log.insert(tk.END, "Se convirtieron y movieron las canciones nuevas.\n", ("big",))


def descargar_cancion(url, nombre, ruta_descargas):
    try:
        #yt = YouTube(url)
        #yt = YouTube(url, 'WEB')
        yt = YouTube(url, use_po_token=True)
        stream = yt.streams.filter(only_audio=True).first()
        stream.download(output_path=ruta_descargas, filename=f"{nombre}.mp3")
        return True
    except Exception as e:
        print(f"Error al descargar {nombre}: {e}. {url}")
        return False


def buscar_youtube_url(query):
    try:
        search = Search(query)
        results = search.results
        if results:
            return results[0].watch_url
        else:
            return None
    except Exception as e:
        print(f"Error al buscar {query}: {e}")
        return None

estado_convertir = False
def obtener_carpeta_descargas(modo):
    global estado_convertir
    if modo:
        estado_convertir = True
        return llave_maya
    else:
        estado_convertir = False
        return str(carpeta)


def animacion_descarga():
    estados = ["Se están descargando las canciones. [||              ]",
               "Se están descargando las canciones. [||              ]",
               "Se están descargando las canciones. [|||             ]",
               "Se están descargando las canciones. [||||            ]",
               "Se están descargando las canciones. [||||||||        ]",
               "Se están descargando las canciones. [|||||||||       ]",
               "Se están descargando las canciones. [||||||||||      ]",
               "Se están descargando las canciones. [|||||||||||     ]",
               "Se están descargando las canciones. [||||||||||||    ]",
               "Se están descargando las canciones. [|||||||||||||   ]",
               "Se están descargando las canciones. [||||||||||||||  ]",
               "Se están descargando las canciones. [||||||||||||||| ]",
               "Se están descargando las canciones  [||||||||||||||||]"]
    for _ in range(4):
        for estado in estados:
            text_log.config(state=tk.NORMAL)
            text_log.delete("1.0", tk.END)
            text_log.insert(tk.END, estado)
            text_log.config(state=tk.DISABLED)
            root.update()
            time.sleep(0.5)


def descargar_canciones(modo):
    canciones = text_box.get("1.0", tk.END).strip().split("\n")
    if not canciones or all(cancion.strip() == "" for cancion in canciones):
        messagebox.showwarning("Advertencia", "Por favor, ingresa al menos una canción.")
        return

    ruta_descargas = obtener_carpeta_descargas(modo)
    os.makedirs(ruta_descargas, exist_ok=True)

    canciones_no_descargadas = []

    text_log.config(state=tk.NORMAL)
    text_log.delete("1.0", tk.END)
    text_log.insert(tk.END, "Se están descargando las canciones.\n")
    text_log.config(state=tk.DISABLED)

    for cancion in canciones:
        cancion = cancion.strip()
        if not cancion:
            continue

        text_log.insert(tk.END, f"Buscando {cancion} en YouTube...\n")
        text_log.see(tk.END)
        root.update()

        url = buscar_youtube_url(cancion)

        if url:
            text_log.insert(tk.END, f"Descargando {cancion} desde {url}...\n")
            text_log.see(tk.END)
            root.update()
            if not descargar_cancion(url, cancion, ruta_descargas):
                canciones_no_descargadas.append(cancion)
        else:
            text_log.insert(tk.END, f"No se encontró la canción {cancion}\n")
            canciones_no_descargadas.append(cancion)

    animacion_descarga()

    text_log.config(state=tk.NORMAL)
    text_log.delete("1.0", tk.END)

    if canciones_no_descargadas:
        text_log.insert(tk.END, "Las siguientes canciones no se pudieron descargar:\n", ("big",))
        for cancion in canciones_no_descargadas:
            text_log.insert(tk.END, f"- {cancion}\n")
    else:
        text_log.insert(tk.END, "Se han descargado las canciones", ("big",))

    text_log.config(state=tk.DISABLED)


def limpiar_cuadro_texto():
    text_box.delete("1.0", tk.END)


def abrir_carpeta_descargas(modo):
    ruta_descargas = llave_maya
    if os.path.exists(ruta_descargas):
        if os.name == 'nt':
            subprocess.Popen(f'explorer "{ruta_descargas}"')
        else:
            subprocess.Popen(['xdg-open', ruta_descargas])
    else:
        messagebox.showerror("Error", "La carpeta de descargas no existe.")


# Configuración de la interfaz gráfica
root = tk.Tk()
root.title("Descargador de Música")
root.geometry("1000x700")

font_config = ("Arial", 20)

frame = tk.Frame(root)
frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

label = tk.Label(frame, text="Ingresa las canciones (una por línea):", font=font_config)
label.pack(anchor="w")

text_box = ScrolledText(frame, wrap=tk.WORD, height=10, font=font_config)
text_box.pack(fill=tk.BOTH, expand=True)
text_box.focus_set()  # Establecer el foco al iniciar

btn_frame = tk.Frame(frame)
btn_frame.pack(fill=tk.X, pady=5)

btn_descargar_normal = tk.Button(
    btn_frame,
    text="Descargar",
    command=lambda: descargar_canciones(False),  # Llama con False
    bg="lightblue",
    font=font_config
)
btn_descargar_normal.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

btn_descargar_avanzado = tk.Button(
    btn_frame,
    text="Llave maya",
    command=lambda: descargar_canciones(True),  # Llama con True
    bg="orange",
    font=font_config
)
btn_descargar_avanzado.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

btn_convertir = tk.Button(btn_frame, text="Convertir", command=lambda: convertir_carpeta_a_128kbps(estado_convertir), bg="lightblue", font=font_config)
btn_convertir.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

btn_limpiar = tk.Button(btn_frame, text="Limpiar descargas", command=limpiar_cuadro_texto, bg="lightblue", font=font_config)
btn_limpiar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

btn_ver = tk.Button(btn_frame, text="Ver carpeta", command=lambda:abrir_carpeta_descargas(estado_convertir), bg="lightgreen", font=font_config)
btn_ver.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

text_log = ScrolledText(frame, wrap=tk.WORD, height=10, state=tk.DISABLED, font=font_config)
text_log.pack(fill=tk.BOTH, expand=True, pady=5)

text_log.tag_config("big", font=("Arial", 30, "bold"))

text_log.config(state=tk.NORMAL)
text_log.insert(tk.END, "Bienvenido al Descargador de Música.\n")
text_log.config(state=tk.DISABLED)

root.mainloop()
