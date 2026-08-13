import random
import pygame
import sys
from dataclasses import dataclass
from enum import Enum

pygame.init()

clock = pygame.time.Clock()
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
DELTATIME = 1/FPS
BLACK = [0, 0, 0]
GREY = [100, 100, 100]
surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
pygame.display.set_caption("Particle System")

#=================
# PARTICLE TYPES
#=================
class EmitterType(Enum):
    bubble = 0
    fire = 1

#=================
# PARTICLE ATTRIBUTES
#=================
@dataclass
class ParticleData():
    surf: pygame.Surface
    image: pygame.Surface
    lifetime: float
    lifetime_increment: float
    size: float
    velocity: list[float] # x, y target
    acceleration: list[float] # x, y change in velocity (gravity)
    position: list[float] # x, y current position
    speed: int
    jitter: list[float]
    tint: list[int]
    dead: bool

#=================
# PARTICLE PREFABS
#=================
class ParticlePrefab():
    @staticmethod
    def get_defaults(e_type: EmitterType, pos:list[float]):
        if e_type == EmitterType.bubble:
            size = random.randint(10, 70)
            return ParticleData(
                surf=surface,
                image=pygame.transform.scale(pygame.image.load("bubble.png").convert_alpha(), (size, size)),
                lifetime=random.uniform(10, 50),
                lifetime_increment=1/FPS,
                size=size,
                velocity=[random.uniform(-5, 5), random.uniform(-5, 5)],
                acceleration=[0.0,0.0], # gravity
                position=[random.randint(0, WINDOW_WIDTH), random.randint(0, WINDOW_HEIGHT)],
                speed=100//size,
                jitter=[random.uniform(-10/size, 10/size) * DELTATIME, random.uniform(-10/size, 10/size) * DELTATIME],
                tint=[255, 255, 255, 255], # white doesn't tint anything
                dead=False
            )
        if e_type == EmitterType.fire:
            size = random.randint(18, 60)
            lifetime = random.uniform(10/size, 20/size)
            return ParticleData(
                surf=surface,
                image=pygame.transform.scale(pygame.image.load("fire.png").convert_alpha(), (size, size)),
                lifetime=lifetime,
                lifetime_increment=1/FPS,
                size=size,
                velocity=[random.uniform(-10/size, 10/size), random.uniform(-17/size, -5/size)],
                acceleration=[0.0,0.0], # gravity
                position=pos,
                speed=2000//size,
                jitter=[random.uniform(-10/size, 10/size) * DELTATIME, 0],
                tint=[253, 0, 0, 245], # changing G or B inputs won't do anything, since the channels for both are zero on the og image, and using BLEND_RGBA_MULT to apply it means that no matter what you put, it gets multiplied by zero
                dead=False
            )
        else:
            return None


#=================
# INDIVIDUAL PARTICLE
#=================
class Particle:
    def __init__(self, data: ParticleData):
        self.data = data

    def draw_particle(self):
        self.data.image.fill(self.data.tint, special_flags=pygame.BLEND_RGBA_MULT)
        return surface.blit(self.data.image, (self.data.position[0] - self.data.image.get_width()/2, self.data.position[1] - self.data.image.get_height()/2))
    
    def reset(self, data: ParticleData):
        self.data = data

    def update(self):
        if self.data.lifetime <= 0:
            self.data.dead = True
        # update particle position
        self.data.velocity[0] = self.data.velocity[0] + self.data.jitter[0] + self.data.acceleration[0] * DELTATIME
        self.data.velocity[1] = self.data.velocity[1] + self.data.jitter[1] + self.data.acceleration[1] * DELTATIME
        self.data.position[0] = self.data.position[0] + self.data.velocity[0] * self.data.speed * DELTATIME
        self.data.position[1] = self.data.position[1] + self.data.velocity[1] * self.data.speed * DELTATIME
        # update particle lifetime
        self.data.lifetime -= self.data.lifetime_increment
        
#=================
# PARTICLE EMITTER
#=================
class Emitter:
    def __init__(self, e_type: EmitterType, mouse_pos, particle_count=random.randint(20, 40)):
        self.e_type = e_type
        self.pos = mouse_pos
        self.particles: list[Particle] = [Particle(ParticlePrefab.get_defaults(e_type, self.pos)) for _ in range(particle_count)]
     
    def update(self):
        self.emit_particle()
        self.update_particles()
        self.draw_particles()

    def update_particles(self):
        for p in self.particles:
            if not p.data.dead:
                p.update()

    def draw_particles(self):
        for p in self.particles:
            if not p.data.dead:
                p.draw_particle()

    def emit_particle(self):
        for p in self.particles:
            if p.data.dead:
                p.reset(ParticlePrefab.get_defaults(self.e_type, self.pos))


#=================
# PARTICLE SYSTEM
#=================
class ParticleSystem:
    def __init__(self):
        self.emitter = False
     
    def update(self, mouse_pos):
        if not self.emitter:
            self.emitters: list[Emitter] = [Emitter(EmitterType.bubble, 100), Emitter(EmitterType.fire, mouse_pos, 100)]
            self.emitter = True
        for e in self.emitters:
            e.pos = mouse_pos
            e.update()


#=================
# MAIN LOOP
#=================
def main():
    running = True
    particle_system: ParticleSystem = ParticleSystem()
    resolution = 10

    # main loop
    while running:
            # fill screen with background
            surface.fill((GREY))
            mouse_pos = list(pygame.mouse.get_pos())
            particle_system.update(mouse_pos)

            # check for events
            for event in pygame.event.get():
                # check to quit game
                if event.type == pygame.QUIT:
                    running = False
                    sys.exit()

            # update screen
            pixel_surf = pygame.transform.pixelate(surface, resolution)
            surface.blit(pixel_surf, (0,0))
            clock.tick(FPS)
            pygame.display.flip()

if __name__ == "__main__":
    main()