import tkinter
import random 
import time
from PIL import Image, ImageTk

from pomocky import Pomocky
from hrac import Hrac
from nepriatel import Nepriatel
from strely import Strely
from spravca_dat import SpravcaDat

class Program:
    def __init__(self):
        
        self.win = tkinter.Tk()
        self.win.title('Vesmír')
        self.win.iconphoto(True, tkinter.PhotoImage(file=str(Pomocky.project_path('obrazky', 'ikona.png'))))
        self.spravca = SpravcaDat()

        self.width = 1280
        self.height = 720
        self.rychlost = 100
        self.tick = 0
        self.to_animate = []
        self.nepriatelia = []
        self.level_spawning = False
        self.stats = {
            'score': 0,
            'cumulative_score': 0,
            'levels_completed': 0,
            'kills': 0,
            'hp_lost': 0,
            'bullets_hit': 0,
            'bullets_fired': 0,
            'level': 1,
            'current_level': 1,
            'accuracy': 100,
            'time': 0,
            'deaths': 0,
            'total_pause': 0,
        }
        self.enemy_strely = []
        self.game_state = 'TITLE'

        self.canvas = tkinter.Canvas(width=self.width, 
                                    height=self.height, bg='black')
        self.canvas.pack()

        self.hrac = Hrac(self.canvas)

        self.vesmir = self.create_vesmir()
        self.init_overlays()
        self.canvas.create_image(0, 0, image=self.vesmir, anchor='nw')
        
        self.create_title()
        self.slucka()
        tkinter.mainloop()

    def start_game(self, event=None):
        self.canvas.itemconfig('UI', state='normal')
        self.canvas.delete('TITLE')
        self.canvas.delete('BUTTON_TITLE')
        self.game_state = 'PLAYING'
        self.enemy_strely = []
        self.stats['time'] = time.time() # ZACINAME POCITAT CAS

        self.create_level(self.stats['current_level'])

        self.srdce = self.create_healthbar(self.hrac)
        self.calculate_max_score()
        self.update_scorebar()

        self.hrac.create_ship(self.width, self.height)
        self.create_enemy_bullet()
        self.to_animate = [self.hrac, self.nepriatelia]

        self.win.bind('<B1-Motion>', self.ship_motion)
        self.win.bind('<space>', self.hrac_strielaj)
        self.win.bind('<Escape>', self.pause_game)   
        self.canvas.focus_set()
    
    def quit_game(self):
        if self.game_state != 'GAME_OVER':
            self.save_game(False)
        self.win.destroy()

    def restart_game(self, event=None):
        self.pause_game()
        if self.game_state != 'GAME_OVER':
            self.save_game(False)
        else:
            self.canvas.itemconfig('GAME_OVER_TEXT', state='hidden')
            self.canvas.itemconfig('GAME_END_TEXT', state='hidden')
            self.canvas.delete('STATS_SCREEN')
            self.canvas.delete('BUTTON_QUIT')
            self.canvas.itemconfig('UI_PAUSE', state='hidden')

        self.tick = 0
        self.to_animate = []
        self.nepriatelia = []
        self.enemy_strely = []
        self.level_spawning = False
            
        self.stats = {
            'score': 0,
            'cumulative_score': 0,
            'levels_completed': 0,
            'kills': 0,
            'hp_lost': 0,
            'bullets_hit': 0,
            'bullets_fired': 0,
            'level': 1,
            'current_level': 1,
            'accuracy': 100,
            'time': 0,
            'deaths': 0,
            'total_pause': 0,
        }
        self.canvas.itemconfig('UI', state='hidden')
        self.canvas.delete('nepriatel')
        self.canvas.delete('BUTTON_RESTART')
        self.canvas.delete(self.hrac.ship)
        for strela in (self.enemy_strely + self.hrac.strely):
            try:
                self.canvas.delete(strela.strela)
            except Exception:
                pass
        self.enemy_strely.clear()
        self.nepriatelia.clear()

        self.win.unbind('<B1-Motion>')
        self.win.unbind('<space>')
        self.win.unbind('<Escape>')
        self.hrac = Hrac(self.canvas)

        self.create_title()

    def save_game(self, full_game):
        self.stats['time'] = time.time() - self.stats['time'] - self.stats['total_pause']
        self.stats['hp_lost'] = self.hrac.health_lost
        self.spravca.save_recent(self.stats)
        self.spravca.best_save(self.stats, full_game)
        self.spravca.lifetime_save(self.stats)

    def init_overlays(self):
        # STMIEVANIE V PRIPADE POZASTAVENIA
        self.pozastavena_img = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 180))
        self.pozastavena_img = ImageTk.PhotoImage(self.pozastavena_img)
        self.pozastavenie = self.canvas.create_image(0, 0, image=self.pozastavena_img, 
                                                    anchor='nw', tags='UI_PAUSE')
        self.pozastavenie_mesh = self.canvas.create_rectangle(0, 0, self.width, self.height, 
                                                        fill='black', stipple='gray50', tags='UI_PAUSE')
        self.canvas.itemconfig('UI_PAUSE', state='hidden')
        # TEXT V PRIPADE POZASTAVENIA
        self.pozastavena_text_1_1 = self.canvas.create_text(
            self.width / 2, self.height * 0.10,
            text='HRA POZASTAVENÁ',
            font=('Verdana', 25, 'bold'),
            fill='#00FFFF', justify='center', tags='UI_PAUSE_TEXT')
        # TIEN
        self.pozastavena_text_1_2 = self.canvas.create_text(
            self.width / 2 + 0.5, self.height * 0.10 + 0.5,
            text='HRA POZASTAVENÁ',
            font=('Verdana', 25, 'bold'),
            fill='#003366', justify='center', tags='UI_PAUSE_TEXT')
        
        self.overlays_text() # GENEROVANIE TEXTU
        # MENA
        self.pozastavena_text_2_1 = self.canvas.create_text(
        self.width / 2 + 50, self.height * 0.5,
        text=self.mena_text,
        font=('Verdana', 20, 'bold'),
        fill='#7F8C8D', justify='right', anchor='e', tags='UI_PAUSE_TEXT')
        
        # HODNOTY
        self.pozastavena_text_2_2 = self.canvas.create_text(
        self.width / 2 + 65, self.height * 0.5,
        text=self.hodnoty_text,
        font=('Verdana', 20, 'bold'),
        fill='#FFFFFF', justify='left', anchor='w', tags='UI_PAUSE_TEXT')
        self.canvas.itemconfig('UI_PAUSE_TEXT', state='hidden')

        # TEXT V PRIPADE PREHRY
        self.game_over_text_1_1 = self.canvas.create_text(
            self.width/2, self.height * 0.08,
            text=self.game_over_text,
            font=('Verdana', 25, 'bold'),
            fill='#FF0000', justify='center', tags='GAME_OVER_TEXT')
        
        self.game_over_text_1_2 = self.canvas.create_text(
            self.width/2 + 1, self.height * 0.08 + 1,
            text=self.game_over_text,
            font=('Verdana', 25, 'bold'),
            fill='#330000', justify='center', tags='GAME_OVER_TEXT')
        
        # TEXT V PRIPADE VYHRY
        self.game_over_text_1_1 = self.canvas.create_text(
            self.width/2, self.height * 0.08,
            text='VYHRALI STE!',
            font=('Verdana', 25, 'bold'),
            fill='#000000', justify='center', tags='GAME_END_TEXT')
        
        self.game_over_text_1_2 = self.canvas.create_text(
            self.width/2 + 1, self.height * 0.08 + 1,
            text='VYHRALI STE!',
            font=('Verdana', 25, 'bold'),
            fill='#FFD700', justify='center', tags='GAME_END_TEXT')

        self.canvas.itemconfig('GAME_OVER_TEXT', state='hidden')
        self.canvas.itemconfig('GAME_END_TEXT', state='hidden')

    def overlays_text(self):
        self.game_over_text = f'TVOJA LOĎ BOLA ZNIČENÁ'
        # MENA
        self.mena_text = f'''LEVEL:

CELKOVÉ SKÓRE:

POČET ZABITÍ:

POČET VÝSTRELOV:

PRESNOSŤ:'''

        # HODNOTY
        try:
            self.stats['accuracy'] = f'{(self.stats['bullets_hit'] / self.stats['bullets_fired'] * 100):.2f}'
        except ZeroDivisionError:
            pass
        self.hodnoty_text = f'''{self.stats['current_level']}

{self.stats['cumulative_score']}

{self.stats['kills']}

{self.stats['bullets_fired']}

{self.stats['accuracy']}%'''

    def create_title(self):
        self.canvas.delete('TITLE')
        self.canvas.delete('BUTTON_TITLE')
        # MENO
        self.canvas.create_text(self.width // 2, int(self.height * 0.05),
                                text='Hamza',
                                font=('Verdana', 35, 'bold'), 
                                fill='#FFF1C6',
                                tags='TITLE',
                                anchor='n')

        # TITUL
        self.canvas.create_text(self.width // 2, int(self.height * 0.18),
                                text='VESMÍRNA STRIELAČKA',
                                font=('Verdana', 48, 'bold'),
                                fill='#E8F6FF',
                                tags='TITLE',
                                anchor='n')
        
        # POPIS HRY
        self.canvas.create_text(self.width // 2, int(self.height * 0.30),
                                text='Ochráň svoju loď pred nepriateľmi a dosiahni vysoké skóre',
                                font=('Verdana', 18),
                                fill='#C7E9FF',
                                tags='TITLE',
                                anchor='n')
        
        # POPIS OVLADANIA
        controls = '''Ovládanie: 
• Pohyb: ťah myšou
• Strieľanie: medzerník (DRŽ) 
• Pozastavenie: ESC 
Tip: stále sa hýbaj, aby si sa vyhol paľbe nepriateľov.'''
        self.canvas.create_text(self.width // 2, int(self.height * 0.42),
                                text=controls,
                                font=('Verdana', 16),
                                fill='#DFF6FF',
                                tags='TITLE',
                                justify='center',
                                anchor='n')
        
        # STARTOVACIE TLACIDLO
        Pomocky.create_button(self.canvas,
                              self.width // 2,
                              int(self.height * 0.72),
                                'ŠTART',
                                self.start_game,
                                tag='BUTTON_TITLE',
                                velkost=36,
                                pomer=3.0,
                                farba_bg='#0b1a2a',
                                farba_text='#E0FFFF',
                                farba_okraj='#00d4ff',
                                farba_hover='#162d44',
                                farba_outline_hover='#ffffff',
                                farba_text_hover='#ffffff')
        
        self.canvas.tag_raise('BUTTON_TITLE')
        self.canvas.tag_raise('TITLE')

    def pause_game(self, event=None):
        if self.game_state == 'GAME_OVER':
            return
        self.game_state = 'PAUSED' if self.game_state == 'PLAYING' else 'PLAYING'

        if self.game_state == 'PAUSED':
            self.zaciatok_pauzy = time.time()
            # OBNOVENIE STATISTIK
            self.overlays_text()
            self.canvas.itemconfig(self.pozastavena_text_2_1, text=self.mena_text)
            self.canvas.itemconfig(self.pozastavena_text_2_2, text=self.hodnoty_text)
            # TLACIDLO NA OBNOVENIE
            Pomocky.create_button(self.canvas,
                              self.width // 2 - 95,
                              int(self.height * 0.165),
                                'POKRAČOVAŤ',
                                self.pause_game,
                                tag='BUTTON_CONTINUE',
                                velkost=36,
                                pomer=4.5,
                                farba_bg='#0a2a1a',
                                farba_text='#2ecc71',
                                farba_okraj='#2ecc71',
                                farba_hover='#1a4a2a',
                                farba_outline_hover='#2ecc71',
                                farba_text_hover='#00ff7f')
            # TLACIDLO NA UKONCENIE
            Pomocky.create_button(self.canvas,
                              self.width // 2 + 95,
                              int(self.height * 0.165),
                                'UKONČIŤ',
                                self.quit_game,
                                tag='BUTTON_QUIT',
                                velkost=36,
                                pomer=4.5,
                                farba_bg='#2a0a0a',
                                farba_text='#f38e8e',
                                farba_okraj='#e74c3c',
                                farba_hover='#4a1010',
                                farba_outline_hover='#ff0000',
                                farba_text_hover='#f38e8e')
            # NAVRAT DO MENU
            Pomocky.create_button(self.canvas,
                              self.width // 2,
                              int(self.height * 0.8),
                                'DOMOV',
                                self.restart_game,
                                tag='BUTTON_RESTART',
                                velkost=36,
                                pomer=4.5,
                                farba_bg='#1a1a00',
                                farba_text='#ffd700',
                                farba_okraj='#b8860b',
                                farba_hover='#333300',
                                farba_outline_hover='#ffd700',
                                farba_text_hover='#ffff00')
            
            self.canvas.itemconfig('UI', state='hidden')
            self.canvas.itemconfig('UI_PAUSE', state='normal')
            self.canvas.itemconfig('UI_PAUSE_TEXT', state='normal')
            self.canvas.tag_raise('UI_PAUSE')
            self.canvas.tag_raise('UI_PAUSE_TEXT')
            self.canvas.tag_raise('BUTTON_CONTINUE')
            self.canvas.tag_raise('BUTTON_QUIT')
            self.canvas.tag_raise('BUTTON_RESTART')
            self.win.unbind('<space>')

        elif self.game_state == 'PLAYING':
            cas_pauzy = time.time() - self.zaciatok_pauzy
            self.stats['total_pause'] += cas_pauzy
            self.canvas.itemconfig('UI', state='normal')
            self.canvas.itemconfig('UI_PAUSE', state='hidden')
            self.canvas.itemconfig('UI_PAUSE_TEXT', state='hidden')
            self.canvas.delete('BUTTON_CONTINUE')
            self.canvas.delete('BUTTON_QUIT')
            self.canvas.delete('BUTTON_RESTART')
            self.win.bind('<space>', self.hrac_strielaj)

    def game_over(self):
        if self.game_state == 'GAME_OVER':
            return
        self.save_game(False)
        self.overlays_text()
        self.game_state = 'GAME_OVER'
        self.canvas.itemconfig('UI_PAUSE', state='normal')
        self.canvas.itemconfig('GAME_OVER_TEXT', state='normal')
        self.canvas.tag_raise('UI_PAUSE')
        self.canvas.tag_raise('GAME_OVER_TEXT')
        self.zobraz_koniec_hry()
    
    def end_game(self):
        if self.game_state == 'GAME_OVER':
            return
        self.overlays_text()
        self.game_state = 'GAME_OVER'
        self.canvas.itemconfig('UI_PAUSE', state='normal')
        self.canvas.itemconfig('GAME_END_TEXT', state='normal')
        self.canvas.tag_raise('UI_PAUSE')
        self.canvas.tag_raise('GAME_END_TEXT')
        self.zobraz_koniec_hry()

    def zobraz_koniec_hry(self):
        self.koniec_hry_mena = ['DOSIAHNUTÝ LEVEL:', 'DOSIAHNUTÉ SKÓRE:', 'STRATENÉ HP:',
                            'ČAS HRY:', 'POČET ZABITÍ:', 'POČET VÝSTRELOV:', 'PRESNOSŤ:' ]
        self.koniec_hry_hodnoty = ['levels_completed', 'cumulative_score', 'hp_lost', 
                                'time', 'kills', 'bullets_fired', 'accuracy']
        najlepsie = self.spravca.load()['best']
        for i, (meno, hodnota) in enumerate(zip(self.koniec_hry_mena, self.koniec_hry_hodnoty)):
            raw = self.stats.get(hodnota, 0)
            try:
                val = float(raw)
            except Exception:
                val = raw
            try:
                best_val = float(najlepsie.get(hodnota, float('nan')))
            except Exception:
                best_val = najlepsie.get(hodnota)
            
            farba = '#FFFFFF'
            try:
                if hodnota in ('hp_lost', 'time'):
                    if val <= best_val:
                        farba = '#FFD700'
                else:
                    if val >= best_val:
                        farba = '#FFD700'
            except Exception:
                pass
            
            if meno == 'PRESNOSŤ:':
                try:
                    disp = f'{(self.stats.get("bullets_hit",0)/max(1,self.stats.get("bullets_fired",1))*100):.1f}%'
                except Exception:
                    disp = '0.0%'
            elif meno == 'ČAS HRY:':
                try:
                    disp = f'{float(val):.1f}s'
                except Exception:
                    disp = str(raw)
            else:
                disp = str(raw)
            
            self.canvas.create_text(self.width/2 + 50, self.height*0.30 + i*40, text=meno,
                                    font=('Verdana', 25, 'bold'), fill='#D3D3D3',
                                    justify='right', anchor='e', tags=('STATS_SCREEN', 'GAME_OVER_TEXT'))
            self.canvas.create_text(self.width/2+70, self.height*0.30 + i*40, text=disp,
                                    font=('Verdana', 25, 'bold'), fill=farba,
                                    justify='left', anchor='w', tags=('STATS_SCREEN', 'GAME_OVER_TEXT'))
            
            Pomocky.create_button(self.canvas,
                              self.width // 2 + 95,
                              int(self.height * 0.165),
                                'UKONČIŤ',
                                self.win.destroy,
                                tag='BUTTON_QUIT',
                                velkost=36,
                                pomer=4.5,
                                farba_bg='#2a0a0a',
                                farba_text='#f38e8e',
                                farba_okraj='#e74c3c',
                                farba_hover='#4a1010',
                                farba_outline_hover='#ff0000',
                                farba_text_hover='#f38e8e')
        Pomocky.create_button(self.canvas,
                              self.width // 2 - 95,
                              int(self.height * 0.165),
                                'DOMOV',
                                self.restart_game,
                                tag='BUTTON_RESTART',
                                velkost=36,
                                pomer=4.5,
                                farba_bg='#1a1a00',
                                farba_text='#ffd700',
                                farba_okraj='#b8860b',
                                farba_hover='#333300',
                                farba_outline_hover='#ffd700',
                                farba_text_hover='#ffff00')
            


    def create_vesmir(self):
        self.bg_layers = []
        layer_settings = [
            {'hviezdicky': 120, 'alpha': (100, 180), 'rychlost': 0.2},
            {'hviezdicky': 60, 'alpha': (140, 220), 'rychlost': 0.6},
            {'hviezdicky': 20, 'alpha': (200, 255), 'rychlost': 1.4},
        ]
        for nastavenie in layer_settings:
            img = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
            for _ in range(nastavenie['hviezdicky']):
                x, y = random.randint(0, self.width - 1), random.randint(0, self.height - 1)
                a = random.randint(*nastavenie['alpha'])
                img.putpixel((x,y), (255, 255, 255, a))
            photo = ImageTk.PhotoImage(img)
            id1 = self.canvas.create_image(0, 0, image=photo, anchor='nw')
            id2 = self.canvas.create_image(0, -self.height, image=photo, anchor='nw')
            self.canvas.tag_lower(id1)
            self.canvas.tag_lower(id2)
            self.bg_layers.append({'photo': photo, 'ids': [id1, id2], 
                                    'rychlost': nastavenie['rychlost']})

        return self.bg_layers[0]['photo']

    def create_healthbar(self, hrac):
        health = hrac.health
        HEART = Image.open(Pomocky.project_path('obrazky', 'heart.png'))
        HALF_HEART = Image.open(Pomocky.project_path('obrazky', 'half_heart.png'))
        EMPTY_HEART = Image.open(Pomocky.project_path('obrazky', 'empty_heart.png'))

        srdce = Image.new('RGBA', (500, 100), (0, 0, 0, 0))
        
        for i in range(5):
            if health >= 1:
                srdce.paste(HEART, (i*70, 0))
                health -= 1
            elif health == 0.5:
                srdce.paste(HALF_HEART, (i*70, 0))
                health -= 0.5
            elif health == 0:
                srdce.paste(EMPTY_HEART, (i*70, 0))
        self.srdce_obrazok = ImageTk.PhotoImage(srdce)
        if getattr(self, 'srdce_id', None):
            self.canvas.itemconfig(self.srdce_id, image=self.srdce_obrazok)
        else:
            self.srdce_id = self.canvas.create_image(
                0, 0, image=self.srdce_obrazok, anchor='nw', tags='UI')
        return self.srdce_id

    def calculate_max_score(self):
        self.max_score = 0
        for nepriatel in self.nepriatelia:
            self.max_score += nepriatel.return_max_health()

    def update_scorebar(self):
        self.score_color = 'white'
        if self.hrac.dead:
            self.score_color = 'red'
            self.stats['deaths'] += 1
            self.canvas.after(2000, self.game_over)
        elif self.stats['score'] >= self.max_score:
            self.score_color = 'green'
            self.canvas.after(3000, self.level_manager)

        self.canvas.delete('scorebar')
        self.canvas.create_text(self.width-20, 20,
                                text=f'Skóre: {self.stats['score']}/{self.max_score}',
                                font='Verdana 25 bold', tags=('scorebar', 'UI'), anchor='ne',
                                fill=self.score_color)
        if not self.game_state == 'GAME_OVER':
            self.canvas.tag_raise('scorebar')
        else:
            self.canvas.tag_lower('scorebar', 'UI_PAUSE')


    def ship_motion(self, event):
        self.hrac.update_pos(event.x, event.y, self.width, self.height)

    def hrac_strielaj(self, event=None):
        if self.hrac.strielaj(self.hrac.x, self.hrac.y):
            self.stats['bullets_fired'] += 1

        if self.hrac.strely:
            self.to_animate.append(self.hrac.strely[-1])

    def bullet_check(self):
        for strela in self.enemy_strely:
            coords = self.canvas.bbox(strela.strela)
            if not coords:
                continue
            overlapping = self.canvas.find_overlapping(*coords)
            hit = False
            for item in overlapping:
                if getattr(self.hrac, 'ship', None) == item:
                    hit = True
                    strela.exists = False
                    self.canvas.delete(strela.strela)
                    self.hrac.damaged(0.5)
                    self.srdce = self.create_healthbar(self.hrac)
                    self.update_scorebar()
                    break
        for strela in self.hrac.strely:
            coords = self.canvas.bbox(strela.strela)
            if not coords:
                continue
            overlapping = self.canvas.find_overlapping(*coords)
            hit = False
            for item in overlapping:
                for nepriatel in self.nepriatelia:
                    # Ak zasiahnuty objekt je nepriatel
                    if getattr(nepriatel, 'ship', None) == item:
                        # Ak zasiahnuty nepriatel je mrtvy, preskocit
                        if getattr(nepriatel, 'dead', False):
                            continue
                        hit = True
                        damage = nepriatel.zasah()
                        if damage:
                            self.stats['score'] += damage
                            self.stats['cumulative_score'] += damage
                            self.stats['kills'] += 1
                        self.update_scorebar()
                        break
                # Znovu break, pretoze sme uz spracovali ten nepriatel
                if hit:
                    break
            # Chceme zmazat strelu po zasahu
            if hit:
                    self.stats['bullets_hit'] += 1
                    strela.exists = False
                    try:
                        self.canvas.delete(strela.strela)
                    except Exception:
                        pass
                    continue

            strela.update()
            if not strela.exists:
                try:
                    self.canvas.delete(strela.strela)
                except Exception:
                    pass
        self.enemy_strely = [s for s in self.enemy_strely if s.exists]
        self.hrac.strely = [s for s in self.hrac.strely if s.exists]

    def create_level(self, level):
        # PRE ISTOTU ABY SA NEGENEROVALI 2 LEVELY NA RAZ
        if self.level_spawning:
            return
        self.level_spawning = True
        try:
            # NESME BYT ZIADNY NEPRIATEL
            self.nepriatelia = []
            self.canvas.delete('nepriatel')
            levels = {
                1: self.level_1,
                2: self.level_2,
                3: self.level_3,
                4: self.level_4,
                5: self.level_5,
            }
            generuj = levels.get(level)
            generuj()
        finally:
            # TOTO MUSI BEZAT
            self.win.after(100, lambda: setattr(self, 'level_spawning', False))
    def level_manager(self):
        if self.game_state != 'PLAYING':
            self.canvas.after(2000, self.level_manager)
            return
        if self.stats['current_level'] == 5:
            self.stats['levels_completed'] += 1
            self.save_game(True)
            self.end_game()
            return
        self.stats['levels_completed'] += 1
        self.stats['score'] = 0
        self.hrac.health = 5
        self.stats['current_level'] += 1
        self.create_healthbar(self.hrac)
        self.create_level(self.stats['current_level'])
        self.calculate_max_score()
        self.update_scorebar()
        self.to_animate.append(self.nepriatelia)

    def create_enemy_bullet(self):
        self.enemy_bullet_images = []
        enemy_bullets = Pomocky.strihaj(Pomocky.project_path(
            'lode_obrazky', 'Nepriatelia', 'Projectiles', 'PNGs', 'Ray.png'), 4)
        for bullet in enemy_bullets:
            bullet = Pomocky.trim_obrazok(bullet)
            self.enemy_bullet_images.append(ImageTk.PhotoImage(bullet))

    def level(self, num, medzera, y, typ):
        nepriatelia = []
        zac_x = int((self.width // 2) - medzera * (num - 1) / 2)
        for i in range(num):
            nepriatel = Nepriatel(self.canvas, zac_x + i * medzera, y)
            nepriatel.create_ship(typ)
            nepriatelia.append(nepriatel)
        return nepriatelia

    def level_1(self):
        self.nepriatelia = self.level(num=5, medzera=50, y=150, typ='Frigate')

    def level_2(self):
        self.nepriatelia = self.level(num=4, medzera=65, y=150, typ='Frigate')
        self.nepriatelia += self.level(num=9, medzera=40, y=200, typ='Scout')

    def level_3(self):
        self.nepriatelia = self.level(num=3, medzera=70, y=150, typ='Battlecruiser')
        self.nepriatelia += self.level(num=7, medzera=50, y=220, typ='Frigate')
    
    def level_4(self):
        self.nepriatelia = self.level(num=3, medzera=70, y=145, typ='Battlecruiser')
        self.nepriatelia += self.level(num=7, medzera=50, y=205, typ='Frigate')
        self.nepriatelia += self.level(num=10, medzera=40, y=250, typ='Scout')
    
    def level_5(self):
        self.nepriatelia = self.level(num=1, medzera = 70, y=145, typ = 'Battlecruiser')
        self.nepriatelia += self.level(num=3, medzera = 70, y=205, typ = 'Battlecruiser')
        self.nepriatelia += self.level(num=5, medzera = 70, y=245, typ = 'Battlecruiser')
        self.nepriatelia += self.level(num=7, medzera = 70, y=305, typ = 'Battlecruiser')
        self.nepriatelia += self.level(num=9, medzera = 70, y=305, typ = 'Battlecruiser')
        
        

        
    def slucka(self):
        self.tick += 1

        # animovanie vesmiru
        for layer in getattr(self, 'bg_layers', []):
            dy = layer['rychlost']
            for cid in layer['ids']:
                self.canvas.move(cid, 0, dy)
                x, y = self.canvas.coords(cid)
                if y >= self.height:
                    self.canvas.coords(cid, x, y - self.height*2)

        # AK HRA JE ZASTAVENA, PRESKOCIT
        if self.game_state in ('TITLE', 'PAUSED', 'GAME_OVER'):
            self.canvas.after(15, self.slucka)
            return
        # hladke pohhnutie hraca k cielu
        self.hrac.step()

        # animovanie hraca a nepriatelov
        if self.tick % 3 == 0:
            for prvok in self.to_animate:
                if isinstance(prvok, list):
                    for nepriatel in prvok:
                        nepriatel.dalsia_faza()
                else:
                    prvok.dalsia_faza()

        self.nepriatelia = [n for n in self.nepriatelia if getattr(n, 'exists', True)]

        if self.tick % 1 == 0:   
            self.bullet_check()

        # Strielanie nepriatelov, len ak hrac zije
        if self.hrac.dead:
            pass
        else:
            for nepriatel in list(self.nepriatelia):
                if nepriatel.update_ai():
                    bullet = Strely('nepriatel', self.canvas, nepriatel.x, nepriatel.y + 16,
                            self.enemy_bullet_images)
                    self.enemy_strely.append(bullet)
                    self.to_animate.append(bullet)

        self.canvas.after(15, self.slucka)

Program()
