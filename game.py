import pygame
import sys
from entities import Player
from utils.image_loading import load_image,load_images
from tilemap import Tilemap
from clouds import Clouds
from animation import Animation
from particle import Particle
import random
import math

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Platformer")  
        
        self.RENDER_SCALE=2
        display_size=(600,480)    
        self.screen=pygame.display.set_mode(display_size)
        #render images on smaller surface to make images bigger
        self.display=pygame.Surface((display_size[0]//self.RENDER_SCALE,display_size[1]//self.RENDER_SCALE))
        self.clock=pygame.time.Clock()
        
        self.player_initialpos=(120,10)
        self.player_size=(8,15)
        self.movement_right_left=[False,False]
        '''
        first argument is true when right arrow pressed,second when left arrow pressed
        when right arrow released first argument is false,when left arrow second is false
        '''
        self.assets={
            "player":load_image("entities/player.png"),
            "decor":load_images("tiles/decor"),
            "grass":load_images("tiles/grass"),
            "large_decor":load_images("tiles/large_decor"),
            "spawners":load_images("tiles/spawners"),
            "stone":load_images("tiles/stone"),
            "background":load_image("background.png"),
            "clouds":load_images("clouds")
        }
        
        self.animations={
            "player/idle":Animation(load_images("entities/player/idle"),image_duration=6),
            "player/run":Animation(load_images("entities/player/run"),image_duration=4),
            "player/jump":Animation(load_images("entities/player/jump")),
            "particles/leaf":Animation(load_images("particles/leaf"),image_duration=20,loop=False)
        }
        
        self.player=Player(self,self.player_initialpos,self.player_size)
        self.tilemap=Tilemap(self)
        self.tilemap.load("1.json")
        self.clouds=Clouds(self.assets["clouds"],count=16)
        
        self.leaf_spawners=[]
        self.particles=[]
        #leaf spawners are areas inside which leafs spawn
        for tree in self.tilemap.extract([("large_decor",2)],keep=True):
            self.leaf_spawners.append(pygame.Rect(4+tree["position"][0],4+tree["position"][1],23,13))
        
        self.scroll=[0,0]

    def run(self):
        while True:
            '''
            move objects and player by distance player from display center is
            if player is right from display center,move objects and player left and vice versa
            if player is up from display center,move objects and player down and vice versa
            '''
            self.scroll[0]=self.player.rect().centerx-self.display.get_width()/2
            self.scroll[1]=self.player.rect().centery-self.display.get_height()/2
            scroll_=(int(self.scroll[0]),int(self.scroll[1]))
            self.display.blit(self.assets["background"],(0,0))   
            
            self.clouds.update()
            self.clouds.render(self.display,scroll_)
            
            self.player.update(self.tilemap,(self.movement_right_left[0]-self.movement_right_left[1],0))
            self.player.render(self.display,scroll_)
            self.tilemap.render(self.display,scroll_)
            
            for spawner in self.leaf_spawners:
                #we add this condition to spawn leafs after a while
                if random.random()*49999<spawner.width*spawner.height:
                    particle_pos=(spawner.x+random.random()*spawner.width,spawner.y+random.random()*spawner.height)
                    self.particles.append(Particle(self,"leaf",particle_pos,(-0.1,0.2),random.randint(0,20)))
            
            for particle in self.particles.copy():
                kill=particle.update()
                particle.render(self.display,scroll_)
                if particle.particle_type=="leaf":
                    #multiply on 0.0035 to slow down the the leaf right and left movement frequency.0.3 is for right and left movement amplitude 
                    particle.position[0]+=math.sin(0.035*particle.animation.frame)*0.3
                if kill:
                    self.particles.remove(particle)   
                
            for event in pygame.event.get():
                if event.type==pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type==pygame.KEYDOWN:
                    if event.key==pygame.K_RIGHT:
                        self.movement_right_left[0]=True
                    if event.key==pygame.K_LEFT:
                         self.movement_right_left[1]=True
                    #to do jump
                    if event.key==pygame.K_UP:
                        self.player.jump()
                if event.type==pygame.KEYUP:
                    if event.key==pygame.K_RIGHT:
                        self.movement_right_left[0]=False
                    if event.key==pygame.K_LEFT:
                         self.movement_right_left[1]=False  
            #increase display size to fit in screen size          
            self.screen.blit(pygame.transform.scale(self.display,self.screen.get_size()),(0,0))           
            pygame.display.update()
            self.clock.tick(60)
                    
Game().run()