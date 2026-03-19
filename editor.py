import tkinter.filedialog
import pygame
import sys
from utils.image_loading import load_image, load_images
from tilemap import Tilemap
import pygame_gui
import tkinter
import os

class Editor:
    def __init__(self):      
        pygame.init()       
        pygame.display.set_caption("Editor")    
        
        self.RENDER_SCALE=2
        self.editor_size=(600,480)
        toolbar_size=(600,100)
        toolbar_editor_space_size=(600,40)
        screen_size=(600,self.editor_size[1]+toolbar_size[1]+toolbar_editor_space_size[1]) 
        self.screen=pygame.display.set_mode(screen_size)
        self.toolbar=pygame.Surface(toolbar_size)
        self.toolbar_editor_space_surface=pygame.Surface(toolbar_editor_space_size)
        #render images on smaller surface to make images bigger
        self.display=pygame.Surface((self.editor_size[0]//self.RENDER_SCALE,self.editor_size[1]//self.RENDER_SCALE))
        self.gui_manager=pygame_gui.UIManager(toolbar_size)
        self.clock=pygame.time.Clock()
        
        self.movement=[False,False,False,False]
        '''
        first argument is true when right arrow pressed,second when left arrow pressed,
        third when up key,fourth when down key
        when appropriate button is released-false
        '''
        self.assets={
            "decor":load_images("tiles/decor"),
            "grass":load_images("tiles/grass"),
            "large_decor":load_images("tiles/large_decor"),
            "stone":load_images("tiles/stone"),
        }    
        self.ui={
            "save_button":load_image("ui/floppy-disk.png"),
            "upload_button":load_image("ui/upload.png")
        }   
        self.tilemap=Tilemap(self)
        self.scroll=[0,0]    
        self.tile_groups=list(self.assets)
        self.tile_group=0
        self.tile_variant=0
        self.on_grid=True
        self.mouse_pos=(0,0)
        self.tile_pos=(0,0)
        #4 is mouse wheel scroll up,5 is mouse wheel scroll down
        self.combinations={
            4:False,
            5:False,
            pygame.K_LCTRL:False,
            pygame.K_LSHIFT:False,
            pygame.K_s:False,
            pygame.K_o:False
        }
        self.toolbar.fill((255, 255, 255))
        self.render_ui()

    def render_ui(self):
        self.ui_components_rects={
            "save_button":pygame.Rect((40, 20), (70, 70)),
            "upload_button":pygame.Rect((130, 20), (70, 70)),                      
        }
        self.save_button=pygame_gui.elements.UIButton(relative_rect=self.ui_components_rects["save_button"],text=""
                                                      ,manager=self.gui_manager)                                                                               
        self.upload_button=pygame_gui.elements.UIButton(relative_rect=self.ui_components_rects["upload_button"],
                                                      manager=self.gui_manager,text="")  
    
    def add_tile(self,scroll):
        if self.on_grid:
            self.tilemap.tilemap[str(self.tile_pos[0])+";"+str(self.tile_pos[1])]={
                "type":self.tile_groups[self.tile_group],
                "variant":self.tile_variant,"position":self.tile_pos
            }
        else:
            self.tilemap.offgrid_tiles.append({
                "type":self.tile_groups[self.tile_group],"variant":self.tile_variant,
                "position":(self.mouse_pos[0]+scroll[0],self.mouse_pos[1]+scroll[1])
            }) 
    
    def remove_tile(self,scroll):
        if self.on_grid:
            tile_pos=str(self.tile_pos[0])+";"+str(self.tile_pos[1]) 
            if tile_pos in self.tilemap.tilemap:  
                del self.tilemap.tilemap[tile_pos]
        else:
            for tile in self.tilemap.offgrid_tiles.copy():
                tile_img=self.assets[tile["type"]][tile["variant"]]
                tile_rect=pygame.Rect(tile["position"][0],tile["position"][1],
                                      tile_img.get_width(),tile_img.get_height())
                pos=(self.mouse_pos[0]+scroll[0],self.mouse_pos[1]+scroll[1])
                if tile_rect.collidepoint(pos):
                    self.tilemap.offgrid_tiles.remove(tile)
    
    def show_grid(self,scroll):
        for x in range(0,self.display.get_width(),self.tilemap.tile_size):
            x=x-scroll[0]%self.tilemap.tile_size
            pygame.draw.line(self.display,(96,96,96),(x,0),(x,self.display.get_height()))
        for y in range(0,self.display.get_height(),self.tilemap.tile_size):
            y=y-scroll[1]%self.tilemap.tile_size
            pygame.draw.line(self.display,(96,96,96),(0,y),(self.display.get_width(),y))
    
    def file_save(self):
        file=tkinter.filedialog.asksaveasfile(defaultextension=".json",initialdir="data\maps",filetypes=[("json files","*.json")])
        if file is not None:
            self.tilemap.save(os.path.basename(file.name))
    
    def file_upload(self):
        file=tkinter.filedialog.askopenfile(defaultextension=".json",initialdir="data\maps",filetypes=[("json files","*.json")])
        if file is not None:
            self.tilemap.load(os.path.basename(file.name))
                  
    def run(self):
        while True:
            self.display.fill((255,255,255)) 
            self.toolbar_editor_space_surface.fill((255,255,255))
            #draw images on buttons   
            self.toolbar.blit(self.ui["save_button"],self.ui_components_rects["save_button"].topleft)  
            self.toolbar.blit(self.ui["upload_button"],self.ui_components_rects["upload_button"].topleft) 
                    
            current_tile_img=self.assets[self.tile_groups[self.tile_group]][self.tile_variant].copy()
            current_tile_img.set_alpha(100)          
            self.toolbar_editor_space_surface.blit(pygame.transform.scale(current_tile_img,(35,35)),(2,2))
            
            self.scroll[0]+=(self.movement[1]-self.movement[0])*self.RENDER_SCALE
            self.scroll[1]+=(self.movement[3]-self.movement[2])*self.RENDER_SCALE
            scroll_=(int(self.scroll[0]),int(self.scroll[1]))
            self.tilemap.render(self.display,scroll_)
            #we should take into account offset of the toolbar and space between toolbar and editor 
            mouse_pos=(pygame.mouse.get_pos()[0],pygame.mouse.get_pos()[1]-self.toolbar.get_height()-self.toolbar_editor_space_surface.get_height())
            self.mouse_pos=(mouse_pos[0]/self.RENDER_SCALE,mouse_pos[1]/self.RENDER_SCALE)
            self.tile_pos=(int((self.mouse_pos[0]+scroll_[0])//self.tilemap.tile_size),
                      int((self.mouse_pos[1]+scroll_[1])//self.tilemap.tile_size))
            
            #show position where we will add tile and grid
            if self.on_grid:
                self.show_grid(scroll_)
                tile_loc=(self.tile_pos[0]*self.tilemap.tile_size-scroll_[0],self.tile_pos[1]*self.tilemap.tile_size-scroll_[1])
                #draw rectangle,that is located inside the cell and doesn't touch lines
                pygame.draw.rect(self.display,(153,204,255),pygame.Rect(
                   tile_loc[0]+1,tile_loc[1]+1,self.tilemap.tile_size-1,self.tilemap.tile_size-1
                ))
                self.display.blit(current_tile_img,tile_loc)
            else:
                self.display.blit(current_tile_img,self.mouse_pos)                         
            '''
            if left shift is clicked and we scroll mouse wheel,tile group changes,
            if left shift is released and we scroll mouse wheel,tile variant changes
            '''
            events=pygame.event.get()
            for event in events:
                if event.type==pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type==pygame.KEYDOWN:
                    if event.key==pygame.K_a:
                        self.movement[0]=True
                    if event.key==pygame.K_d:
                        self.movement[1]=True
                    if event.key==pygame.K_w:
                        self.movement[2]=True
                    if event.key==pygame.K_s:
                        self.movement[3]=True
                        self.combinations[pygame.K_s]=True
                    if event.key==pygame.K_t:
                        self.tilemap.autotile()
                    if event.key==pygame.K_g:
                        self.on_grid=not self.on_grid
                    if event.key==pygame.K_LSHIFT:
                        self.combinations[pygame.K_LSHIFT]=True
                    if event.key==pygame.K_LCTRL:
                        self.combinations[pygame.K_LCTRL]=True
                    if event.key==pygame.K_o:
                        self.combinations[pygame.K_o]=True
                           
                if event.type==pygame.KEYUP:
                    if event.key==pygame.K_a:
                        self.movement[0]=False
                    if event.key==pygame.K_d:
                        self.movement[1]=False
                    if event.key==pygame.K_w:
                        self.movement[2]=False
                    if event.key==pygame.K_s:
                        self.movement[3]=False
                        self.combinations[pygame.K_s]=False
                    if event.key==pygame.K_LSHIFT:
                        self.combinations[pygame.K_LSHIFT]=False
                    if event.key==pygame.K_LCTRL:
                        self.combinations[pygame.K_LCTRL]=False
                    if event.key==pygame.K_o:
                        self.combinations[pygame.K_o]=False
                        
                if event.type==pygame.MOUSEBUTTONUP:
                    if event.button==4:
                        self.combinations[4]=False
                    if event.button==5:
                        self.combinations[5]=False
                        
                if event.type==pygame.MOUSEBUTTONDOWN:
                    if event.button==1:
                        self.add_tile(scroll_)
                    if event.button==3:
                        self.remove_tile(scroll_)
                    if event.button==4:     
                        self.combinations[4]=True
                    if event.button==5:
                        self.combinations[5]=True
                
                if event.type==pygame_gui.UI_BUTTON_PRESSED:
                    if event.ui_element==self.save_button:
                        self.file_save()
                    if event.ui_element==self.upload_button:
                       self.file_upload()
                        
                self.gui_manager.process_events(event)     
                                     
                match self.combinations:
                    case {4:True,pygame.K_LSHIFT:True}:
                        self.tile_group=(self.tile_group-1)%len(self.tile_groups)
                        self.tile_variant=0
                    case {5:True,pygame.K_LSHIFT:True}:
                        self.tile_group=(self.tile_group+1)%len(self.tile_groups)
                        self.tile_variant=0
                    case {pygame.K_LSHIFT:False,4:True}:
                        tile_variants_number=len(self.assets[self.tile_groups[self.tile_group]])
                        self.tile_variant=(self.tile_variant-1)%tile_variants_number
                    case {pygame.K_LSHIFT:False,5:True}:
                        tile_variants_number=len(self.assets[self.tile_groups[self.tile_group]])
                        self.tile_variant=(self.tile_variant+1)%tile_variants_number
                    case {pygame.K_LCTRL:True,pygame.K_s:True}:
                        self.file_save()
                    case {pygame.K_LCTRL:True,pygame.K_o:True}:
                        self.file_upload()
                    case _:
                        pass
            #lines to separate surfaces                  
            line_width=1
            pygame.draw.line(self.toolbar_editor_space_surface,(0,0,0),
                            (0,0),
                            (self.toolbar_editor_space_surface.get_width(),0),line_width*2) 
            pygame.draw.line(self.display,(0,0,0),
                            (0,0),
                            (self.editor_size[0],0),line_width)
            
            toolbar_position=(0,0) 
            toolbar_editor_space_surface_position=(0,self.toolbar.get_height()) 
            editor_position=(0,self.toolbar.get_height()+self.toolbar_editor_space_surface.get_height())
                 
            self.screen.blit(self.toolbar,toolbar_position)
            self.screen.blit(self.toolbar_editor_space_surface,toolbar_editor_space_surface_position)
            #increase display size to fit in screen size         
            self.screen.blit(pygame.transform.scale(self.display,self.editor_size),editor_position) 
                
            self.gui_manager.update(self.clock.tick(60)/1000)
            self.gui_manager.draw_ui(self.toolbar)
            pygame.display.update()
            self.clock.tick(60)
            
Editor().run()
