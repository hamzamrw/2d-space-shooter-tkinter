import tkinter
import random
from PIL import Image, ImageTk

from pomocky import Pomocky

class Nepriatel:
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.faza = 0
        self.exists = True
        self.dead = False

        self.max_health = {
            'Battlecruiser': 4,
            'Frigate': 2,
            'Scout': 1,
        }

    def create_ship(self, typ):
        self.anim = []
        self.anim_death = []
        self.typ = typ
        
        frames = {
            'Battlecruiser': 30,
            'Frigate': 6,
            'Scout': 6,
        }
        death_frames = {
            'Battlecruiser': 14,
            'Frigate': 9,
            'Scout': 10,
        }
        resize = {
            'Battlecruiser': (96, 96)
        }
        rotate = {
            'Frigate': 180,
            'Scout': 180,
        }
        self.default_cooldown = {
            'Battlecruiser': 60,
            'Frigate': 90,
            'Scout': 120,
        }
        ships = Pomocky.strihaj(Pomocky.project_path('lode_obrazky', 'Nepriatelia', 'Weapons', 'PNGs', f'{typ}.png'), 
                                                                    frames[typ])
        self.health = self.max_health[typ] * 5
        self.cooldown = (self.default_cooldown[typ] + random.randint(10, 200))//3

        for lod in ships:
            lod = lod.resize(resize.get(typ, lod.size))
            lod = lod.rotate(rotate.get(typ, 0))
            lod = Pomocky.trim_obrazok(lod)
            self.anim.append(ImageTk.PhotoImage(lod))
        self.ship = self.canvas.create_image(self.x, self.y, image=self.anim[0], anchor='center',
                                            tag='nepriatel')
        
        death_ships = Pomocky.strihaj(Pomocky.project_path(
            'lode_obrazky', 'Nepriatelia', 'Destruction', 'PNGs', f'{typ}.png'), death_frames[typ])
        for lod in death_ships:
            lod = lod.resize(resize.get(typ, lod.size))
            lod = lod.rotate(rotate.get(typ, 0))
            lod = Pomocky.trim_obrazok(lod)
            self.anim_death.append(ImageTk.PhotoImage(lod))

    def update_ai(self):
        self.cooldown -= 1
        if self.cooldown <= 0:
            self.cooldown = self.default_cooldown[self.typ] + random.randint(10,200)
            return True # STRIELAM
        return False # NESTRIELAM

    def zasah(self):
        self.health -= 1

        if self.health <= 0:
            self.death()
            return self.max_health[self.typ]
        return 0

    def death(self):
        self.dead = True
        self.death_faza = 0
        self.canvas.itemconfig(self.ship, image=self.anim_death[0])

    def return_max_health(self):
        return self.max_health[self.typ]
    
    def dalsia_faza(self):
        if self.dead:
            self.death_faza += 1
            if self.death_faza < len(self.anim_death):
                self.canvas.itemconfig(self.ship, image=self.anim_death[self.death_faza])
            else:
                self.exists = False
                self.canvas.delete(self.ship)
            return
        self.faza = (self.faza + 1) % len(self.anim)
        self.canvas.itemconfig(self.ship, image=self.anim[self.faza])