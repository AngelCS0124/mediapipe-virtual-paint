# mediapipe-hand-gesture-recognition

Este proyecto utiliza la tarea `Hand Landmarker` de Google MediaPipe para detectar y obtener los puntos de referencia (*landmarks*) de una mano captada mediante la cámara.

A partir de la información obtenida, se identifican dos gestos que funcionan como controles para cambiar entre los distintos modos de funcionamiento:

- **Dedo índice extendido y los demás dedos flexionados:** modo de dibujo.

- **Mano abierta con todos los dedos extendidos:** modo de borrado.

- **Cualquier otro gesto:** modo de reposo.

El reconocimiento se implementa mediante condiciones sencillas basadas en la posición de determinados landmarks. Para ello, se comparan sus coordenadas en el eje Y, lo que permite identificar los gestos y determinar el modo de funcionamiento actual.

En el modo de dibujo, se utiliza el punto de referencia correspondiente a la punta del dedo índice como pincel virtual. Su posición se sigue continuamente para registrar los movimientos y generar trazos sobre el lienzo.

Por otro lado, en el modo de borrado, basta con mostrar la mano abierta para que se muestre un poligono sobre la palma de la mano, el cual actuará como borrador y, al entrar en contacto con algún trazo, lo borrará del lienzo.

Cualquier otro gesto se interpreta como modo de reposo, durante el cual no se realiza ninguna acción.

Actualmente, el programa permite realizar trazos utilizando ocho colores diferentes, cada uno asociado a una tecla:

1. Naranja 
2. Amarillo
3. Verde
4. Azul
5. Rojo
6. Morado
7. Blanco
8. Negro

Para cambiar de color, basta con presionar la tecla numérica correspondiente. El color activo se muestra resaltado en el menú de selección.

A continuación, se presentan algunas capturas de pantalla que muestran los distintos modos de funcionamiento del programa.

### Modo dibujo
![modo dibujo 1](/img/capturas_ejecucion/modo_dibujo_1.png)
![modo dibujo 2](/img/capturas_ejecucion/modo_dibujo_2.png)

### Modo borrado
![modo borrado](/img/capturas_ejecucion/modo_borrado.png)

### Modo reposo
![modo reposo](/img/capturas_ejecucion/modo_reposo.png)

Por último, en `requirements.txt` se encuentran las dependencias necesarias para la correcta ejecución del proyecto, además, se agrega la tarea de Google MediaPipe como el archivo `hand-landmarker.task`