import pygame
import random
import config as cfg

ANCHO, ALTO = 800, 600

class Bomba:
    def __init__(self, imagen_bomba):
        self.x = random.randint(100, ANCHO - 100)
        self.y = ALTO
        
        self.vel_y = random.randint(-25, -15)
        self.vel_x = random.randint(-5, 5)
        
        self.radio = cfg.RADIO_BOMBA
        self.color = (0, 0, 0)
        self.cortada = False
        
        self.imagen = pygame.transform.scale(imagen_bomba, (self.radio * 2, self.radio * 2))
        
        
    def mover(self):
        self.x += self.vel_x
        self.y += self.vel_y
        
        self.vel_y += 0.3
        
    def dibujar(self, superficie):
        
        if not self.cortada:
            
            superficie.blit(self.imagen, (int(self.x - self.radio), int(self.y - self.radio)))
