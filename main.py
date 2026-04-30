import pygame
import cv2
from mediapipe.python.solutions import hands as mp_hands
from mediapipe.python.solutions import drawing_utils as mp_drawing
from Fruta import Fruta
from Bomba import Bomba
from Particula import Particula
import random
import config as cfg

import os

ANCHO = cfg.ANCHO
ALTO = cfg.ALTO

#Configuaracion de pantalla y reloj
pygame.init()

FRECUENCIA_FRUTAS = cfg.FRECUENCIA_FRUTAS
FRECUENCIA_BOMBAS = cfg.FRECUENCIA_BOMBAS_INICIAL

pantalla = pygame.display.set_mode((cfg.ANCHO, cfg.ALTO))
tiempo = pygame.time.Clock()

pygame.mixer.init() # Inicializa el mezclador de audio

sonido_slash = pygame.mixer.Sound(f"{cfg.R_SONIDOS}/slash.wav")
sonido_explosion = pygame.mixer.Sound(f"{cfg.R_SONIDOS}/sExplosion.wav")

sonido_slash.set_volume(cfg.VOL_SLASH)
sonido_explosion.set_volume(cfg.VOL_EXPLOSION)

frutas_img = [os.path.join("img", i) for i in cfg.NOMBRES_FRUTAS]

#cargar imagenes
IMAGENES_FRUTAS = [pygame.image.load(img).convert_alpha() for img in frutas_img]
IMAGEN_BOMBA = pygame.image.load("img/bomba.png").convert_alpha()

MAX_PUNTOS_RASTRO = cfg.MAX_PUNTOS_RASTRO

ESPERA_INICIAL = cfg.ESPERA_INICIAL

    


#configuracion de mediapipe
manos = mp_hands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.7)

