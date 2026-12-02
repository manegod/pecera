import pygame
import random
import math
from pathlib import Path

ANCHO = 1000
ALTO = 1000

N_PECES = 15
N_ALGAS = 3

ESCALA = 1.5 #para ajustar el tama;o de los peces

CARPETA_PEZ = Path(__file__).parent / "assets" / "peces"
CARPETA_ALGA= Path(__file__).parent / "assets" / "fondo"

def cargar_imagenes(carpeta):
    imagenes = []
    for ruta in sorted(carpeta.glob("*.png")):
        img = pygame.image.load(ruta).convert_alpha()
        w, h = img.get_size()
        # se escala una sola vez, con scale (no smoothscale) para mantener los píxeles nítidos
        img = pygame.transform.scale(img, (int(w * ESCALA), int(h * ESCALA)))
        imagenes.append(img)
    return imagenes


class Pez:
   
    def __init__(self, imagen):

        # imagen mirando a la derecha; se guarda también espejada para no hacer flip en cada frame
        self.img_izq = imagen
        self.img_der = pygame.transform.flip(imagen, True, False)
        self.w, self.h = imagen.get_size()

        self.pos = pygame.Vector2(random.randint(100, ANCHO - 100),
                                  random.randint(80, ALTO - 80))


        factor_tamano = 60 / self.w          # w ~60px -> 1.0, w más grande -> más lento
        rapidez = random.uniform(0.5, 0.8) * factor_tamano
        rapidez = max(0.25, min(rapidez, 1.5))   # tope mínimo y máximo

        self.vel = pygame.Vector2(rapidez * random.choice([-1, 1]),
                                random.uniform(-0.15, 0.15))
        self.fase = random.uniform(0, math.tau)       # para que no ondulen todos igual
        self.frecuencia = random.uniform(0.10, 0.18)

    def update(self):
        self.fase += self.frecuencia
        # leve ondulación vertical al nadar
        self.pos += self.vel
        self.pos.y += math.sin(self.fase) * 0.15

        # rebote en los bordes, usando el tamaño real del sprite
        mx, my = self.w / 2, self.h / 2
        if self.pos.x > ANCHO - mx:
            self.pos.x = ANCHO - mx
            self.vel.x *= -1
        elif self.pos.x < mx:
            self.pos.x = mx
            self.vel.x *= -1

        if self.pos.y > ALTO - my:
            self.pos.y = ALTO - my
            self.vel.y *= -1
        elif self.pos.y < my:
            self.pos.y = my
            self.vel.y *= -1

    def draw(self, screen):
        base = self.img_der if self.vel.x > 0 else self.img_izq

        # "aleteo" de la cola: estiramos y comprimimos el ancho un poquito
        ancho = int(self.w * (1 + 0.05 * math.sin(self.fase * 2)))
        img = pygame.transform.scale(base, (ancho, self.h))

        # inclinación leve según la ondulación
        #img = pygame.transform.rotate(img, 1 * math.sin(self.fase))

        screen.blit(img, img.get_rect(center=self.pos))

class Alga:

    def __init__(self, imagen, x, y, tamano = None):

        if tamano is not None:
            imagen = pygame.transform.scale(imagen,tamano)
        self.alga = imagen
        self.w , self.h = imagen.get_size()
        self.pos = (x,y)

        self.fase = random.uniform(0, math.tau)       # para que no ondulen todos igual
        self.frecuencia = random.uniform(0.02, 0.05) #PARA VER CUAN RAPIDO SE MUEVEN 

    def update(self):
        self.fase += self.frecuencia

    def draw(self, screen):
        base = self.alga

        #para q se mueva ondulando para arriba
        alto = int(self.h * (1+0.00005*math.sin(self.fase*2)))
        ancho = int(self.w * (1+0.000005*math.sin(self.fase*2)))

        img = pygame.transform.scale(base, (ancho, alto))

        #Inclinacion leve segun ondulaciom
        #img = pygame.transform.rotate(img, 1*math.sin(self.fase))

        screen.blit(img, img.get_rect(midbottom = self.pos))



pygame.init()
screen = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Pecera")
clock = pygame.time.Clock()

imagen_pez = cargar_imagenes(CARPETA_PEZ)
peces = [Pez(random.choice(imagen_pez)) for _ in range(N_PECES)]


imagen_alga = cargar_imagenes(CARPETA_ALGA)
alga_fondo = Alga(imagen_alga[0], 500, ALTO, tamano = (ANCHO,ALTO))
alga_frente = Alga(imagen_alga[1], ANCHO/2, ALTO+80, tamano = (ANCHO, ALTO * 11/12))


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    alga_fondo.update()

    alga_frente.update()

    for pez in peces:
        pez.update()

    

    screen.fill((20, 60, 120))
    alga_fondo.draw(screen)
    for pez in peces:
        pez.draw(screen)
    alga_frente.draw(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()