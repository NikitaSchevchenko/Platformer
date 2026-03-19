import pygame
import json
import os

'''
The idea of autotile is change variant of current tile
according to location of neighbors with same type.Autotile map keeps this locations
'''
AUTOTILE_MAP={
    tuple(sorted([(1,0),(0,1)])):0,
    tuple(sorted([(1,0),(0,1),(-1,0)])):1,
    tuple(sorted([(0,1),(-1,0)])):2,
    tuple(sorted([(-1,0),(0,1),(0,-1)])):3,
    tuple(sorted([(-1,0),(0,-1)])):4,
    tuple(sorted([(1,0),(0,-1),(-1,0)])):5,
    tuple(sorted([(1,0),(0,-1)])):6, 
    tuple(sorted([(1,0),(0,-1),(0,1)])):7,
    tuple(sorted([(1,0),(-1,0),(0,1),(0,-1)])):8,  
}
AUTOTILE_OFFSETS=[(0,-1),(0,1),(1,0),(-1,0)]
NEIGHBOUR_OFFSETS=[(0,1),(0,-1),(0,0),(1,0),(1,1),(1,-1),(-1,-1),(-1,0),(-1,1)]
PHYSICS_TILES={"grass","stone"}
TILEMAPS_DIR="data/maps/"
AUTOTILE_TYPES={"grass","stone"}

class Tilemap:
    def __init__(self,game,tile_size=16):
        self.game=game
        self.tile_size=tile_size
        self.tilemap={}
        self.offgrid_tiles=[]
        '''
        the screen is divided into tilemaps
        tilemap image is 16x16 pixels
        tile key is string in which is tile position
        tile has type(string),variant(integer) an position(list of 2 values)
        tile position must be integer type 
        offgrid tile position is represented in pixels
        '''
    
    def save(self,filename):
        file=open(os.path.join(TILEMAPS_DIR,filename),"w")
        json.dump({"tilemap":self.tilemap,"tile_size":self.tile_size,"offgrid":self.offgrid_tiles},file)
        file.close()
        
    def load(self,filename):
        file=open(os.path.join(TILEMAPS_DIR,filename),"r")
        data=json.load(file)
        file.close()
        self.tilemap=data["tilemap"]
        self.tile_size=data["tile_size"]
        self.offgrid_tiles=data["offgrid"]
    
    #extract tiles with specific type and variant
    def extract(self,types,keep):
        tiles_matches=[]
        for tile_loc in self.tilemap.copy():
           tile=self.tilemap[tile_loc].copy()
           if (tile["type"],tile["variant"]) in types:
               tile["position"][0]*=self.tile_size
               tile["position"][1]*=self.tile_size
               tiles_matches.append(tile)
               if not keep:
                   del self.tilemap[tile_loc]
        
        for tile in self.offgrid_tiles.copy():
            if (tile["type"],tile["variant"]) in types:
                tiles_matches.append(tile.copy())
                if not keep:
                    self.offgrid_tiles.remove()
        return tiles_matches
            
    def autotile(self):
        for tile_loc in self.tilemap:
            tile=self.tilemap[tile_loc]
            if tile["type"] not in AUTOTILE_TYPES:
                continue
            neighbours_shifts=set()
            for shift in AUTOTILE_OFFSETS:
                neighbour_loc=str(tile["position"][0]+shift[0])+";"+str(tile["position"][1]+shift[1])
                if neighbour_loc in self.tilemap:
                    if self.tilemap[neighbour_loc]["type"]==tile["type"]:
                        neighbours_shifts.add(shift)
            neighbours_shifts=tuple(sorted(neighbours_shifts))
            if neighbours_shifts in AUTOTILE_MAP:
                tile["variant"]=AUTOTILE_MAP[neighbours_shifts]
                               
    def tiles_around(self,pos):
        #gives tilemap tiles around player
        tiles=[]
        tile_loc=(int(pos[0]//self.tile_size),int(pos[1]//self.tile_size))
        for offset in NEIGHBOUR_OFFSETS:
            neighbour_tile_loc=str(tile_loc[0]+offset[0])+";"+str(tile_loc[1]+offset[1])
            if neighbour_tile_loc in self.tilemap:
                tiles.append(self.tilemap[neighbour_tile_loc])
        return tiles
    
    def physics_rects_around(self,pos):
        #transform tilemap tiles around player into physics rects
        rects=[]
        for tile in self.tiles_around(pos):
            if tile["type"]  in PHYSICS_TILES:
               rect=pygame.Rect(tile["position"][0]*self.tile_size,tile["position"][1]*self.tile_size,
                                self.tile_size,self.tile_size)         
               rects.append(rect) 
        return rects
        
    def render(self,surface,scroll):
        '''
        we have two systems of coordinates.First is the global coordinates.
        They can be bigger then display size and we use them as tile position.
        Second are coordinates on the display that can't go beyond the display
        '''
        for tile in self.offgrid_tiles:
            tile_image=self.game.assets[tile["type"]][tile["variant"]]
            position=(tile["position"][0]-scroll[0],tile["position"][1]-scroll[1])
            surface.blit(tile_image,position)
            
        #render only tiles that are located inside the display
        for x in range(scroll[0]//self.tile_size,(scroll[0]+surface.get_width())//self.tile_size+1):
            for y in range(scroll[1]//self.tile_size,(scroll[1]+surface.get_height())//self.tile_size+1):
                loc=str(x)+";"+str(y)
                if loc in self.tilemap:
                    tile=self.tilemap[loc]
                    tile_image=self.game.assets[tile["type"]][tile["variant"]]
                    tile_position=(tile["position"][0]*self.tile_size-scroll[0],tile["position"][1]*self.tile_size-scroll[1])
                    surface.blit(tile_image,tile_position)