def juego():
    
    global FRECUENCIA_BOMBAS, FRECUENCIA_FRUTAS, IMAGENES_FRUTAS, IMAGEN_BOMBA, MAX_PUNTOS_RASTRO, ESPERA_INICIAL
    
    cap = cv2.VideoCapture(0)
    
    #Juego
    frutas = []
    bombas = []
    particulas = []
    tiempo_inicio = pygame.time.get_ticks() 

    
    #Jugador
    rastro_jugador1 = []
    rastro_jugador2 = []
        
    vidas = cfg.VIDAS_INICIALES
    puntuacion = 0
    running = True
    
    #Fuente de la letra de la puntuacion
    fuente = pygame.font.SysFont("Arial", 50, bold=True)
    
    while running:
        succes, frame = cap.read()
        if not succes: continue
            
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = manos.process(rgb_frame)
        
        frame_pygame = pygame.surfarray.make_surface(cv2.transpose(rgb_frame))
        frame_pygame = pygame.transform.scale(frame_pygame, (ANCHO, ALTO))

        # --- UN SOLO BUCLE DE EVENTOS ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False

        if 10 <= puntuacion < 20:
            FRECUENCIA_BOMBAS = 0.015
            
        elif 20 <= puntuacion < 30:
            FRECUENCIA_BOMBAS = 0.02
            
        elif puntuacion >= 30:
            FRECUENCIA_BOMBAS = 0.025

        # Generacion de frutas y bombas 
        if random.random() < FRECUENCIA_FRUTAS:
            frutas.append(Fruta(IMAGENES_FRUTAS))
            
        if random.random() < FRECUENCIA_BOMBAS:
            bombas.append(Bomba(IMAGEN_BOMBA))


        # Añadir los dedos en caso de que haya mas de 1 
        lista_dedos = []
        
        if results.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(results.multi_hand_landmarks):
                punto_indice = hand_landmarks.landmark[8]
                
                x = int(punto_indice.x * ANCHO)
                y = int(punto_indice.y * ALTO)
                
                lista_dedos.append((x, y))
                
                if i == 0:
                    rastro_jugador1.append((x, y))
                    
                    if len(rastro_jugador1) > MAX_PUNTOS_RASTRO:
                        rastro_jugador1.pop(0)
                        
                elif i == 1:
                    rastro_jugador2.append((x, y))
                    
                    if len(rastro_jugador2) > MAX_PUNTOS_RASTRO:
                        rastro_jugador2.pop(0)
                        
        else:
            if rastro_jugador1: rastro_jugador1.pop(0)
            if rastro_jugador2: rastro_jugador2.pop(0)
                
        # --- LÓGICA DE COLISIONES Y MOVIMIENTO ---
        pantalla.blit(frame_pygame, (0, 0))
        
        tiempo_actual = pygame.time.get_ticks()
        
        if tiempo_actual - tiempo_inicio > ESPERA_INICIAL:
                    
            for fruta in frutas[:]: #[:] para poder eliminar elementos de la lista mientras iteramos
                fruta.mover()
                fruta.dibujar(pantalla)

                # Detectar colisión (Distancia entre círculo del dedo y círculo de la fruta)
                for(dx, dy) in lista_dedos:
                    
                    if not fruta.cortada:
                        distancia = ((dx - fruta.x) ** 2 + (dy - fruta.y) ** 2) ** 0.5
                        
                        if distancia < fruta.radio + 15:
                            
                            fruta.cortada = True
                            puntuacion += 1
                            sonido_slash.play()
                            
                            for _ in range(15):
                                particulas.append(Particula(fruta.x, fruta.y, fruta.color_particula))

                # Eliminar frutas que salen de la pantalla
                if fruta.y > ALTO + 50:
                    
                    if not fruta.cortada:
                        vidas -= 1
                        
                    frutas.remove(fruta)
                    
                    if vidas <= 0:
                        
                        print(f"Fin de la partida: puntuacion: {puntuacion}")
                        running = False
                    
            for bomba in bombas[:]:
                
                bomba.mover()
                bomba.dibujar(pantalla)
                
                for (dx, dy) in lista_dedos:
                    dist_bomba =  ((dx - bomba.x) ** 2 + (dy - bomba.y) ** 2) ** 0.5
                    
                    if dist_bomba < bomba.radio + 15:
                        
                        sonido_explosion.play()
                        print(f"BOOM! Fin de la partida, puntuacion: {puntuacion}")
                        running = False

                if bomba.y > ALTO + 50:
                    bombas.remove(bomba)
                    
            for p in particulas:
                
                p.mover()
                p.dibujar(pantalla)
                if p.vida <= 0:
                    particulas.remove(p)
                
        # --- DIBUJAR VIDAS (Abajo a la izquierda) ---
        for i in range(3):
            pos_x = 40 + (i * 45)
            pos_y = ALTO - 40
            
            # Círculo de fondo (gris si la perdiste, rojo si la tienes)
            color_vida = cfg.COLOR_VIDA_ON if i < vidas else cfg.COLOR_VIDA_OFF
            pygame.draw.circle(pantalla, (255, 255, 255), (pos_x, pos_y), 18, 2) # Borde
            pygame.draw.circle(pantalla, color_vida, (pos_x, pos_y), 15)
        
        # Dibujar la puntuacion    
        texto_puntos = fuente.render(f"Puntos: {puntuacion}", True, (255,255,255))
        rect_texto = texto_puntos.get_rect(bottomright=(ANCHO - 20, ALTO - 20))
            
        pantalla.blit(texto_puntos, rect_texto)
        
        # --- DIBUJAR ESTELAS ---
        # Jugador 1 (Cian)
        for j in range(1, len(rastro_jugador1)):
            # El grosor depende de la posición en la lista (j)
            grosor = int(j * 1.5) 
            pygame.draw.line(pantalla, cfg.COLOR_J1, rastro_jugador1[j-1], rastro_jugador1[j], grosor)
            
        # Jugador 2 (Amarillo)
        for j in range(1, len(rastro_jugador2)):
            # El grosor depende de la posición en la lista (j)
            grosor = int(j * 1.5) 
            pygame.draw.line(pantalla, cfg.COLOR_J2, rastro_jugador2[j-1], rastro_jugador2[j], grosor)

        # círculo en la punta
        # for i, (dx, dy) in enumerate(lista_dedos):
        #     color = (0, 255, 255) if i == 0 else (255, 255, 0)
        #     pygame.draw.circle(pantalla, (255, 255, 255), (dx, dy), 10) # Punta blanca
        
        if tiempo_actual - tiempo_inicio < ESPERA_INICIAL:
            segundos_restantes = int((ESPERA_INICIAL - (tiempo_actual - tiempo_inicio)) / 1000) + 1
            # Usamos la misma fuente que los puntos o creamos una más grande
            txt_conteo = fuente.render(str(segundos_restantes), True, (255, 255, 0))
            pantalla.blit(txt_conteo, (ANCHO//2 - 20, ALTO//2 - 50))
        
        pygame.display.flip()
        tiempo.tick(60)
        
    if not running:
        
        if vidas == 0:
             pantalla.fill((0, 0, 0))
            
        else:
            pantalla.fill((255, 0, 0))

        fuente_fin = pygame.font.SysFont("Arial", 80, bold=True)
        
        msg = fuente_fin.render("GAME OVER", True, cfg.COLOR_TEXTO)
        msg_puntuacion = fuente_fin.render(f"Puntuacion: {puntuacion}", True, (144, 238, 144))
        
        pantalla.blit(msg, (ANCHO//2 - msg.get_width()//2, ALTO//2 - 100))
        pantalla.blit(msg_puntuacion, (ANCHO//2 - msg_puntuacion.get_width()//2, ALTO//2 + 20))
        
        pygame.display.flip()
        pygame.time.wait(3000)
        
    cap.release()
    pygame.quit()

if __name__ == "__main__":
    juego()
