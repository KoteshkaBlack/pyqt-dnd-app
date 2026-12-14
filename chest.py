import json

class ReferenceBook:
    """Класс-хранилище всех справочных данных"""

    def __init__(self, json_file='animals.json'):
        self.json_file = json_file
        self.load_data()

    def load_data(self):
        """Загружает данные из JSON файла"""
        try:
            with open(self.json_file, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        except FileNotFoundError:
            # Если файла нет, создаем пустую структуру
            self.data = {
                "backgrounds": [],
                "classes": [],
                "races": [],
                "weapons": [],
                "armor": [],
                "tool_sets": [],
                "languages": [],
                "items": [],
                "auto_complete": {},
                "class_info": {},
                "background_info": {}
            }
            self.save_data()

    def save_data(self):
        """Сохраняет данные в JSON файл"""
        with open(self.json_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    # Геттеры для разных категорий
    def get_backgrounds(self):
        return self.data.get('backgrounds', [])

    def get_classes(self):
        return self.data.get('classes', [])

    def get_races(self):
        return self.data.get('races', [])

    def get_weapons(self):
        return self.data.get('weapons', [])

    def get_armor(self):
        return self.data.get('armor', [])

    def get_tool_sets(self):
        return self.data.get('tool_sets', [])

    def get_languages(self):
        return self.data.get('languages', [])

    def get_items(self):
        return self.data.get('items', [])

    def get_auto_complete(self, class_name=None):
        if class_name:
            return self.data.get('auto_complete', {}).get(class_name, [])
        return self.data.get('auto_complete', {})

    def get_class_info(self, class_name):
        """Возвращает информацию о классе"""
        return self.data.get('class_info', {}).get(class_name, {})

    def get_background_info(self, background_name):
        """Возвращает информацию о предыстории"""
        return self.data.get('background_info', {}).get(background_name, {})

    # Сеттеры для добавления новых элементов (если нужны)
    def add_background(self, background):
        if background not in self.data['backgrounds']:
            self.data['backgrounds'].append(background)
            self.save_data()
            return True
        return False

    def add_class(self, class_name):
        if class_name not in self.data['classes']:
            self.data['classes'].append(class_name)
            self.save_data()
            return True
        return False

    def add_race(self, race):
        if race not in self.data['races']:
            self.data['races'].append(race)
            self.save_data()
            return True
        return False

    def add_weapon(self, weapon):
        if weapon not in self.data['weapons']:
            self.data['weapons'].append(weapon)
            self.save_data()
            return True
        return False

    def add_armor(self, armor):
        if armor not in self.data['armor']:
            self.data['armor'].append(armor)
            self.save_data()
            return True
        return False

    def add_tool_set(self, tool_set):
        if tool_set not in self.data['tool_sets']:
            self.data['tool_sets'].append(tool_set)
            self.save_data()
            return True
        return False

    def add_language(self, language):
        if language not in self.data['languages']:
            self.data['languages'].append(language)
            self.save_data()
            return True
        return False

    def add_item(self, item):
        if item not in self.data['items']:
            self.data['items'].append(item)
            self.save_data()
            return True
        return False

    def add_auto_complete(self, class_name, abilities):
        """Добавляет автозаполнение для класса"""
        self.data['auto_complete'][class_name] = abilities
        self.save_data()

    def get_race_features(self, race_name):
        """Возвращает особенности расы"""
        race_info = self.data.get('race_info', {})
        if race_name in race_info:
            return race_info[race_name].get('особенности', [])
        return []

    def get_race_languages(self, race_name):
        """Возвращает информацию о языках расы"""
        race_info = self.data.get('race_info', {})
        if race_name in race_info:
            return race_info[race_name].get('языки', {})
        return {}

    def get_races_with_info(self):
        """Возвращает список рас с полной информацией"""
        races = self.data.get('races', [])
        race_info = self.data.get('race_info', {})
        result = []

        for race in races:
            if isinstance(race, dict):
                race_name = race.get('название', '')
            else:
                race_name = race

            info = race_info.get(race_name, {})
            result.append({
                'название': race_name,
                'особенности': info.get('особенности', [])
            })

        return result

    def get_classes_with_info(self):
        """Возвращает список классов с полной информацией"""
        classes = self.data.get('classes', [])
        class_info = self.data.get('class_info', {})
        result = []

        for class_name in classes:
            info = class_info.get(class_name, {})
            result.append({
                'название': class_name,
                'классовые_умения': info.get('классовые_умения', [])
            })

        return result