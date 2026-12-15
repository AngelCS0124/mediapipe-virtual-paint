import cv2
import sys
import time
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# colores disponibles para realizar trazos
colores = [
    {
        "nombre": "naranja",
        "rgb": (0, 165, 255),
        "tecla": "1"
    },
    {
        "nombre": "amarillo",
        "rgb": (0, 255, 255),
        "tecla": "2"
    },
    {
        "nombre": "verde",
        "rgb": (0, 255, 0),
        "tecla": "3"
    },
    {
        "nombre": "azul",
        "rgb": (255, 0, 0),
        "tecla": "4"
    },
    {
        "nombre": "rojo",
        "rgb": (0, 0, 255),
        "tecla": "5"
    },
    {
        "nombre": "morado",
        "rgb": (255, 50, 150),
        "tecla": "6"
    },
    {
        "nombre": "blanco",
        "rgb": (255, 255, 255),
        "tecla": "7"
    },
    {
        "nombre": "negro",
        "rgb": (1, 1, 1),
        "tecla": "8"
    },
]

# modo dibujo
def dibujo(result):
    pinky_tip_y = (result.hand_landmarks[0][20].y) * h
    pinky_pip_y = (result.hand_landmarks[0][18].y) * h

    ring_tip_y = (result.hand_landmarks[0][16].y) * h
    ring_pip_y = (result.hand_landmarks[0][14].y) * h

    middle_tip_y = (result.hand_landmarks[0][12].y) * h
    middle_pip_y = (result.hand_landmarks[0][10].y) * h

    index_tip_y = (result.hand_landmarks[0][8].y) * h
    index_pip_y = (result.hand_landmarks[0][6].y) * h

    index_punta_mayor = (index_tip_y < pinky_tip_y) & (index_tip_y < ring_tip_y) & (index_tip_y < middle_tip_y)
    index_estirado = index_tip_y < index_pip_y
    otros_dedos_flexionados = (pinky_pip_y < pinky_tip_y) & (ring_pip_y < ring_tip_y) & (middle_pip_y < middle_tip_y)

    # para que se active el modo dibujo el indice debe estar estirado y los demas dedos largos (medio, angular y meñique) flexionados
    return index_punta_mayor & otros_dedos_flexionados & index_estirado

# modo borrado
def borrado(result):
    pinky_tip_y = (result.hand_landmarks[0][20].y) * h
    pinky_pip_y = (result.hand_landmarks[0][18].y) * h

    ring_tip_y = (result.hand_landmarks[0][16].y) * h
    ring_pip_y = (result.hand_landmarks[0][14].y) * h

    middle_tip_y = (result.hand_landmarks[0][12].y) * h
    middle_pip_y = (result.hand_landmarks[0][10].y) * h

    index_tip_y = (result.hand_landmarks[0][8].y) * h
    index_pip_y = (result.hand_landmarks[0][6].y) * h

    thumb_tip_y = (result.hand_landmarks[0][4].y) * h
    thumb_ip_y = (result.hand_landmarks[0][3].y) * h

    pinky_estirado = pinky_tip_y < pinky_pip_y
    ring_estirado = ring_tip_y < ring_pip_y
    middle_estirado = middle_tip_y < middle_pip_y
    index_estirado = index_tip_y < index_pip_y
    thumb_estirado = thumb_tip_y < thumb_ip_y

    # para que se active el modo borrado todos los dedos deben estar estirados, siendo que asi la mano esta completamente abierta
    return pinky_estirado & ring_estirado & middle_estirado & index_estirado & thumb_estirado

# variables de modo y rgb de color actual
modo = "reposo"
color_actual = (0, 0, 0)

# incializacion de task de handlandmarker de mediapipe
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO
)

with vision.HandLandmarker.create_from_options(options) as landmarker:
    # inicializacion de captura de video
    cap = cv2.VideoCapture(0)
    frame_index = 0 

    # variables para lienzo, punto anterior y punto actual
    lienzo = None
    punto_anterior = None
    cx, cy = 0, 0

    indices_palma = [0, 1, 2, 5, 9, 13, 17]
    puntos_palma = []

    while cap.isOpened():
        success, frame = cap.read()
        if not success: break

        tecla = cv2.waitKey(1) & 0xFF

        # si aun no hay lienzo, crear uno a copia de frame pero con 0 (fondo negro)
        if lienzo is None:
            lienzo = np.zeros_like(frame)

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame) 
        
        frame_index += 1
        result = landmarker.detect_for_video(mp_image, frame_index)

        if result.hand_landmarks:
            h, w, _ = frame.shape
            for hand_landmarks in result.hand_landmarks:
                for landmark in hand_landmarks:
                    # dibujo de puntos (landmarks) en el frame
                    cx, cy = int(landmark.x * w), int(landmark.y * h)
                    cv2.circle(frame, (cx, cy), 5, (0, 255, 0), cv2.FILLED)

            # punto actual de la punta del dedo indice
            cx, cy = int((result.hand_landmarks[0][8].x) * w), int((result.hand_landmarks[0][8].y) * h)

            # determinacion de modo
            if dibujo(result):
                modo = "dibujo"
            elif borrado(result):
                modo = "borrado"
            else:
                modo = "reposo"

            cv2.putText(frame, f"Modo: {modo}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
        else:
            # si no se encuentran manos, se define el modo como reposo
            modo = "reposo"

        for color in colores:
            # activacion de color
            if (ord('1') <= tecla <= ord('8')):
                if tecla == ord(color["tecla"]):
                    color_actual = color["rgb"]

            # definicion del color y texto del menu de colores
            color_letra = color["rgb"] if color_actual == color["rgb"] else (128, 128, 128)
            texto = f"{color['tecla']}: {color['nombre']}"

            cv2.putText(frame, texto, (475, 30 + 30 * colores.index(color)), cv2.FONT_HERSHEY_SIMPLEX, 1, color_letra, 2)

        if modo == "reposo":
            punto_anterior = None
        elif modo == "dibujo":
            # se dibuja una linea entre ambos puntos (actual y anterior) y se define el nuevo punto anterior
            if punto_anterior is not None:
                cv2.line(lienzo, punto_anterior, (cx, cy), color_actual, 3)
            punto_anterior = (cx, cy)
        elif modo == "borrado":
            # se reinician las coordenadas de los puntos de la palma
            puntos_palma = []

            for i in indices_palma:
                cx, cy = int((result.hand_landmarks[0][i].x) * w), int((result.hand_landmarks[0][i].y) * h)
                # se agrega cada punto con sus nuevas coordenadas
                puntos_palma.append([cx, cy])

            puntos_palma_array = np.array(puntos_palma, dtype=np.int32)
            # se dibuja el contorno del borrador y el color negro que al ser filtrado borará lo del lienzo
            cv2.polylines(frame, [puntos_palma_array], True, (237, 138, 211), 2)
            cv2.fillPoly(lienzo, [puntos_palma_array], (0, 0, 0))

        # frame de lienzo a un solo canal (blanco y negro)
        lienzo_bw = cv2.cvtColor(lienzo, cv2.COLOR_BGR2GRAY)
        valor_umbral, silueta = cv2.threshold(lienzo_bw, 0, 255, cv2.THRESH_BINARY)
        silueta_invertida = cv2.bitwise_not(silueta)

        frame_lienzo = cv2.bitwise_and(frame, frame, mask=silueta_invertida)

        frame = cv2.bitwise_or(frame_lienzo, lienzo)
        cv2.imshow('win', frame)

        # si se presiona c, se cierra todo
        if tecla == ord('c'):
            break

    cap.release()
    cv2.destroyAllWindows()