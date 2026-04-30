import random
import pygame

class Particula:
    def __init__(self, x, y, color):
        
        self.x = x
        self.y = y
        r, g, b = color
        
        variacion = random.randint(-30, 30)
        self.color = (
            max(0, min(255, r + variacion)),
            max(0, min(255, g + variacion)),
            max(0, min(255, b + variacion))
        )
        
        #velocidad aleatoria en todas direcciones
        self.vel_x = random.uniform(-5, 5)
        self.vel_y = random.uniform(-5, 5)
        
        self.vida = 255
        self.radio = random.randint(3,6)
        
    def mover(self):
        
        self.x += self.vel_x
        self.y += self.vel_y
        
        self.vel_y += 0.2
        self.vida -= 10
        
    def dibujar(self, superficie):
        
        if self.vida > 0:
            
            pygame.draw.circle(superficie, self.color, (int(self.x), int(self.y)), self.radio)