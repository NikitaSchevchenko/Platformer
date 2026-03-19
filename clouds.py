import random

class Cloud:
    def __init__(self,pos,image,speed,deceleration_factor):
        self.pos=list(pos)
        self.image=image
        self.speed=speed
        self.deceleration_factor=deceleration_factor
        #variable to move clouds slower than camera
    
    def update(self):
        self.pos[0]+=self.speed
    
    def render(self,surface,scroll):
        pos=(self.pos[0]-scroll[0]/self.deceleration_factor,self.pos[1]-scroll[1]/self.deceleration_factor)
        pos=(pos[0]%(surface.get_width()+self.image.get_width())-self.image.get_width(),
             pos[1]%(surface.get_height()+self.image.get_height())-self.image.get_height())    
        #when cloud cross the display border move it on start of the display 
        surface.blit(self.image,pos)
        
class Clouds:
    def __init__(self,images,count=12):
        self.clouds=[]
        for i in range(count):
            cloud=Cloud((random.random()*999,random.random()*999),random.choice(images),random.random()*0.05+0.05,random.random()*2+1.5)
            self.clouds.append(cloud)
            
    def update(self):
        for cloud in self.clouds:
            cloud.update()
            
    def render(self,surface,scroll):
        for cloud in self.clouds:
            cloud.render(surface,scroll)
    

