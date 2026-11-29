import tkinter
from PIL import Image, ImageTk

from pomocky import Pomocky

class Strely:

    def __init__(self, typ, canvas, x, y, obrazky):
        self.canvas = canvas
        self.typ = typ
        self.faza = 0
        self.x = x
        self.y = y
        self.obrazky = obrazky
        self.exists = True

        self.hrac_rychlost = 30
        self.nepriatel_rychlost = -15

        self.anim = self.obrazky
        self.strela = self.canvas.create_image(self.x, self.y,
                                                image=self.anim[0],
                                                anchor='s' if typ == 'hrac' else 'n')
        self.rychlost = self.hrac_rychlost if typ == 'hrac' else self.nepriatel_rychlost

    def strielaj_hrac(self):
        self.anim = self.obrazky
        self.strela = self.canvas.create_image(self.x, self.y, 
                                        image=self.anim[0], anchor='s', tags=(self.typ,'strela'))
        
    def update(self):
        height = self.canvas.winfo_height()
        self.y -= self.rychlost
        self.canvas.coords(self.strela, self.x, self.y)

        if (self.y < -50) or (height > 0 and self.y > height + 50):
            self.exists = False
            self.canvas.delete(self.strela)

    def dalsia_faza(self):

        self.faza = (self.faza + 1) % (len(self.anim))
        self.canvas.itemconfig(self.strela, image=self.anim[self.faza])

        self.update()