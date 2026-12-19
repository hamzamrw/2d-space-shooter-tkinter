import tkinter
from PIL import Image, ImageTk

from pomocky import Pomocky
from strely import Strely


class Hrac:
    def __init__(self, canvas):
        self._health = 5
        self.health_lost = 0
        self.canvas = canvas
        self.faza = 0
        self.target_x = None
        self.strely = []
        self.dead = False

        self.strely_obrazky = []
        strely_obrazky = Pomocky.strihaj(Pomocky.project_path('lode_obrazky', 'Ship', 'Projektily', 'PNGs', 'Ray.png'), 4)
        for obr in strely_obrazky:
            obr = Pomocky.trim_obrazok(obr)
            self.strely_obrazky.append(ImageTk.PhotoImage(obr))

    def create_ship(self, width, height):
        self.anim = []
        self.anim_death = []
        self.x = width//2
        self.y = height-96

        ships = Pomocky.strihaj(Pomocky.project_path('lode_obrazky', 'Ship', 'Weapons', 'PNGs', 'Fighter.png'), 28)
        for lod in ships:
            lod = Pomocky.trim_obrazok(lod)
            self.anim.append(ImageTk.PhotoImage(lod))

        self.ship = self.canvas.create_image(self.x, self.y, 
                                            image=self.anim[0], anchor='center')
        
        death_ships = Pomocky.strihaj(Pomocky.project_path('lode_obrazky', 'Ship', 'Destruction', 'PNGs', 'Fighter.png'), 18)
        for lod in death_ships:
            lod = Pomocky.trim_obrazok(lod)
            self.anim_death.append(ImageTk.PhotoImage(lod))

    def strielaj(self, x, y):
        # Ak som mrvty, nerob nic
        if self.dead:
            return False
        self.strely.append(Strely('hrac', self.canvas, x, y, self.strely_obrazky))
        return True
    
    def damaged(self, damage):
        self.health -= damage
        self.health_lost += damage
        if self.health == 0 and not self.dead:
            self.death()
    
    def death(self):
        self.dead = True
        self.death_faza = 0
        self.canvas.itemconfig(self.ship, image=self.anim_death[0])

    def update_pos(self, new_x, new_y, max_width, max_height):

        # Ak som mrtvy, nerob nic
        if self.dead:
            return

        # Skontrolovanie okrajov
        min_x = 28
        max_x = max_width - min_x

        if new_x < min_x:
            new_x = min_x
        elif new_x > max_x:
            new_x = max_x

        # Ciel, do ktoreho pomocou metody step() sa hrac pohne
        self.target_x = new_x 

    def step(self, max_step=16):
        
        if self.target_x is None:
            return
        dx = self.target_x - self.x
        if abs(dx) < 1:
            return
        move = max(-max_step, min(max_step, dx))
        self.x += move
        self.canvas.coords(self.ship, self.x, self.y)

    def dalsia_faza(self):
        if self.dead:
            self.death_faza += 1
            if self.death_faza < len(self.anim_death):
                self.canvas.itemconfig(self.ship, image=self.anim_death[self.death_faza])
                return
            else:
                self.exists = False
                self.canvas.delete(self.ship)
                return
        
        self.faza = (self.faza + 1) % (len(self.anim))
        self.canvas.itemconfig(self.ship, image=self.anim[self.faza])

    def set_health(self, health):
        if self._health == 0:
            return
        self._health = health

    def get_health(self):
        return self._health
    health = property(get_health, set_health)