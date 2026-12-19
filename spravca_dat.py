import json
from datetime import datetime

class SpravcaDat:
    def __init__(self):
        self.data_json = 'game_log/data.json'
        self.saves_txt = 'game_log/saves.txt'
        self.clean_data = {
    "best": {
    "score": 0,
    "hp_lost": 999,
    "time": 99999,
    "levels_completed": 0,
    "kills": 0,
    "accuracy": 0
    },
    "statistics": {
    "time": 0,
    "score": 0,
    "levels_completed": 0,
    "kills": 0,
    "bullets_hit": 0,
    "bullets_fired": 0,
    "hp_lost": 0,
    "deaths": 0
    }
}
    
    def load(self):
        with open(self.data_json, 'r', encoding='utf8') as subor:
            return json.load(subor)
    
    def save(self, data):
        with open(self.data_json, 'w', encoding='utf8') as subor:
            json.dump(data, subor, indent=2)
    
    def save_recent(self, stats):
        time = datetime.now().strftime('%d.%m.%Y %H:%M:%S')
        try:
            accuracy = (stats['bullets_hit'] / stats['bullets_fired']) * 100
        except ZeroDivisionError:
            accuracy = 0.0

        line = (f'{time:<20} | ' + 
                f'{stats['cumulative_score']:^5} | ' + 
                f'{stats['levels_completed']:^3} | ' + 
                f'{stats['kills']:^6} | ' + 
                f'{stats['hp_lost']:^7} | ' +
                f'{round(stats['time']/60, 2):<9} | ' +
                f'{accuracy:^8.1f}%\n')
        
        with open(self.saves_txt, 'a', encoding='utf8') as sub:
            sub.write(line)
    
    def lifetime_save(self, save_stats):
        stats_json = self.load()

        for stat_name in stats_json['statistics']:
            stats_json['statistics'][stat_name] += save_stats[stat_name]

        self.save(stats_json)
    
    def best_save(self, save_stats, is_full_game):
        stats_json = self.load()
        try:
            accuracy = (save_stats.get('bullets_hit',0) / max(1, save_stats.get('bullets_fired',0))) * 100
        except ZeroDivisionError:
            accuracy = 0.0

        if is_full_game and accuracy > stats_json['best']['accuracy']:
            stats_json['best']['accuracy'] = accuracy

        for stat_name in stats_json['best']:
            if stat_name in ('hp_lost', 'time') and is_full_game:
                try:
                    if float(save_stats.get(stat_name, float('inf'))) < float(stats_json['best'].get(stat_name, float('inf'))):
                        stats_json['best'][stat_name] = save_stats.get(stat_name, stats_json['best'][stat_name])
                except Exception:
                    pass
            elif stat_name != 'accuracy':
                if save_stats[stat_name] > stats_json['best'][stat_name]:
                    stats_json['best'][stat_name] = save_stats[stat_name]

        self.save(stats_json)

    def data_wipe(self):
        with open(self.data_json, 'w', encoding='utf8') as data:
            json.dump(self.clean_data, data, indent=2)

        with open(self.saves_txt, 'w', encoding='utf8') as sub:
            sub.write(
                'DÁTUM A ČAS          | SKÓRE | LVL | ZABITÍ | STRATA HP | ČAS (m) | PRESNOSŤ\n'
                '----------------------------------------------------------------------------\n'
            )


if __name__ == '__main__':
    data_manager = SpravcaDat()
    data_manager.data_wipe()
