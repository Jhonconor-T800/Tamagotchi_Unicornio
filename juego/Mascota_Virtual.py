import tkinter as tk
from PIL import Image, ImageTk
import os, json
import pygame

# ---------- INICIAR AUDIO ----------
pygame.mixer.init()

# ---------- RUTAS SEGURAS ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
def ruta(f): return os.path.join(BASE_DIR, f)

# ---------- CONFIG ----------
ESTADO_ARCHIVO = ruta("estado_mascota.json")
RUTA_IMAGEN_FONDO = ruta("Bosque_sakura.png")
RUTA_UNICORNIO = ruta("Unicornio.png")

EMOJI_IMGS = {
    "comida": ruta("Uvas.png"),
    "pelota": ruta("Pelota.png"),
    "corazon": ruta("Corazones.png")
}

Sonidos = {
    "Comiendo": ruta("Comiendo.mp3"),
}

# ---------- CARGAR SONIDOS ----------
sonidos_cargados = {}
for k, p in Sonidos.items():
    if os.path.exists(p):
        sonidos_cargados[k] = pygame.mixer.Sound(p)

def reproducir_sonido(nombre):
    if nombre in sonidos_cargados:
        sonidos_cargados[nombre].play(-1)  # bucle mientras existan las uvas

def detener_sonido(nombre):
    if nombre in sonidos_cargados:
        sonidos_cargados[nombre].stop()

# ---------- ESTADO ----------
estado_default = {"hambre": 100, "jugado": 100}

def cargar_estado():
    if os.path.exists(ESTADO_ARCHIVO):
        try:
            with open(ESTADO_ARCHIVO, "r") as f:
                return json.load(f)
        except:
            pass
    return estado_default.copy()

def guardar_estado():
    with open(ESTADO_ARCHIVO, "w") as f:
        json.dump(estado, f)

estado = cargar_estado()
ids = {}

aviso_hambre = False


# ---------- VENTANA ----------
ventana = tk.Tk()
ventana.title("Unicornio Virtual")
ventana.geometry("600x420")
ventana.minsize(420, 300)

try:
    ventana.iconbitmap(ruta("Unicornio1.ico"))
except:
    pass

canvas = tk.Canvas(ventana, highlightthickness=0)
canvas.pack(fill="both", expand=True)


from tkinter import messagebox

def verificar_hambre():
    global aviso_hambre

    if estado["hambre"] <= 50 and not aviso_hambre:
        aviso_hambre = True
        messagebox.showwarning(
            "Unicornio hambriento",
            "Tu unicornio tiene hambre.\nEstá al 50% o menos."
        )

    if estado["hambre"] > 50:
        aviso_hambre = False




from tkinter import messagebox

def verificar_hambre():
    global aviso_hambre

    if estado["hambre"] <= 50 and not aviso_hambre:
        aviso_hambre = True
        messagebox.showwarning(
            "Unicornio hambriento",
            "Tu unicornio tiene hambre.\nEstá al 50% o menos."
        )

    if estado["hambre"] > 50:
        aviso_hambre = False



# ---------- FONDO ----------
bg_img = Image.open(RUTA_IMAGEN_FONDO).convert("RGBA")
bg_photo = None

def redimensionar_fondo(w, h):
    global bg_photo
    img = bg_img.resize((w, h), Image.LANCZOS)
    bg_photo = ImageTk.PhotoImage(img)
    if "bg" in ids:
        canvas.itemconfigure(ids["bg"], image=bg_photo)
    else:
        ids["bg"] = canvas.create_image(0, 0, image=bg_photo, anchor="nw")
        canvas.tag_lower(ids["bg"])

# ---------- UNICORNIO ----------
unicornio_img = ImageTk.PhotoImage(
    Image.open(RUTA_UNICORNIO).resize((128, 128), Image.LANCZOS)
)

def crear_unicornio():
    x = canvas.winfo_width() // 2
    y = int(canvas.winfo_height() * 0.78)
    if "unicornio" in ids:
        canvas.coords(ids["unicornio"], x, y)
    else:
        ids["unicornio"] = canvas.create_image(x, y, image=unicornio_img)

# ---------- EMOJIS ----------
emoji_imgs = {}
for k, p in EMOJI_IMGS.items():
    emoji_imgs[k] = ImageTk.PhotoImage(
        Image.open(p).resize((64, 64), Image.LANCZOS)
    )

def mostrar_temporal(img, dur=1200, y_off=-60, al_final=None):
    x = canvas.winfo_width() // 2
    y = int(canvas.winfo_height() * 0.78) + y_off
    i = canvas.create_image(x, y, image=emoji_imgs[img])

    def eliminar():
        canvas.delete(i)
        if al_final:
            al_final()

    ventana.after(dur, eliminar)

# ---------- BARRAS ----------
def barra(y, texto):
    canvas.create_text(10, y, anchor="nw", text=texto, font=("Arial", 13, "bold"))
    r = canvas.create_rectangle(120, y, 320, y+20, fill="orange")
    t = canvas.create_text(330, y, anchor="nw")
    return r, t

ids["h_r"], ids["h_t"] = barra(10, "Hambre")
ids["j_r"], ids["j_t"] = barra(40, "Juego")

def actualizar():
    h = estado["hambre"]
    j = estado["jugado"]
    canvas.coords(ids["h_r"], 120, 10, 120+2*h, 30)
    canvas.coords(ids["j_r"], 120, 40, 120+2*j, 60)
    canvas.itemconfigure(ids["h_t"], text=f"{h}/100")
    canvas.itemconfigure(ids["j_t"], text=f"{j}/100")

# ---------- ACCIONES ----------
def comer():
    estado["hambre"] = min(100, estado["hambre"] + 10)

    reproducir_sonido("Comiendo")

    mostrar_temporal(
        "comida",
        dur=1200,
        al_final=lambda: detener_sonido("Comiendo")
    )

    mostrar_temporal("corazon", 1000, -100)

    guardar_estado()
    actualizar()

def jugar():
    if estado["hambre"] <= estado["jugado"]:
        mostrar_temporal("corazon")
        return
    estado["jugado"] = min(100, estado["jugado"] + 10)
    mostrar_temporal("pelota")
    mostrar_temporal("corazon", 2000, -100)
    guardar_estado()
    actualizar()

# ---------- DEGRADACIÓN ----------
def ciclo():
    estado["hambre"] = max(0, estado["hambre"] - 2)
    estado["jugado"] = max(0, estado["jugado"] - 1)
    guardar_estado()
    actualizar()
    ventana.after(20000, ciclo)

# ---------- BOTONES ----------
btn_comer = tk.Button(ventana, text="🍎 Comer", command=comer)
btn_jugar = tk.Button(ventana, text="⚽ Jugar", command=jugar)

ids["b1"] = canvas.create_window(10, 0, anchor="sw", window=btn_comer)
ids["b2"] = canvas.create_window(120, 0, anchor="sw", window=btn_jugar)

def reposicionar():
    h = canvas.winfo_height()
    canvas.coords(ids["b1"], 10, h-10)
    canvas.coords(ids["b2"], 120, h-10)

# ---------- RESIZE ----------
def resize(e):
    redimensionar_fondo(e.width, e.height)
    crear_unicornio()
    reposicionar()

canvas.bind("<Configure>", resize)

# ---------- INICIO ----------
actualizar()
ventana.after(200, crear_unicornio)
ventana.after(20000, ciclo)
ventana.mainloop()
