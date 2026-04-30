import random
import pygame
import config as cfg

ANCHO, ALTO = cfg.ANCHO, cfg.ALTO

class Fruta:
    def __init__(self, lista_imagenes):
        
        indice = random.randrange(len(lista_imagenes))
        
        colores_frutas = [
            (255, 0, 0), #manzana --> rojo
            (255, 255, 0), #piña --> amarillo
            (200, 255, 0), #platano --> amarillo/verde
            (255, 150, 0), #pomelo --> naranja
            (255, 0, 0), #sandia -> rojo
            (155, 0, 155) #uva --> morado
        ]
        
        self.color_particula = colores_frutas[indice]
        
        self.x = random.randint(100, ANCHO - 100)
        self.y = ALTO
        
        self.vel_y = random.randint(-25, -15)
        self.vel_x = random.randint(-5, 5)
        
        self.radio = cfg.RADIO_FRUTA
        self.color = (random.randint(50, 255), random.randint(50, 255), 0)
        self.cortada = False
        
        self.imagen_original = random.choice(lista_imagenes)
        self.imagen = pygame.transform.scale(self.imagen_original, (self.radio * 2, self.radio * 2))
                
    def mover(self):
        self.x += self.vel_x
        self.y += self.vel_y
        
        self.vel_y += 0.5
        
    def dibujar(self, superficie):
        
        if not self.cortada:
            
            superficie.blit(self.imagen, (int(self.x - self.radio), int(self.y - self.radio)))
