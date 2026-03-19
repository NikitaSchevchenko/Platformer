import pygame
import os

BASE_IMG_DIR='data/images/'

def load_image(path):
    image=pygame.image.load(os.path.join(BASE_IMG_DIR,path)).convert()
    image.set_colorkey((0,0,0))#make white color transparent
    return image

def load_images(path):
    images=[]
    for img_name in os.listdir(os.path.join(BASE_IMG_DIR,path)):
        image=load_image(path+"/"+img_name)
        images.append(image)
    return images