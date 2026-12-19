import os
from PIL import Image, ImageTk

class Pomocky:
    @staticmethod
    def project_path(*parts):
        project_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(project_dir, *parts)

    @staticmethod
    def strihaj(obr, n): #7
        obr = Image.open(obr).convert('RGBA')
        sirka, vyska = obr.size
        sablon = Image.new('RGBA', (sirka//n, vyska), (0, 0, 0, 0))
        vysl = []
        for i in range(n):
            cropped = obr.crop((sirka//n*i, 0, (sirka//n*i + sirka//n), vyska))
            kopia = sablon.copy()
            kopia.paste(cropped, (0, 0))
            vysl.append(kopia)
        return vysl

    @staticmethod
    def je_v_rozmedzi(bod_x, bod_y, x1, y1, x2, y2):
        return x1 <= bod_x <= x2 and y1 <= bod_y <= y2

    @staticmethod
    def trim_obrazok(obr):
        bbox = obr.getbbox()
        if bbox:
            return obr.crop(bbox)
        return obr
    @staticmethod
    def create_button(canvas, x, y, text, funkcia, tag,
                        velkost=30, pomer=3.0,
                        farba_bg='#2c3e50', 
                        farba_text='white', 
                        farba_okraj='#3498db',
                        farba_hover='#00ffff',
                        farba_outline_hover='#ffffff',
                        farba_text_hover='#ffffff'):
        bg_tag = f'{tag}_bg'
        text_tag = f'{tag}_text'
        vyska = velkost / 2
        sirka = (velkost * pomer) / 2
        
        # POZADIE
        canvas.create_rectangle(x-sirka, y-vyska, 
                                x+sirka, y+vyska, 
                                fill=farba_bg, outline=farba_okraj, 
                                width=2, tags=(tag, bg_tag))
        # TEXT
        text_velkost = int(velkost * 0.4)
        canvas.create_text(x, y, text=text, fill=farba_text, 
                            font=('Verdana', text_velkost, 'bold'), tags=(tag, text_tag))
        # FUNKCIA
        canvas.tag_bind(tag, '<Button-1>', lambda e: funkcia())
        # HOVER EFEKTY
        canvas.tag_bind(tag, '<Enter>', lambda e: (
        canvas.itemconfig(bg_tag, width=4, fill=farba_hover, outline=farba_outline_hover),
        canvas.itemconfig(text_tag, fill=farba_text_hover)))


        canvas.tag_bind(tag, '<Leave>', lambda e: (
        canvas.itemconfig(bg_tag, width=2, fill=farba_bg, outline=farba_okraj),
        canvas.itemconfig(text_tag, fill=farba_text)))

