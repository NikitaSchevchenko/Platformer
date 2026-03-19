import pygame

class PhysicsEntity:
    def __init__(self,game,entity_type,position,size):
        self.game=game
        self.type=entity_type
        self.position=list(position)
        self.size=size
        self.velocity=[0,0]#first horizontal velocity,second vertical 
        self.collisions={"up":False,"down":False,"right":False,"left":False}
        
        self.action=''
        self.flip=False
        self.animation_offset=(-3,-3)
        self.set_action('idle') 
        '''
        we use animation offset because entity collider begins on the top left side
        but image of entity has 3 pixels padding from left and top 
        '''
    
    def rect(self):
        return pygame.Rect(self.position[0],self.position[1],self.size[0],self.size[1])
    
    def set_action(self,action):
        if self.action!=action:
            self.action=action
            self.animation=self.game.animations[self.type+"/"+self.action].copy()
            
    def update(self,tilemap,movement):
        self.collisions={"up":False,"down":False,"right":False,"left":False}
        
        position_offset=(movement[0]+self.velocity[0],movement[1]+self.velocity[1])
        self.position[0]+=position_offset[0]
        
        #handle horizontal collision
        entity_rect=self.rect()
        for rect in tilemap.physics_rects_around(self.position):           
            if entity_rect.colliderect(rect):
                #if object is right from player
                if position_offset[0]>0:
                    entity_rect.right=rect.left
                    self.collisions["right"]=True
                #if object is left from player    
                if position_offset[0]<0:
                    entity_rect.left=rect.right
                    self.collisions["left"]=True
                self.position[0]=entity_rect.x
                
        self.position[1]+=position_offset[1]
        
        #handle vertical collision
        entity_rect=self.rect()
        for rect in tilemap.physics_rects_around(self.position):
            if entity_rect.colliderect(rect):
                #if object is down from player
                if position_offset[1]>0:
                    entity_rect.bottom=rect.top
                    self.collisions["down"]=True
                #if object is up from player    
                if position_offset[1]<0:
                    entity_rect.top=rect.bottom
                    self.collisions["up"]=True
                self.position[1]=entity_rect.y
                   
        max_y_velocity=4
        y_acceleration=0.1
        #this block is for player falling
        self.velocity[1]=min(max_y_velocity,self.velocity[1]+y_acceleration)
        
        #if player is on object or collided with top object we reset vertical velocity
        if self.collisions["up"] or self.collisions["down"]:
            self.velocity[1]=0
        
        #if player move right flip him right and vice versa
        if movement[0]>0:
            self.flip=False
        if movement[0]<0:
            self.flip=True
           
        self.animation.update()
        
    def render(self,surface,scroll):
        surface.blit(pygame.transform.flip(self.animation.get_current_image(),self.flip,False),
                     (self.position[0]-scroll[0]+self.animation_offset[0],
                      self.position[1]-scroll[1]+self.animation_offset[1]))
    
class Player(PhysicsEntity):
    def __init__(self,game,position,size):
        super().__init__(game,"player",position,size) 
        self.air_time=0
        self.can_jump=True
        
    def update(self,tilemap,movement):
        super().update(tilemap,movement)
        
        self.air_time+=1
        if self.collisions["down"]==True:
            self.air_time=0
            self.can_jump=True
        
        if self.air_time>4:
            self.set_action("jump")
            self.can_jump=False
            
        elif movement[0]!=0:
            self.set_action("run") 
        else:
            self.set_action("idle")
    
    def jump(self):
        if self.can_jump:
            self.air_time=5
            self.velocity[1]=-3
            self.can_jump=False
            