class Particle:
    def __init__(self,game,particle_type,position,velocity,frame):
        self.game=game
        self.particle_type=particle_type
        self.position=list(position)
        self.velocity=list(velocity)
        self.animation=self.game.animations["particles/"+self.particle_type].copy()
        self.animation.frame=frame
    
    def update(self):
        kill=False
        if self.animation.done:
            kill=True
        self.position[0]+=self.velocity[0]
        self.position[1]+=self.velocity[1]
        self.animation.update()
        return kill
    
    def render(self,surface,scroll):
        img=self.animation.get_current_image()
        #we substract a half of image width to set the particle position to the center of image
        surface.blit(img,(self.position[0]-scroll[0]-img.get_width()//2,self.position[1]-scroll[1]-img.get_height()//2))