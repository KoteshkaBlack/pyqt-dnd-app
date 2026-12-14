import sys
import json
import random
import re
from PyQt5.QtWidgets import (QApplication, QWidget, QGridLayout, QHBoxLayout,
                             QVBoxLayout, QLineEdit, QComboBox, QLabel,
                             QCheckBox, QFrame, QGroupBox, QSizePolicy,
                             QScrollArea, QTextEdit, QPushButton, QStackedWidget,
                             QMainWindow, QDialog, QTableWidget, QTableWidgetItem, QHeaderView, QListWidget)
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QFont, QPixmap
from chest import ReferenceBook


class FlyingPet(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.sprites = {
            'fly_half': QPixmap('pic/fly1.png'),
            'fly_open': QPixmap('pic/fly2.png'),
            'hover': QPixmap('pic/parit.png')
        }

        self.sprite_size = 64
        for key in self.sprites:
            self.sprites[key] = self.sprites[key].scaled(
                self.sprite_size, self.sprite_size,
                Qt.KeepAspectRatio, Qt.SmoothTransformation
            )

        self.setPixmap(self.sprites['hover'])
        self.resize(self.sprite_size, self.sprite_size)

        self.dx = random.choice([-2, 2])
        self.dy = random.choice([-2, 2])
        self.speed = 2

        self.animation_frame = 0
        self.is_hovering = False
        self.hover_counter = 0

        self.move_timer = QTimer(self)
        self.move_timer.timeout.connect(self.move_pet)
        self.move_timer.start(30)

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update_sprite)
        self.anim_timer.start(300)

    def move_pet(self):
        parent = self.parent()
        if not parent:
            return

        current_pos = self.pos()
        new_x = current_pos.x() + self.dx
        new_y = current_pos.y() + self.dy

        parent_width = parent.width() - self.width()
        parent_height = parent.height() - self.height()

        if new_x <= 0 or new_x >= parent_width:
            self.dx = -self.dx
            if random.random() > 0.7:
                self.dy = random.choice([-2, 2])

        if new_y <= 0 or new_y >= parent_height:
            self.dy = -self.dy
            if random.random() > 0.7:
                self.dx = random.choice([-2, 2])

        new_x = max(0, min(new_x, parent_width))
        new_y = max(0, min(new_y, parent_height))

        self.move(new_x, new_y)

        self.hover_counter += 1
        if self.hover_counter > 100:
            self.hover_counter = 0
            if random.random() > 0.8:
                self.is_hovering = True
                self.dx = 0
                self.dy = 0
                QTimer.singleShot(1500, self.stop_hovering)

    def stop_hovering(self):
        self.is_hovering = False
        self.dx = random.choice([-2, 2])
        self.dy = random.choice([-2, 2])

    def update_sprite(self):
        if self.is_hovering:
            self.setPixmap(self.sprites['hover'])
        else:
            if self.animation_frame == 0:
                self.setPixmap(self.sprites['fly_half'])
                self.animation_frame = 1
            else:
                self.setPixmap(self.sprites['fly_open'])
                self.animation_frame = 0


class CharacterSheet(QWidget):
    def __init__(self):
        super().__init__()

        self.reference = ReferenceBook('animals.json')

        self.load_state()

        self.saving_throw_checkboxes = {}
        self.skill_checkboxes = {}
        self.background_skills = []
        self.current_hit_dice = ""
        self.skills_info_text = ""

        self.stacked_widget = QStackedWidget()

        self.page1 = QWidget()
        self.page2 = QWidget()

        self.initUI()
        self.load_saved_data()

        self.pet = FlyingPet(self)
        self.pet.raise_()
        self.pet.move(300, 200)

        QTimer.singleShot(500, self.update_class_abilities)

    def create_block(self, title, bg_color="#E0E0E0"):
        block = QFrame()
        block.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 1px solid #999;
                border-radius: 5px;
                padding: 5px;
            }}
            QLabel {{
                border: none;
                background: transparent;
            }}
            QLineEdit {{
                border: 1px solid #ccc;
                border-radius: 2px;
                padding: 2px;
                background: white;
            }}
            QCheckBox {{
                border: none;
                background: transparent;
            }}
        """)

        layout = QVBoxLayout()
        layout.setSpacing(3)
        layout.setContentsMargins(5, 5, 5, 5)

        if title:
            title_label = QLabel(title)
            title_font = QFont()
            title_font.setPointSize(12)
            title_font.setBold(True)
            title_label.setFont(title_font)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setStyleSheet("border: none; background: transparent;")
            layout.addWidget(title_label)

        block.setLayout(layout)
        return block, layout

    def add_input_row(self, layout, labels, font_size=9, alignment=Qt.AlignLeft):
        row = QHBoxLayout()
        row.setSpacing(5)

        inputs = []
        for label_text in labels:
            if label_text:
                label = QLabel(label_text)
                label_font = QFont()
                label_font.setPointSize(font_size)
                label.setFont(label_font)
                label.setStyleSheet("border: none; background: transparent;")
                row.addWidget(label)

            input_field = QLineEdit()
            input_field.setPlaceholderText("___")
            input_font = QFont()
            input_font.setPointSize(font_size)
            input_field.setFont(input_font)
            if alignment:
                input_field.setAlignment(alignment)
            inputs.append(input_field)
            row.addWidget(input_field)

        layout.addLayout(row)
        return inputs

    def add_checkbox_row(self, layout, label_text, font_size=9):
        row = QHBoxLayout()
        row.setSpacing(5)

        checkbox = QCheckBox(label_text)
        checkbox_font = QFont()
        checkbox_font.setPointSize(font_size)
        checkbox.setFont(checkbox_font)
        checkbox.setStyleSheet("border: none; background: transparent;")

        input_field = QLineEdit()
        input_field.setPlaceholderText("___")
        input_field.setMaximumWidth(60)
        input_field.setAlignment(Qt.AlignCenter)
        input_font = QFont()
        input_font.setPointSize(font_size)
        input_field.setFont(input_font)

        def on_text_changed(text):
            if text:
                try:
                    value = int(text)
                    if value > 20:
                        input_field.setText(str(20))
                except ValueError:
                    pass

        input_field.textChanged.connect(on_text_changed)

        row.addWidget(checkbox)
        row.addStretch()
        row.addWidget(input_field)
        layout.addLayout(row)

        return checkbox, input_field

    def setup_stat_with_modifier(self, layout, font_size=9):
        value_row = self.add_input_row(layout, ["Значение"], font_size=font_size, alignment=Qt.AlignCenter)
        value_input = value_row[0]

        mod_row = self.add_input_row(layout, ["Модификатор"], font_size=font_size, alignment=Qt.AlignCenter)
        mod_input = mod_row[0]
        mod_input.setReadOnly(True)
        mod_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: #F0F0F0;")

        def on_value_changed(text):
            if text:
                try:
                    value = int(text)
                    if value < 0:
                        value = 0
                        value_input.setText("0")
                    elif value > 20:
                        value = 20
                        value_input.setText("20")

                    modifier = (value - 10) // 2
                    if modifier >= 0:
                        mod_input.setText(f"+{modifier}")
                    else:
                        mod_input.setText(str(modifier))
                except ValueError:
                    value_input.setText("")
                    mod_input.setText("")
            else:
                mod_input.setText("")

        value_input.textChanged.connect(on_value_changed)

        return value_input, mod_input

    def setup_skill_row(self, layout, label_text, modifier_input, prof_bonus_input, font_size=8):
        row = QHBoxLayout()
        row.setSpacing(5)

        checkbox = QCheckBox(label_text)
        checkbox_font = QFont()
        checkbox_font.setPointSize(font_size)
        checkbox.setFont(checkbox_font)
        checkbox.setStyleSheet("border: none; background: transparent;")

        result_input = QLineEdit()
        result_input.setPlaceholderText("___")
        result_input.setMaximumWidth(60)
        result_input.setAlignment(Qt.AlignCenter)
        result_input.setReadOnly(True)
        result_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: #F0F0F0;")
        result_font = QFont()
        result_font.setPointSize(font_size)
        result_input.setFont(result_font)

        def update_value():
            try:
                mod_text = modifier_input.text()
                if not mod_text:
                    result_input.setText("")
                    return

                mod_value = int(mod_text.replace('+', ''))

                total = mod_value

                if checkbox.isChecked():
                    prof_text = prof_bonus_input.text()
                    if prof_text:
                        prof_value = int(prof_text.replace('+', ''))
                        total += prof_value

                if total >= 0:
                    result_input.setText(f"+{total}")
                else:
                    result_input.setText(str(total))
            except (ValueError, AttributeError):
                result_input.setText("")

        checkbox.stateChanged.connect(update_value)
        modifier_input.textChanged.connect(update_value)
        prof_bonus_input.textChanged.connect(update_value)

        row.addWidget(checkbox)
        row.addStretch()
        row.addWidget(result_input)
        layout.addLayout(row)

        return checkbox, result_input

    def on_class_changed(self, text):
        if text == "":
            for i in range(6):
                self.left_abilities[i].clear()
            self.clear_class_info()
            self.clear_weapons_table()
            return

        class_info = self.reference.get_class_info(text)
        if class_info:
            self.fill_class_info(class_info)

        abilities = self.reference.get_auto_complete(text)
        if abilities:
            for i, ability in enumerate(abilities):
                if i < 6:
                    self.left_abilities[i].setText(ability)
            for i in range(len(abilities), 6):
                self.left_abilities[i].clear()

    def fill_background_equipment(self, background_info):
        """Заполняет дополнительное снаряжение из предыстории"""
        if not hasattr(self, 'right_equip_rows') or not hasattr(self, 'right_equip_layout'):
            return

        equipment = background_info.get('снаряжение', [])

        # Полностью очищаем правую колонку
        for widget in self.right_equip_rows[:]:
            if isinstance(widget, QLineEdit):
                self.right_equip_layout.removeWidget(widget)
                widget.deleteLater()
        self.right_equip_rows.clear()

        # Заполняем предметами из предыстории
        for item in equipment:
            new_input = QLineEdit()
            new_input.setText(item)
            new_input.setPlaceholderText("___")
            new_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
            new_input.textChanged.connect(lambda text, side='right': self.check_equip_rows(side))
            self.right_equip_rows.append(new_input)
            self.right_equip_layout.addWidget(new_input)

        # Добавляем пустые строки, чтобы всего было 7 строк
        current_count = len(self.right_equip_rows)
        for i in range(7 - current_count):
            new_input = QLineEdit()
            new_input.setPlaceholderText("___")
            new_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
            new_input.textChanged.connect(lambda text, side='right': self.check_equip_rows(side))
            self.right_equip_rows.append(new_input)
            self.right_equip_layout.addWidget(new_input)

    def on_class_edited(self, text):
        if text == "":
            for i in range(6):
                self.left_abilities[i].clear()

    def clear_class_info(self):
        for checkbox in self.saving_throw_checkboxes.values():
            checkbox.setChecked(False)

        for skill, checkbox in self.skill_checkboxes.items():
            if not hasattr(self, 'background_skills') or skill not in self.background_skills:
                checkbox.setChecked(False)

        if hasattr(self, 'dice_max_input'):
            self.dice_max_input.clear()

        self.current_hit_dice = ""

        self.skills_info_text = ""

        # Снимаем галочки брони
        if hasattr(self, 'armor_light_checkbox'):
            self.armor_light_checkbox.setChecked(False)
            self.armor_medium_checkbox.setChecked(False)
            self.armor_heavy_checkbox.setChecked(False)
            self.armor_shield_checkbox.setChecked(False)

        # Очищаем поля оружия и инструментов
        if hasattr(self, 'weapons_input'):
            self.weapons_input.clear()
        if hasattr(self, 'tools_input'):
            self.tools_input.clear()

        # Очищаем начальное обмундирование
        if hasattr(self, 'left_equip_rows'):
            for row in self.left_equip_rows:
                row.deleteLater()
            self.left_equip_rows = []
            if hasattr(self, 'left_equip_layout'):
                self.clear_layout(self.left_equip_layout)

        self.update_info_label()

        self.update_initiative_cell()
        self.update_passive_perception_cell()

        self.update_class_abilities()
        self.clear_weapons_table()

    def fill_class_info(self, class_info):
        self.clear_class_info()

        class_name = self.class_combo.currentText()

        saving_throws = class_info.get('спасброски', [])
        for save in saving_throws:
            if save in self.saving_throw_checkboxes:
                self.saving_throw_checkboxes[save].setChecked(True)

        skills_data = class_info.get('навыки', {})
        skills_to_take = skills_data.get('количество', 0)
        available_skills = skills_data.get('список', [])

        if available_skills and skills_to_take > 0:
            self.skills_info_text = f"{class_name}: выберите {skills_to_take} навык(а) из: {', '.join(available_skills)}"
        else:
            self.skills_info_text = ""

        hit_dice = class_info.get('кость_хитов', '')
        if hit_dice and hasattr(self, 'dice_max_input'):
            self.current_hit_dice = hit_dice
            self.update_hit_dice()

        self.update_proficiencies(class_info)

        self.update_info_label()

        QTimer.singleShot(100, self.calculate_ac)
        QTimer.singleShot(300, self.update_weapons_table)

        self.update_initiative_cell()
        self.update_passive_perception_cell()

        self.update_class_abilities()

    def update_hit_dice(self):
        if not hasattr(self, 'current_hit_dice') or not self.current_hit_dice:
            return

        level_text = ""
        if hasattr(self, 'level_input'):
            level_text = self.level_input.text()

        try:
            level = int(level_text) if level_text else 1
            if level < 1:
                level = 1
        except ValueError:
            level = 1

        hit_dice_display = f"{level}{self.current_hit_dice}"

        if hasattr(self, 'dice_max_input'):
            self.dice_max_input.setText(hit_dice_display)

    def on_background_changed(self, text):
        if text == "":
            self.clear_background_info()
            return

        background_info = self.reference.get_background_info(text)
        if background_info:
            self.fill_background_info(background_info)
            self.update_coins_from_background()

        self.update_passive_perception_cell()

    def clear_background_info(self):
        if hasattr(self, 'background_skills'):
            for skill in self.background_skills:
                if skill in self.skill_checkboxes:
                    self.skill_checkboxes[skill].setChecked(False)
            self.background_skills = []

        if hasattr(self, 'languages_info_label'):
            self.languages_info_label.hide()
            self.languages_info_label.setText("")

        if hasattr(self, 'languages_input'):
            self.languages_input.clear()

        # Очищаем снаряжение из предыстории (только те строки, которые заполнены)
        if hasattr(self, 'right_equip_rows'):
            for row in self.right_equip_rows:
                row.clear()

        self.update_info_label()

    def fill_background_info(self, background_info):
        background_name = self.background_combo.currentText()

        self.clear_background_info()

        skills = background_info.get('навыки', [])
        self.background_skills = skills
        for skill in skills:
            if skill in self.skill_checkboxes:
                self.skill_checkboxes[skill].setChecked(True)

        languages_data = background_info.get('языки', {})
        languages_to_take = languages_data.get('количество', 0)
        available_languages = languages_data.get('список', [])

        if available_languages and languages_to_take > 0:
            languages_text = f"{background_name}: выберите {languages_to_take} язык(а) из: {', '.join(available_languages)}"
            if hasattr(self, 'languages_info_label'):
                self.languages_info_label.setText(languages_text)
                self.languages_info_label.show()

        # Добавляем снаряжение из предыстории
        self.fill_background_equipment(background_info)

        self.update_info_label()

    def clear_weapons_table(self):
        """Очищает таблицу оружия"""
        if not hasattr(self, 'weapon_rows') or not hasattr(self, 'weapons_container'):
            return

        # Сохраняем пользовательские данные (только если есть)
        if hasattr(self, 'saved_state'):
            for i, row_inputs in enumerate(self.weapon_rows):
                for j, input_field in enumerate(row_inputs):
                    key = f'weapon_table_{i}_{j}'
                    if key in self.saved_state:
                        del self.saved_state[key]

        # Очищаем существующие строки
        for row_inputs in self.weapon_rows[:]:
            for input_field in row_inputs:
                input_field.deleteLater()
        self.weapon_rows.clear()

        # Очищаем контейнер
        self.clear_layout(self.weapons_container)

        # Добавляем 6 пустых строк
        for i in range(6):
            self.add_weapon_row()
    def update_info_label(self):
        if not hasattr(self, 'info_label'):
            return

        info_text_parts = []

        if self.skills_info_text:
            info_text_parts.append(self.skills_info_text)

        race = self.race_combo.currentText()
        level_text = self.level_input.text() if hasattr(self, 'level_input') else ""
        try:
            level = int(level_text) if level_text else 1
            if level < 1:
                level = 1
        except ValueError:
            level = 1

        base_points = 72
        race_points = 0
        race_text = ""

        if race == "Человек":
            race_points = 6
            race_text = "Человек: +1 ко всем (+6)"
        elif race == "Эльф":
            race_points = 2
            race_text = "Эльф: +2 к Ловкости (+2)"
        elif race == "Тифлинг":
            race_points = 3
            race_text = "Тифлинг: +1 к Инт, +2 к Хар (+3)"
        else:
            if race:
                race_text = f"{race}: без расовых бонусов"
            else:
                race_text = ""

        if race:
            level_bonus = 0
            level_breakpoints = [4, 8, 12, 16, 19]
            for bp in level_breakpoints:
                if level >= bp:
                    level_bonus += 2

            total_points = base_points + race_points + level_bonus
            stats_text = f"Очки характеристик: {total_points} (база {base_points} + {race_text} + уровень {level}: +{level_bonus})"
            info_text_parts.append(stats_text)

        if info_text_parts:
            self.info_label.setText("\n\n".join(info_text_parts))
            self.info_label.show()

    def update_proficiencies(self, class_info):
        """Обновляет информацию о владении доспехами, оружием и инструментами"""
        if not hasattr(self, 'weapons_input') or not hasattr(self, 'tools_input'):
            return

        # Обновляем чекбоксы брони
        armor_prof = class_info.get('ношение_брони', [])

        self.armor_light_checkbox.setChecked(False)
        self.armor_medium_checkbox.setChecked(False)
        self.armor_heavy_checkbox.setChecked(False)
        self.armor_shield_checkbox.setChecked(False)

        if "Лёгкая броня" in armor_prof:
            self.armor_light_checkbox.setChecked(True)
        if "Средняя броня" in armor_prof:
            self.armor_medium_checkbox.setChecked(True)
        if "Тяжёлая броня" in armor_prof:
            self.armor_heavy_checkbox.setChecked(True)
        if "Щиты" in armor_prof:
            self.armor_shield_checkbox.setChecked(True)

        # Обновляем поле оружия
        weapon_prof = class_info.get('владение_оружием', [])
        weapon_text = ""
        if weapon_prof:
            weapon_text = ", ".join(weapon_prof)
        self.weapons_input.setText(weapon_text)

        # Обновляем поле инструментов
        tool_prof = class_info.get('владение_инструментами', [])
        tool_text = ""
        if tool_prof:
            tool_text = ", ".join(tool_prof)
        self.tools_input.setText(tool_text)

        # Обновляем начальное обмундирование (левая колонка)
        starting_gear = class_info.get('начальное_обмундирование', [])
        needed_rows = len(starting_gear) if starting_gear else 1

        # Очищаем существующие строки
        for widget in self.left_equip_rows:
            widget.deleteLater()
        self.left_equip_rows = []
        self.clear_layout(self.left_equip_layout)

        # Создаем новые строки
        for i, item in enumerate(starting_gear):
            if isinstance(item, dict) and item.get('choices') and len(item['choices']) > 0:
                combo = QComboBox()
                combo.addItem("")
                combo.addItems(item['choices'])
                combo.setStyleSheet("""
                    QComboBox {
                        border: 1px solid #ccc;
                        border-radius: 2px;
                        padding: 2px;
                        background: white;
                    }
                """)
                combo.setMinimumHeight(25)
                combo.setToolTip(item['text'])

                # Сохраняем ссылку для отслеживания изменений
                combo.currentTextChanged.connect(lambda text, idx=i: self.on_starting_gear_changed(idx, text))

                self.left_equip_rows.append(combo)
                self.left_equip_layout.addWidget(combo)
            else:
                text = item if isinstance(item, str) else item.get('text', '')
                equip_input = QLineEdit()
                equip_input.setText(text)
                equip_input.setReadOnly(True)
                equip_input.setStyleSheet(
                    "border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: #F5F5F5;")
                self.left_equip_rows.append(equip_input)
                self.left_equip_layout.addWidget(equip_input)

        # Показываем нужные строки
        for i in range(needed_rows):
            self.left_equip_rows[i].show()

        # Восстанавливаем сохраненные значения
        self.restore_starting_gear_selections()

    def clear_layout(self, layout):
        """Очищает layout от всех виджетов"""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def restore_starting_gear_selections(self):
        """Восстанавливает выбранные значения в выпадающих списках начального обмундирования"""
        if not hasattr(self, 'left_equip_rows') or not hasattr(self, 'saved_state'):
            return

        for i, widget in enumerate(self.left_equip_rows):
            if isinstance(widget, QComboBox):
                key = f'starting_gear_choice_{i}'
                if key in self.saved_state:
                    saved_value = self.saved_state[key]
                    if saved_value:
                        index = widget.findText(saved_value)
                        if index >= 0:
                            widget.setCurrentIndex(index)

        # Обновляем таблицу оружия после восстановления выбранных значений
        QTimer.singleShot(200, self.update_weapons_table)

    def on_starting_gear_changed(self, index, text):
        """Сохраняет выбранное значение при изменении и пересчитывает AC"""
        if text:
            self.save_state()
        self.calculate_ac()
        self.update_weapons_table()  # Обновляем таблицу оружия

    def open_reference_window(self, title, items_list):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setMinimumWidth(800)
        dialog.setMinimumHeight(600)

        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        search_label = QLabel("Поиск:")
        search_input = QLineEdit()
        search_input.setPlaceholderText("Введите текст для поиска...")
        search_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 5px;")

        # Для рас и классов используем QListWidget
        if title in ["Расы", "Классы", "Наборы инструментов", "Предыстории"]:
            list_widget = QListWidget()
            list_widget.setStyleSheet("""
                QListWidget {
                    border: 1px solid #ccc;
                    border-radius: 2px;
                    background: white;
                    padding: 5px;
                }
                QListWidget::item {
                    padding: 5px;
                }
                QListWidget::item:selected {
                    background-color: #4CAF50;
                    color: white;
                }
            """)

            def show_details(item_name):
                detail_dialog = QDialog(dialog)
                detail_dialog.setWindowTitle(item_name)
                detail_dialog.setMinimumWidth(500)
                detail_dialog.setMinimumHeight(400)

                detail_layout = QVBoxLayout()

                text_edit = QTextEdit()
                text_edit.setReadOnly(True)
                text_edit.setStyleSheet("""
                    QTextEdit {
                        border: 1px solid #ccc;
                        border-radius: 5px;
                        padding: 10px;
                        background: white;
                        font-size: 11px;
                    }
                """)

                if title == "Расы":
                    features = self.reference.get_race_features(item_name)
                    content = f"<h2>{item_name}</h2>"
                    for feature in features:
                        clean_feature = feature.replace('**', '').lstrip('-').strip()
                        content += f"<p>• {clean_feature}</p>"
                    text_edit.setHtml(content)

                elif title == "Классы":
                    class_info = self.reference.get_class_info(item_name)
                    if class_info and 'классовые_умения' in class_info:
                        abilities = class_info['классовые_умения']
                        content = f"<h2>{item_name}</h2>"
                        for ability in abilities:
                            clean_ability = ability.replace('**', '').lstrip('-').strip()
                            content += f"<p>• {clean_ability}</p>"
                        text_edit.setHtml(content)

                elif title == "Предыстории":
                    background_info = self.reference.get_background_info(item_name)
                    if background_info:
                        content = f"<h2>{item_name}</h2>"

                        # Показываем только особенности
                        features = background_info.get('особенности', [])
                        if features:
                            for feature in features:
                                clean_feature = feature.replace('**', '').lstrip('-').strip()
                                content += f"<p>{clean_feature}</p>"
                        else:
                            content += "<p>Нет описания</p>"

                        text_edit.setHtml(content)

                elif title == "Наборы инструментов":
                    # Находим нужный набор по названию
                    for tool_set in self.reference.get_tool_sets():
                        if tool_set.startswith(item_name):
                            parts = tool_set.split(" - ", 1)
                            if len(parts) == 2:
                                content = f"<h2>{item_name}</h2><p>{parts[1]}</p>"
                                text_edit.setHtml(content)
                            break

                detail_layout.addWidget(text_edit)

                close_btn = QPushButton("Закрыть")
                close_btn.setMaximumWidth(100)
                close_btn.clicked.connect(detail_dialog.accept)

                btn_layout = QHBoxLayout()
                btn_layout.addStretch()
                btn_layout.addWidget(close_btn)
                detail_layout.addLayout(btn_layout)

                detail_dialog.setLayout(detail_layout)
                detail_dialog.exec_()

            def update_list():
                search_text = search_input.text().lower()
                list_widget.clear()

                if title == "Расы":
                    items = self.reference.get_races()
                elif title == "Наборы инструментов":
                    items = self.reference.get_tool_sets()
                    items = [item.split(" - ")[0] for item in items]
                elif title == "Предыстории":
                    items = self.reference.get_backgrounds()
                else:
                    items = self.reference.get_classes()

                if search_text:
                    items = [item for item in items if search_text in item.lower()]

                for item in items:
                    list_widget.addItem(item)

            list_widget.itemDoubleClicked.connect(lambda item: show_details(item.text()))
            search_input.textChanged.connect(update_list)
            update_list()

            layout.addWidget(search_label)
            layout.addWidget(search_input)
            layout.addWidget(list_widget, 1)

        else:
            # Для остальных категорий (оружие, броня и т.д.) используем QTableWidget
            table = QTableWidget()
            table.setAlternatingRowColors(True)
            table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            table.setStyleSheet("""
                QTableWidget {
                    border: 1px solid #ccc;
                    border-radius: 2px;
                    background: white;
                    gridline-color: #ddd;
                }
                QTableWidget::item {
                    padding: 5px;
                }
                QHeaderView::section {
                    background-color: #E8E8E8;
                    padding: 5px;
                    border: 1px solid #ccc;
                    font-weight: bold;
                }
            """)

            def update_table():
                search_text = search_input.text().lower()

                if not search_text:
                    filtered_items = items_list
                else:
                    filtered_items = [item for item in items_list if search_text in item.lower()]

                sections = []
                current_section = []
                section_titles = []

                for item in filtered_items:
                    if item == "":
                        continue
                    elif item.endswith(":") or (
                            item.startswith("Простое") or item.startswith("Воинское") or item.startswith(
                        "Лёгкая") or item.startswith("Средняя") or item.startswith("Тяжёлая") or item == "Щиты:"):
                        if current_section:
                            sections.append(current_section)
                            current_section = []
                        section_titles.append(item.rstrip(':'))
                    else:
                        current_section.append(item)

                if current_section:
                    sections.append(current_section)

                table.clear()
                if title == "Оружие":
                    table.setColumnCount(5)
                    table.setHorizontalHeaderLabels(["Название", "Урон", "Вес", "Стоимость", "Свойства"])
                elif title == "Броня":
                    table.setColumnCount(6)
                    table.setHorizontalHeaderLabels(["Название", "Класс брони", "Сила", "Скрытность", "Вес", "Цена"])
                else:
                    table.setColumnCount(1)
                    table.setHorizontalHeaderLabels(["Название"])
                    table.setRowCount(len(filtered_items))
                    for row, item in enumerate(filtered_items):
                        if not item.endswith(":") and item != "":
                            table.setItem(row, 0, QTableWidgetItem(item))
                    table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
                    return

                row = 0
                for section_idx, section in enumerate(sections):
                    if section_idx < len(section_titles):
                        section_header = QTableWidgetItem(section_titles[section_idx])
                        section_header.setBackground(Qt.lightGray)
                        section_header.setFlags(section_header.flags() & ~Qt.ItemIsEditable)
                        font = QFont()
                        font.setBold(True)
                        section_header.setFont(font)
                        table.insertRow(row)
                        table.setSpan(row, 0, 1, table.columnCount())
                        table.setItem(row, 0, section_header)
                        row += 1

                    for item in section:
                        if title == "Оружие":
                            parts = item.split(" - ")
                            if len(parts) == 2:
                                name = parts[0]
                                details = parts[1].split(", ")

                                damage = ""
                                weight = ""
                                cost = ""
                                properties = ""

                                for detail in details:
                                    if "к" in detail and (
                                            "дробящее" in detail or "колющее" in detail or "режущее" in detail or "рубящее" in detail or "урон" in detail):
                                        damage = detail
                                    elif "фунт" in detail:
                                        weight = detail
                                    elif "зм" in detail or "см" in detail or "мм" in detail:
                                        cost = detail
                                    else:
                                        if properties:
                                            properties += ", "
                                        properties += detail

                                table.insertRow(row)
                                table.setItem(row, 0, QTableWidgetItem(name))
                                table.setItem(row, 1, QTableWidgetItem(damage))
                                table.setItem(row, 2, QTableWidgetItem(weight))
                                table.setItem(row, 3, QTableWidgetItem(cost))
                                table.setItem(row, 4, QTableWidgetItem(properties))
                                row += 1

                        elif title == "Броня":
                            parts = item.split(" - ")
                            if len(parts) == 2:
                                name = parts[0]
                                details = parts[1].split(", ")

                                armor_class = ""
                                strength = ""
                                stealth = ""
                                weight = ""
                                cost = ""

                                for detail in details:
                                    if detail.startswith("КБ:"):
                                        armor_class = detail.replace("КБ:", "").strip()
                                    elif detail.startswith("Сила:"):
                                        strength = detail.replace("Сила:", "").strip()
                                    elif detail.startswith("Скрытность:"):
                                        stealth = detail.replace("Скрытность:", "").strip()
                                    elif detail.startswith("Вес:"):
                                        weight = detail.replace("Вес:", "").strip()
                                    elif detail.startswith("Цена:"):
                                        cost = detail.replace("Цена:", "").strip()

                                table.insertRow(row)
                                table.setItem(row, 0, QTableWidgetItem(name))
                                table.setItem(row, 1, QTableWidgetItem(armor_class if armor_class else "-"))
                                table.setItem(row, 2, QTableWidgetItem(strength if strength else "-"))
                                table.setItem(row, 3, QTableWidgetItem(stealth if stealth else "-"))
                                table.setItem(row, 4, QTableWidgetItem(weight))
                                table.setItem(row, 5, QTableWidgetItem(cost))
                                row += 1

                header = table.horizontalHeader()
                for i in range(table.columnCount() - 1):
                    header.setSectionResizeMode(i, QHeaderView.ResizeToContents)
                if table.columnCount() > 0:
                    header.setSectionResizeMode(table.columnCount() - 1, QHeaderView.Stretch)

            search_input.textChanged.connect(update_table)
            update_table()

            layout.addWidget(search_label)
            layout.addWidget(search_input)
            layout.addWidget(table, 1)

        close_btn = QPushButton("Закрыть")
        close_btn.setMaximumWidth(100)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: black;
                border: 1px solid #999;
                border-radius: 5px;
                padding: 5px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
        """)
        close_btn.clicked.connect(dialog.accept)

        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.addStretch()
        button_layout.addWidget(close_btn)
        layout.addLayout(button_layout)

        dialog.setLayout(layout)
        dialog.exec_()

    def calculate_ac(self):
        """Рассчитывает Класс защиты на основе выбранной брони и щита"""
        if not hasattr(self, 'dex_mod') or not hasattr(self, 'ac_input'):
            return

        # Получаем модификатор Ловкости
        dex_mod_text = self.dex_mod.text() if hasattr(self, 'dex_mod') else "+0"
        try:
            dex_mod = int(dex_mod_text.replace('+', ''))
        except ValueError:
            dex_mod = 0

        # Базовый AC без брони
        armor_ac = 10
        armor_type = None
        has_shield = False
        shield_bonus = 0

        # Проверяем выбранные элементы в начальном обмундировании
        if hasattr(self, 'left_equip_rows'):
            for widget in self.left_equip_rows:
                selected_text = None

                # Проверяем, что это за виджет
                if isinstance(widget, QComboBox):
                    selected_text = widget.currentText()
                elif isinstance(widget, QLineEdit):
                    selected_text = widget.text()

                if selected_text and selected_text.strip():
                    # Ищем броню в базе данных
                    armor_list = self.reference.get_armor()
                    for armor_item in armor_list:
                        armor_name = armor_item.split(" - ")[0] if " - " in armor_item else ""

                        # Проверяем, совпадает ли название брони с выбранным текстом
                        if (selected_text == armor_name or
                                (selected_text in armor_item and "КБ:" in armor_item) or
                                (armor_name and armor_name in selected_text)):

                            # Определяем тип брони
                            if "Тип: Лёгкая" in armor_item:
                                armor_type = "Лёгкая"
                            elif "Тип: Средняя" in armor_item:
                                armor_type = "Средняя"
                            elif "Тип: Тяжёлая" in armor_item:
                                armor_type = "Тяжёлая"

                            # Определяем, щит ли это
                            if "Тип: Щит" in armor_item or ("Щит" in armor_item and "КБ: +2" in armor_item):
                                has_shield = True
                                shield_bonus = 2

                            # Парсим КБ
                            kb_match = re.search(r'КБ:\s*(\d+(?:\+\d+)?)', armor_item)
                            if kb_match:
                                kb_value = kb_match.group(1)
                                if '+' in kb_value and not has_shield:
                                    # Это щит (КБ: +2)
                                    has_shield = True
                                    shield_bonus = int(kb_value.replace('+', ''))
                                elif kb_value.isdigit():
                                    armor_ac = int(kb_value)
                            break

        # Рассчитываем AC по правилам D&D
        if armor_type == "Тяжёлая":
            total_ac = armor_ac  # Тяжелая броня: без модификатора Ловкости
        elif armor_type in ["Лёгкая", "Средняя"] or armor_ac != 10:
            total_ac = armor_ac + dex_mod  # Лёгкая/Средняя броня: с модификатором
        else:
            total_ac = 10 + dex_mod  # Нет брони

        # Добавляем бонус щита
        if has_shield:
            total_ac += shield_bonus

        # Обновляем поля
        self.ac_input.setText(str(total_ac))

        if hasattr(self, 'shield_input'):
            self.shield_input.setText(f"+{shield_bonus}" if has_shield else "")

    # Методы для работы с оружием
    def parse_weapon_data(self, weapon_string):
        """Парсит строку оружия из JSON и возвращает словарь с данными"""
        if " - " not in weapon_string:
            return None

        parts = weapon_string.split(" - ")
        name = parts[0]
        details = parts[1].split(", ")

        damage = ""
        properties = []

        for detail in details:
            if "к" in detail and ("дробящее" in detail or "колющее" in detail or
                                  "режущее" in detail or "рубящее" in detail or
                                  "урон" in detail or "колющий" in detail):
                damage = detail
            else:
                properties.append(detail)

        # Определяем, фехтовальное ли оружие
        is_finesse = "фехтовальное" in str(properties).lower()

        return {
            'name': name,
            'damage': damage,
            'properties': properties,
            'is_finesse': is_finesse
        }

    def collect_weapons_from_equipment(self):
        """Собирает все названия оружия из начального и дополнительного снаряжения"""
        weapons = set()

        # Сначала получим все названия оружия из БД для сопоставления
        weapon_names_from_db = []
        for weapon in self.reference.get_weapons():
            if " - " in weapon:
                weapon_name = weapon.split(" - ")[0]
                weapon_names_from_db.append(weapon_name.lower())

        # Проверяем начальное обмундирование (левая колонка)
        if hasattr(self, 'left_equip_rows'):
            for widget in self.left_equip_rows:
                selected_text = None
                if isinstance(widget, QComboBox):
                    selected_text = widget.currentText()
                elif isinstance(widget, QLineEdit):
                    selected_text = widget.text()

                if selected_text and selected_text.strip():
                    # Ищем совпадение с оружием из БД
                    for weapon in self.reference.get_weapons():
                        if " - " in weapon:
                            weapon_name = weapon.split(" - ")[0]
                            # Проверяем точное совпадение или частичное
                            if (selected_text == weapon_name or
                                    weapon_name == selected_text or
                                    selected_text.lower() == weapon_name.lower() or
                                    weapon_name.lower() in selected_text.lower() or
                                    selected_text.lower() in weapon_name.lower()):
                                weapons.add(weapon_name)
                                break

        # Проверяем дополнительное снаряжение (правая колонка)
        if hasattr(self, 'right_equip_rows'):
            for lineedit in self.right_equip_rows:
                text = lineedit.text().strip()
                if text:
                    for weapon in self.reference.get_weapons():
                        if " - " in weapon:
                            weapon_name = weapon.split(" - ")[0]
                            if (text == weapon_name or
                                    weapon_name == text or
                                    text.lower() == weapon_name.lower() or
                                    weapon_name.lower() in text.lower() or
                                    text.lower() in weapon_name.lower()):
                                weapons.add(weapon_name)
                                break

        return list(weapons)

    def calculate_attack_bonus(self, weapon_name, weapon_data):
        """Рассчитывает бонус атаки для оружия"""
        # Получаем бонус владения
        prof_text = self.prof_bonus_input.text() if hasattr(self, 'prof_bonus_input') else "+2"
        try:
            prof_bonus = int(prof_text.replace('+', ''))
        except ValueError:
            prof_bonus = 2

        # Получаем модификаторы Силы и Ловкости
        str_mod_text = self.k_mod.text() if hasattr(self, 'k_mod') else "+0"
        dex_mod_text = self.dex_mod.text() if hasattr(self, 'dex_mod') else "+0"

        try:
            str_mod = int(str_mod_text.replace('+', ''))
            dex_mod = int(dex_mod_text.replace('+', ''))
        except ValueError:
            str_mod = 0
            dex_mod = 0

        # Для фехтовального оружия используем лучший из модификаторов
        if weapon_data.get('is_finesse', False):
            ability_mod = max(str_mod, dex_mod)
        else:
            # Для остального оружия используем Силу
            ability_mod = str_mod

        total_bonus = prof_bonus + ability_mod

        return f"+{total_bonus}" if total_bonus >= 0 else str(total_bonus)

    def update_weapons_table(self):
        """Обновляет таблицу оружия на основе снаряжения персонажа"""
        if not hasattr(self, 'weapon_rows') or not hasattr(self, 'weapons_container'):
            return

        # Сохраняем пользовательские данные из существующих строк (кроме автоматических)
        user_data = {}
        if hasattr(self, 'weapon_rows') and self.weapon_rows:
            for i, row_inputs in enumerate(self.weapon_rows):
                # Сохраняем все строки, но потом восстановим только пользовательские
                user_data[i] = [input_field.text() for input_field in row_inputs]

        # Очищаем существующие строки
        for row_inputs in self.weapon_rows[:]:
            for input_field in row_inputs:
                input_field.deleteLater()
        self.weapon_rows.clear()

        # Очищаем контейнер
        self.clear_layout(self.weapons_container)

        # Получаем всё оружие из снаряжения
        weapon_names = self.collect_weapons_from_equipment()

        # Добавляем строки для каждого оружия
        for weapon_name in weapon_names:
            # Находим данные об оружии в БД
            weapon_data = None
            for weapon in self.reference.get_weapons():
                if " - " in weapon:
                    w_name = weapon.split(" - ")[0]
                    if weapon_name == w_name:
                        weapon_data = self.parse_weapon_data(weapon)
                        break

            if weapon_data:
                # Создаём строку для оружия
                row_layout = QHBoxLayout()
                row_layout.setSpacing(5)

                # Название
                name_input = QLineEdit()
                name_input.setText(weapon_data['name'])
                name_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")

                # Бонус атаки
                bonus_input = QLineEdit()
                bonus_input.setText(self.calculate_attack_bonus(weapon_name, weapon_data))
                bonus_input.setStyleSheet(
                    "border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")

                # Урон/вид
                damage_input = QLineEdit()
                damage_input.setText(weapon_data['damage'])
                damage_input.setStyleSheet(
                    "border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")

                # Примечание
                note_input = QLineEdit()
                note_input.setPlaceholderText("___")
                note_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")

                row_layout.addWidget(name_input)
                row_layout.addWidget(bonus_input)
                row_layout.addWidget(damage_input)
                row_layout.addWidget(note_input)

                self.weapons_container.addLayout(row_layout)
                self.weapon_rows.append([name_input, bonus_input, damage_input, note_input])

        # Добавляем 6 пустых строк для ручного ввода
        for i in range(6):
            self.add_weapon_row()

        # Восстанавливаем пользовательские данные (только для строк, которые не были автоматическими)
        # Пользовательские данные начинаются после автоматических строк
        auto_rows_count = len(weapon_names) + 6  # оружие из снаряжения + 6 пустых
        for old_index, values in user_data.items():
            # Если это была пользовательская строка (не из автоматических)
            if old_index >= auto_rows_count and old_index < len(self.weapon_rows):
                for j, input_field in enumerate(self.weapon_rows[old_index]):
                    if j < len(values) and values[j]:
                        input_field.setText(values[j])

    def update_initiative_cell(self):
        """Обновляет ячейку Инициативы на основе модификатора Ловкости"""
        if hasattr(self, 'stats_cells') and "Инициатива" in self.stats_cells:
            if hasattr(self, 'dex_mod'):
                dex_mod_text = self.dex_mod.text()
                if dex_mod_text and dex_mod_text != "":
                    self.stats_cells["Инициатива"].setText(dex_mod_text)
                else:
                    self.stats_cells["Инициатива"].clear()

    def update_speed_cell(self):
        """Обновляет ячейку Скорости (всегда 30)"""
        if hasattr(self, 'stats_cells') and "Скорость" in self.stats_cells:
            self.stats_cells["Скорость"].setText("30")

    def update_size_cell(self):
        """Обновляет ячейку Размера (всегда Средний)"""
        if hasattr(self, 'stats_cells') and "Размер" in self.stats_cells:
            self.stats_cells["Размер"].setText("Средний")

    def update_passive_perception_cell(self):
        """Обновляет ячейку Пассивного восприятия на основе навыка Восприятие"""
        if hasattr(self, 'stats_cells') and "Пассивное восприятие" in self.stats_cells:
            if not hasattr(self, 'wis_mod') or not hasattr(self, 'prof_bonus_input'):
                return

            # Получаем модификатор Мудрости
            wis_mod_text = self.wis_mod.text()
            try:
                wis_mod = int(wis_mod_text.replace('+', '')) if wis_mod_text else 0
            except ValueError:
                wis_mod = 0

            # Получаем бонус владения
            prof_bonus_text = self.prof_bonus_input.text()
            try:
                prof_bonus = int(prof_bonus_text.replace('+', '')) if prof_bonus_text else 2
            except ValueError:
                prof_bonus = 2

            # Проверяем, есть ли владение навыком Восприятие
            perception_bonus = 0
            if "Восприятие" in self.skill_checkboxes:
                if self.skill_checkboxes["Восприятие"].isChecked():
                    perception_bonus = prof_bonus

            total = 10 + wis_mod + perception_bonus

            if total > 0:
                self.stats_cells["Пассивное восприятие"].setText(str(total))
            else:
                self.stats_cells["Пассивное восприятие"].clear()

    def check_right_abilities_rows(self):
        """Проверяет строки правой колонки умений и добавляет/удаляет их по необходимости"""
        if not hasattr(self, 'right_abilities_rows'):
            return

        rows = self.right_abilities_rows
        layout = self.right_abilities_layout

        if not rows:
            return

        # Находим последнюю не-stretch строку
        last_input = rows[-1]
        is_filled = bool(last_input.text().strip())

        # Проверяем предпоследнюю строку (если она есть)
        prev_filled = False
        if len(rows) >= 2:
            prev_input = rows[-2]
            prev_filled = bool(prev_input.text().strip())

        # Если последняя строка заполнена, добавляем новую (максимум 20)
        if is_filled and len(rows) < 20:
            new_input = QLineEdit()
            new_input.setPlaceholderText("___")
            new_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px;")
            new_input.textChanged.connect(self.check_right_abilities_rows)
            self.right_abilities_rows.append(new_input)
            # Вставляем перед stretch (индекс -1 означает последний виджет, который является stretch)
            layout.insertWidget(layout.count() - 1, new_input)

        # Если последняя строка пустая, а предпоследняя тоже пустая и строк больше 6, удаляем последнюю
        elif not is_filled and len(rows) > 6:
            if not prev_filled:
                last_widget = rows.pop()
                layout.removeWidget(last_widget)
                last_widget.deleteLater()

    def check_right_race_rows(self):
        """Проверяет строки правой колонки особенностей вида и добавляет/удаляет их по необходимости"""
        if not hasattr(self, 'right_race_rows'):
            return

        rows = self.right_race_rows
        layout = self.right_race_features_layout

        if not rows:
            return

        last_input = rows[-1]
        is_filled = bool(last_input.text().strip())

        prev_filled = False
        if len(rows) >= 2:
            prev_input = rows[-2]
            prev_filled = bool(prev_input.text().strip())

        if is_filled and len(rows) < 20:
            new_input = QLineEdit()
            new_input.setPlaceholderText("___")
            new_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px;")
            new_input.textChanged.connect(self.check_right_race_rows)
            self.right_race_rows.append(new_input)
            layout.insertWidget(layout.count() - 1, new_input)

        elif not is_filled and len(rows) > 3:
            if not prev_filled:
                last_widget = rows.pop()
                layout.removeWidget(last_widget)
                last_widget.deleteLater()

    def update_race_features(self):
        """Обновляет список особенностей вида на основе выбранной расы"""
        if not hasattr(self, 'left_race_features'):
            return

        race_name = self.race_combo.currentText()

        # Скрываем все строки
        for feature_input in self.left_race_features:
            feature_input.clear()
            feature_input.hide()

        if not race_name:
            return

        features = self.reference.get_race_features(race_name)

        for i, feature in enumerate(features):
            if i < len(self.left_race_features):
                # Извлекаем только название (всё до дефиса или до двоеточия)
                name = self.extract_feature_name(feature)
                self.left_race_features[i].setText(name)
                self.left_race_features[i].show()

    def update_race_languages_info(self):
        """Обновляет информацию о языках от расы в info_label"""
        race_name = self.race_combo.currentText()
        if not race_name:
            if hasattr(self, 'race_languages_info_label'):
                self.race_languages_info_label.hide()
            return

        race_languages = self.reference.get_race_languages(race_name)
        if not race_languages:
            if hasattr(self, 'race_languages_info_label'):
                self.race_languages_info_label.hide()
            return

        фиксированные = race_languages.get('фиксированные', [])
        количество = race_languages.get('количество', 0)
        список = race_languages.get('список', [])

        text_parts = []
        if фиксированные:
            text_parts.append(f"{race_name}: фиксированные языки - {', '.join(фиксированные)}")
        if количество > 0 and список:
            text_parts.append(f"{race_name}: выберите {количество} язык(а) из: {', '.join(список)}")

        if text_parts and hasattr(self, 'race_languages_info_label'):
            self.race_languages_info_label.setText("\n".join(text_parts))
            self.race_languages_info_label.show()
        elif hasattr(self, 'race_languages_info_label'):
            self.race_languages_info_label.hide()

    def update_coins_from_background(self):
        """Обновляет монеты на основе выбранной предыстории"""
        background_name = self.background_combo.currentText()
        if not background_name:
            return

        background_info = self.reference.get_background_info(background_name)
        if background_info and 'монеты' in background_info:
            coins = background_info['монеты']
            if hasattr(self, 'coins'):
                for coin_type, value in coins.items():
                    if coin_type in self.coins and value > 0:
                        self.coins[coin_type].setText(str(value))
    def initUI(self):
        outer_layout = QVBoxLayout()

        nav_layout = QHBoxLayout()
        self.page1_btn = QPushButton("Страница 1")
        self.page2_btn = QPushButton("Страница 2")
        self.page3_btn = QPushButton("Справочник")
        self.page4_btn = QPushButton("О программе")
        self.page1_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        self.page2_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        self.page3_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2))
        self.page4_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(3))
        nav_layout.addWidget(self.page1_btn)
        nav_layout.addWidget(self.page2_btn)
        nav_layout.addWidget(self.page3_btn)
        nav_layout.addWidget(self.page4_btn)
        outer_layout.addLayout(nav_layout)

        scroll1 = QScrollArea()
        scroll1.setWidgetResizable(True)
        scroll1.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        page1_content = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)

        section1 = QHBoxLayout()
        section1.setSpacing(10)

        main_block, main_layout_block = self.create_block("", "#E8E8E8")

        name_row = self.add_input_row(main_layout_block, ["Имя"], font_size=10)
        self.name_input = name_row[0]

        bg_layout = QHBoxLayout()
        bg_label = QLabel("Предыстория:")
        bg_label.setFont(QFont("Arial", 9))
        bg_label.setStyleSheet("border: none; background: transparent;")
        self.background_combo = QComboBox()
        self.background_combo.setEditable(True)
        self.background_combo.addItems([""] + self.reference.get_backgrounds())
        self.background_combo.setCurrentText("")
        self.background_combo.currentTextChanged.connect(self.on_background_changed)
        bg_layout.addWidget(bg_label)
        bg_layout.addWidget(self.background_combo)
        main_layout_block.addLayout(bg_layout)

        class_layout = QHBoxLayout()
        class_label = QLabel("Класс:")
        class_label.setFont(QFont("Arial", 9))
        class_label.setStyleSheet("border: none; background: transparent;")
        self.class_combo = QComboBox()
        self.class_combo.setEditable(True)
        self.class_combo.addItems([""] + self.reference.get_classes())
        self.class_combo.setCurrentText("")
        self.class_combo.currentTextChanged.connect(self.on_class_changed)
        self.class_combo.lineEdit().textEdited.connect(self.on_class_edited)
        class_layout.addWidget(class_label)
        class_layout.addWidget(self.class_combo)
        main_layout_block.addLayout(class_layout)

        race_layout = QHBoxLayout()
        race_label = QLabel("Вид:")
        race_label.setFont(QFont("Arial", 9))
        race_label.setStyleSheet("border: none; background: transparent;")
        self.race_combo = QComboBox()
        self.race_combo.setEditable(True)
        self.race_combo.addItems([""] + self.reference.get_races())
        self.race_combo.setCurrentText("")
        self.race_combo.currentTextChanged.connect(self.update_info_label)
        race_layout.addWidget(race_label)
        race_layout.addWidget(self.race_combo)
        main_layout_block.addLayout(race_layout)

        section1.addWidget(main_block, 3)

        level_block, level_layout = self.create_block("", "#E8E8E8")
        self.level_input = self.add_input_row(level_layout, ["Уровень"], font_size=10)[0]
        self.level_input.textChanged.connect(self.update_hit_dice)
        self.level_input.textChanged.connect(self.update_info_label)
        self.add_input_row(level_layout, ["Опыт"], font_size=9)
        section1.addWidget(level_block, 1)

        # Класс защиты
        ac_block, ac_layout = self.create_block("", "#E8E8E8")
        ac_inputs = self.add_input_row(ac_layout, ["Класс защиты"], font_size=10)
        self.ac_input = ac_inputs[0]
        shield_inputs = self.add_input_row(ac_layout, ["Щит"], font_size=9)
        self.shield_input = shield_inputs[0]
        section1.addWidget(ac_block, 1)

        combined_block, combined_layout = self.create_block("", "#E8E8E8")

        hp_section = QHBoxLayout()
        hp_section.setSpacing(0)

        hits_part = QVBoxLayout()
        hits_part.setSpacing(5)

        top_row = QHBoxLayout()
        top_row.addStretch()
        hits_part = QVBoxLayout()
        hits_part.setSpacing(5)

        hits_title = QLabel("Хиты")
        hits_title_font = QFont()
        hits_title_font.setPointSize(10)
        hits_title_font.setBold(True)
        hits_title.setFont(hits_title_font)
        hits_title.setAlignment(Qt.AlignCenter)
        hits_title.setStyleSheet("border: none; background: transparent;")
        hits_part.addWidget(hits_title)

        top_row = QHBoxLayout()

        temp_layout = QVBoxLayout()
        temp_layout.setSpacing(2)
        temp_input = QLineEdit()
        temp_input.setPlaceholderText("___")
        temp_input.setMaximumWidth(80)
        temp_input.setAlignment(Qt.AlignCenter)
        temp_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
        temp_label = QLabel("временные")
        temp_label.setAlignment(Qt.AlignCenter)
        temp_label.setStyleSheet("border: none; background: transparent;")
        temp_font = QFont()
        temp_font.setPointSize(7)
        temp_label.setFont(temp_font)
        temp_layout.addWidget(temp_input)
        temp_layout.addWidget(temp_label)

        top_row.addLayout(temp_layout)
        hits_part.addLayout(top_row)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(10)

        current_layout = QVBoxLayout()
        current_layout.setSpacing(2)
        current_input = QLineEdit()
        current_input.setPlaceholderText("___")
        current_input.setAlignment(Qt.AlignCenter)
        current_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
        current_label = QLabel("текущие")
        current_label.setAlignment(Qt.AlignCenter)
        current_label.setStyleSheet("border: none; background: transparent;")
        current_label.setFont(temp_font)
        current_layout.addWidget(current_input)
        current_layout.addWidget(current_label)

        max_layout = QVBoxLayout()
        max_layout.setSpacing(2)
        max_input = QLineEdit()
        max_input.setPlaceholderText("___")
        max_input.setAlignment(Qt.AlignCenter)
        max_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
        max_label = QLabel("макс")
        max_label.setAlignment(Qt.AlignCenter)
        max_label.setStyleSheet("border: none; background: transparent;")
        max_label.setFont(temp_font)
        max_layout.addWidget(max_input)
        max_layout.addWidget(max_label)

        bottom_row.addLayout(current_layout)
        bottom_row.addLayout(max_layout)
        hits_part.addLayout(bottom_row)

        vline1 = QFrame()
        vline1.setFrameShape(QFrame.VLine)
        vline1.setFrameShadow(QFrame.Sunken)
        vline1.setStyleSheet("border: 1px solid #999;")

        dice_part = QVBoxLayout()
        dice_part.setSpacing(5)

        dice_title = QLabel("Кости хитов")
        dice_title.setAlignment(Qt.AlignCenter)
        dice_title.setStyleSheet("border: none; background: transparent;")
        dice_font = QFont()
        dice_font.setPointSize(9)
        dice_font.setBold(True)
        dice_title.setFont(dice_font)
        dice_part.addWidget(dice_title)

        spent_layout = QVBoxLayout()
        spent_layout.setSpacing(2)
        spent_input = QLineEdit()
        spent_input.setPlaceholderText("___")
        spent_input.setAlignment(Qt.AlignCenter)
        spent_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
        spent_label = QLabel("потрачено")
        spent_label.setAlignment(Qt.AlignCenter)
        spent_label.setStyleSheet("border: none; background: transparent;")
        spent_label.setFont(temp_font)
        spent_layout.addWidget(spent_input)
        spent_layout.addWidget(spent_label)
        dice_part.addLayout(spent_layout)

        dice_max_layout = QVBoxLayout()
        dice_max_layout.setSpacing(2)
        dice_max_input = QLineEdit()
        dice_max_input.setPlaceholderText("___")
        dice_max_input.setAlignment(Qt.AlignCenter)
        dice_max_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
        dice_max_label = QLabel("макс")
        dice_max_label.setAlignment(Qt.AlignCenter)
        dice_max_label.setStyleSheet("border: none; background: transparent;")
        dice_max_label.setFont(temp_font)
        dice_max_layout.addWidget(dice_max_input)
        dice_max_layout.addWidget(dice_max_label)
        self.dice_max_input = dice_max_input
        dice_part.addLayout(dice_max_layout)

        vline2 = QFrame()
        vline2.setFrameShape(QFrame.VLine)
        vline2.setFrameShadow(QFrame.Sunken)
        vline2.setStyleSheet("border: 1px solid #999;")

        death_part = QVBoxLayout()
        death_part.setSpacing(5)

        death_title = QLabel("Спасброски\nот смерти")
        death_title.setAlignment(Qt.AlignCenter)
        death_title.setStyleSheet("border: none; background: transparent;")
        death_font = QFont()
        death_font.setPointSize(9)
        death_font.setBold(True)
        death_title.setFont(death_font)
        death_part.addWidget(death_title)

        success_label = QLabel("успехи")
        success_label.setAlignment(Qt.AlignCenter)
        success_label.setStyleSheet("border: none; background: transparent;")
        success_font = QFont()
        success_font.setPointSize(7)
        success_label.setFont(success_font)
        death_part.addWidget(success_label)

        success_checkboxes = QHBoxLayout()
        success_checkboxes.setSpacing(3)
        self.death_successes = []
        for i in range(3):
            checkbox = QCheckBox()
            checkbox.setStyleSheet("""
                QCheckBox::indicator {
                    width: 15px;
                    height: 15px;
                    border: 1px solid #999;
                    background: white;
                }
                QCheckBox::indicator:checked {
                    background: #4CAF50;
                }
            """)
            checkbox.setFixedSize(20, 20)
            self.death_successes.append(checkbox)
            success_checkboxes.addWidget(checkbox)
        death_part.addLayout(success_checkboxes)

        fail_label = QLabel("провалы")
        fail_label.setAlignment(Qt.AlignCenter)
        fail_label.setStyleSheet("border: none; background: transparent;")
        fail_label.setFont(success_font)
        death_part.addWidget(fail_label)

        fail_checkboxes = QHBoxLayout()
        fail_checkboxes.setSpacing(3)
        self.death_fails = []
        for i in range(3):
            checkbox = QCheckBox()
            checkbox.setStyleSheet("""
                QCheckBox::indicator {
                    width: 15px;
                    height: 15px;
                    border: 1px solid #999;
                    background: white;
                }
                QCheckBox::indicator:checked {
                    background: #f44336;
                }
            """)
            checkbox.setFixedSize(20, 20)
            self.death_fails.append(checkbox)
            fail_checkboxes.addWidget(checkbox)
        death_part.addLayout(fail_checkboxes)

        hp_section.addLayout(hits_part)
        hp_section.addWidget(vline1)
        hp_section.addLayout(dice_part)
        hp_section.addWidget(vline2)
        hp_section.addLayout(death_part)

        combined_layout.addLayout(hp_section)

        section1.addWidget(combined_block, 2)

        main_layout.addLayout(section1)

        line1 = QFrame()
        line1.setFrameShape(QFrame.HLine)
        line1.setFrameShadow(QFrame.Sunken)
        line1.setStyleSheet("border: 1px solid #999;")
        main_layout.addWidget(line1)


        section2 = QHBoxLayout()
        section2.setSpacing(0)

        left_part = QHBoxLayout()
        left_part.setSpacing(10)

        col1 = QVBoxLayout()
        col1.setSpacing(10)

        # Бонус владения (масенький)
        prof_block, prof_layout = self.create_block("Бонус владения", "#D0D0D0")
        prof_block.setMaximumHeight(100)

        input_fields = self.add_input_row(prof_layout, [""], font_size=8, alignment=Qt.AlignCenter)
        if input_fields:
            input_fields[0].setText("+2")
            input_fields[0].setReadOnly(True)
            input_fields[0].setStyleSheet(
                "border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: #F0F0F0;")
            self.prof_bonus_input = input_fields[0]

        col1.addWidget(prof_block)

        k_block, k_layout = self.create_block("Сила", "#E8E8E8")
        self.k_value, self.k_mod = self.setup_stat_with_modifier(k_layout, font_size=9)
        checkbox, _ = self.setup_skill_row(k_layout, "Спасбросок", self.k_mod, self.prof_bonus_input, font_size=8)
        self.saving_throw_checkboxes["Сила"] = checkbox
        checkbox, _ = self.setup_skill_row(k_layout, "Атлетика", self.k_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Атлетика"] = checkbox
        col1.addWidget(k_block)

        dex_block, dex_layout = self.create_block("Ловкость", "#E8E8E8")
        self.dex_value, self.dex_mod = self.setup_stat_with_modifier(dex_layout, font_size=9)
        self.dex_mod.textChanged.connect(self.calculate_ac)
        checkbox, _ = self.setup_skill_row(dex_layout, "Спасбросок", self.dex_mod, self.prof_bonus_input, font_size=8)
        self.saving_throw_checkboxes["Ловкость"] = checkbox
        checkbox, _ = self.setup_skill_row(dex_layout, "Акробатика", self.dex_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Акробатика"] = checkbox
        checkbox, _ = self.setup_skill_row(dex_layout, "Ловкость рук", self.dex_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Ловкость рук"] = checkbox
        checkbox, _ = self.setup_skill_row(dex_layout, "Скрытность", self.dex_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Скрытность"] = checkbox
        col1.addWidget(dex_block)

        con_block, con_layout = self.create_block("Телосложение", "#E8E8E8")
        self.con_value, self.con_mod = self.setup_stat_with_modifier(con_layout, font_size=9)
        checkbox, _ = self.setup_skill_row(con_layout, "Спасбросок", self.con_mod, self.prof_bonus_input, font_size=8)
        self.saving_throw_checkboxes["Телосложение"] = checkbox
        checkbox, _ = self.setup_skill_row(con_layout, "Выносливость", self.con_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Выносливость"] = checkbox
        col1.addWidget(con_block)

        insp_block, insp_layout = self.create_block("Вдохновение", "#D0D0D0")
        insp_block.setMaximumHeight(150)

        success_ = QHBoxLayout()
        success_.setSpacing(3)
        self.successes_ = []
        for i in range(1):
            checkbox = QCheckBox()
            checkbox.setStyleSheet("""
                        QCheckBox::indicator {
                            width: 15px;
                            height: 15px;
                            border: 1px solid #999;
                            background: white;
                        }
                        QCheckBox::indicator:checked {
                            background: #4CAF50;
                        }
                    """)
            checkbox.setFixedSize(20, 20)
            self.successes_.append(checkbox)
            success_.addWidget(checkbox)
        insp_layout.addLayout(success_)
        col1.addWidget(insp_block)

        col1.addStretch()
        left_part.addLayout(col1)

        col2 = QVBoxLayout()
        col2.setSpacing(10)

        int_block, int_layout = self.create_block("Интеллект", "#E8E8E8")
        self.int_value, self.int_mod = self.setup_stat_with_modifier(int_layout, font_size=9)
        checkbox, _ = self.setup_skill_row(int_layout, "Спасбросок", self.int_mod, self.prof_bonus_input, font_size=8)
        self.saving_throw_checkboxes["Интеллект"] = checkbox
        checkbox, _ = self.setup_skill_row(int_layout, "Анализ", self.int_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Анализ"] = checkbox
        checkbox, _ = self.setup_skill_row(int_layout, "История", self.int_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["История"] = checkbox
        checkbox, _ = self.setup_skill_row(int_layout, "Магия", self.int_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Магия"] = checkbox
        checkbox, _ = self.setup_skill_row(int_layout, "Природа", self.int_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Природа"] = checkbox
        checkbox, _ = self.setup_skill_row(int_layout, "Религия", self.int_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Религия"] = checkbox
        col2.addWidget(int_block)

        wis_block, wis_layout = self.create_block("Мудрость", "#E8E8E8")
        self.wis_value, self.wis_mod = self.setup_stat_with_modifier(wis_layout, font_size=9)
        checkbox, _ = self.setup_skill_row(wis_layout, "Спасбросок", self.wis_mod, self.prof_bonus_input, font_size=8)
        self.saving_throw_checkboxes["Мудрость"] = checkbox
        checkbox, _ = self.setup_skill_row(wis_layout, "Восприятие", self.wis_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Восприятие"] = checkbox
        checkbox, _ = self.setup_skill_row(wis_layout, "Выживание", self.wis_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Выживание"] = checkbox
        checkbox, _ = self.setup_skill_row(wis_layout, "Медицина", self.wis_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Медицина"] = checkbox
        checkbox, _ = self.setup_skill_row(wis_layout, "Проницательность", self.wis_mod, self.prof_bonus_input,
                                           font_size=8)
        self.skill_checkboxes["Проницательность"] = checkbox
        checkbox, _ = self.setup_skill_row(wis_layout, "Уход за животными", self.wis_mod, self.prof_bonus_input,
                                           font_size=8)
        self.skill_checkboxes["Уход за животными"] = checkbox
        col2.addWidget(wis_block)

        cha_block, cha_layout = self.create_block("Харизма", "#E8E8E8")
        self.cha_value, self.cha_mod = self.setup_stat_with_modifier(cha_layout, font_size=9)
        checkbox, _ = self.setup_skill_row(cha_layout, "Спасбросок", self.cha_mod, self.prof_bonus_input, font_size=8)
        self.saving_throw_checkboxes["Харизма"] = checkbox
        checkbox, _ = self.setup_skill_row(cha_layout, "Обман", self.cha_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Обман"] = checkbox
        checkbox, _ = self.setup_skill_row(cha_layout, "Запугивание", self.cha_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Запугивание"] = checkbox
        checkbox, _ = self.setup_skill_row(cha_layout, "Выступление", self.cha_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Выступление"] = checkbox
        checkbox, _ = self.setup_skill_row(cha_layout, "Убеждение", self.cha_mod, self.prof_bonus_input, font_size=8)
        self.skill_checkboxes["Убеждение"] = checkbox
        col2.addWidget(cha_block)

        col2.addStretch()
        left_part.addLayout(col2)

        left_container = QWidget()
        left_container.setLayout(left_part)

        vline = QFrame()
        vline.setFrameShape(QFrame.VLine)
        vline.setFrameShadow(QFrame.Sunken)
        vline.setStyleSheet("border: 1px solid #999;")

        right_part = QVBoxLayout()
        right_part.setSpacing(10)

        # --- шапка 2 ---
        stats_grid_layout = QGridLayout()
        stats_grid_layout.setSpacing(10)

        # Настройка пропорций: три ячейки с stretch=1, пассивное восприятие с stretch=2
        stats_grid_layout.setColumnStretch(0, 1)  # Инициатива
        stats_grid_layout.setColumnStretch(1, 1)  # Скорость
        stats_grid_layout.setColumnStretch(2, 1)  # Размер
        stats_grid_layout.setColumnStretch(3, 2)  # Пассивное восприятие (чуть шире)

        # Список ячеек
        stat_names = ["Инициатива", "Скорость", "Размер", "Пассивное восприятие"]
        self.stats_cells = {}

        for col, name in enumerate(stat_names):
            # Создаём контейнер для ячейки (каждая ячейка - отдельный блок)
            cell_container = QFrame()
            cell_container.setStyleSheet("""
                   QFrame {
                       background-color: #D0D0D0;
                       border: 1px solid #999;
                       border-radius: 5px;
                       padding: 5px;
                   }
               """)
            cell_container.setMaximumHeight(75)

            cell_layout = QVBoxLayout()
            cell_layout.setSpacing(5)
            cell_layout.setContentsMargins(5, 5, 5, 5)

            # Название ячейки
            title_label = QLabel(name)
            title_font = QFont()
            title_font.setPointSize(9)
            title_font.setBold(True)
            title_label.setFont(title_font)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setStyleSheet("border: none; background: transparent;")
            cell_layout.addWidget(title_label)

            # Поле ввода
            input_field = QLineEdit()
            input_field.setPlaceholderText("___")
            input_font = QFont()
            input_font.setPointSize(9)
            input_field.setFont(input_font)
            input_field.setMaximumHeight(25)
            input_field.setStyleSheet("""
                   QLineEdit {
                       border: 1px solid #ccc;
                       border-radius: 2px;
                       padding: 2px;
                       background: white;
                   }
               """)
            cell_layout.addWidget(input_field)

            cell_container.setLayout(cell_layout)

            # Сохраняем ссылку на поле ввода
            self.stats_cells[name] = input_field

            # Добавляем в сетку
            stats_grid_layout.addWidget(cell_container, 0, col)

        # Добавляем сетку с ячейками напрямую в right_part
        right_part.addLayout(stats_grid_layout)

        # Разделительная линия между ячейками и блоком оружия
        stats_separator = QFrame()
        stats_separator.setFrameShape(QFrame.HLine)
        stats_separator.setFrameShadow(QFrame.Sunken)
        stats_separator.setStyleSheet("border: 1px solid #999; margin-top: 5px; margin-bottom: 5px;")
        right_part.addWidget(stats_separator)
        # --- конец шапки 2 ---

        weapons_block, weapons_layout = self.create_block("Оружие и причиняющие урон заговоры", "#E8E8E8")

        header_row = QHBoxLayout()
        headers = ["Название", "Бонус/Сложность", "Урон/Вид", "Примечание"]
        for header_text in headers:
            header_label = QLabel(header_text)
            header_font = QFont()
            header_font.setPointSize(9)
            header_font.setBold(True)
            header_label.setFont(header_font)
            header_label.setStyleSheet("border: none; background: transparent;")
            header_row.addWidget(header_label)
        weapons_layout.addLayout(header_row)

        header_line = QFrame()
        header_line.setFrameShape(QFrame.HLine)
        header_line.setFrameShadow(QFrame.Sunken)
        header_line.setStyleSheet("border: 1px solid #999;")
        weapons_layout.addWidget(header_line)

        self.weapons_container = QVBoxLayout()
        self.weapons_container.setSpacing(2)
        self.weapon_rows = []

        for i in range(6):
            self.add_weapon_row()

        weapons_layout.addLayout(self.weapons_container)

        right_part.addWidget(weapons_block)

        abilities_block, abilities_layout = self.create_block("Классовые умения", "#E8E8E8")

        # Создаём scroll area для умений
        abilities_scroll = QScrollArea()
        abilities_scroll.setWidgetResizable(True)
        abilities_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        abilities_scroll.setMinimumHeight(250)
        abilities_scroll.setMaximumHeight(350)
        abilities_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: #f0f0f0;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #c0c0c0;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #a0a0a0;
            }
        """)

        # Контейнер для всего содержимого scroll area
        scroll_content = QWidget()
        abilities_columns = QHBoxLayout(scroll_content)
        abilities_columns.setSpacing(10)

        # ЛЕВАЯ КОЛОНКА (классовые умения)
        self.left_abilities_widget = QWidget()
        left_layout = QVBoxLayout(self.left_abilities_widget)
        left_layout.setSpacing(5)
        left_layout.setContentsMargins(0, 0, 0, 0)

        self.left_abilities = []
        # Создаём 30 строк (максимум умений)
        for i in range(30):
            ability_input = QLineEdit()
            ability_input.setPlaceholderText("___")
            ability_input.setReadOnly(True)
            ability_input.setStyleSheet(
                "border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: #F5F5F5;")
            ability_input.hide()
            self.left_abilities.append(ability_input)
            left_layout.addWidget(ability_input)

        left_layout.addStretch()

        # Вертикальная линия
        ability_vline = QFrame()
        ability_vline.setFrameShape(QFrame.VLine)
        ability_vline.setFrameShadow(QFrame.Sunken)
        ability_vline.setStyleSheet("border: 1px solid #999;")

        # ПРАВАЯ КОЛОНКА (дополнительные умения с автодобавлением строк)
        self.right_abilities_widget = QWidget()
        self.right_abilities_layout = QVBoxLayout(self.right_abilities_widget)
        self.right_abilities_layout.setSpacing(5)
        self.right_abilities_layout.setContentsMargins(0, 0, 0, 0)

        self.right_abilities_rows = []

        # Создаём начальные 6 строк
        for i in range(6):
            ability_input = QLineEdit()
            ability_input.setPlaceholderText("___")
            ability_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px;")
            ability_input.textChanged.connect(self.check_right_abilities_rows)
            self.right_abilities_rows.append(ability_input)
            self.right_abilities_layout.addWidget(ability_input)


        self.right_abilities_layout.addStretch()

        abilities_columns.addWidget(self.left_abilities_widget, 1)
        abilities_columns.addWidget(ability_vline)
        abilities_columns.addWidget(self.right_abilities_widget, 1)

        abilities_scroll.setWidget(scroll_content)
        abilities_layout.addWidget(abilities_scroll)
        right_part.addWidget(abilities_block)

        # Блок "Особенности вида"
        race_abilities_block, race_abilities_layout = self.create_block("Особенности вида", "#E8E8E8")

        # Создаём scroll area для особенностей вида
        race_scroll = QScrollArea()
        race_scroll.setWidgetResizable(True)
        race_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        race_scroll.setMinimumHeight(150)
        race_scroll.setMaximumHeight(200)
        race_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: #f0f0f0;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #c0c0c0;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #a0a0a0;
            }
        """)

        # Контейнер для содержимого scroll area
        race_scroll_content = QWidget()
        race_columns = QHBoxLayout(race_scroll_content)
        race_columns.setSpacing(10)

        # ЛЕВАЯ КОЛОНКА (особенности вида - автоматические, пока пустые)
        self.left_race_features = []
        left_race_widget = QWidget()
        left_race_layout = QVBoxLayout(left_race_widget)
        left_race_layout.setSpacing(5)
        left_race_layout.setContentsMargins(0, 0, 0, 0)

        # Создаём 15 строк, но все скрыты
        for i in range(15):
            feature_input = QLineEdit()
            feature_input.setPlaceholderText("___")
            feature_input.setReadOnly(True)
            feature_input.setStyleSheet(
                "border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: #F5F5F5;")
            feature_input.hide()
            self.left_race_features.append(feature_input)
            left_race_layout.addWidget(feature_input)

        left_race_layout.addStretch()

        # Вертикальная линия
        race_vline = QFrame()
        race_vline.setFrameShape(QFrame.VLine)
        race_vline.setFrameShadow(QFrame.Sunken)
        race_vline.setStyleSheet("border: 1px solid #999;")

        # ПРАВАЯ КОЛОНКА (дополнительные особенности с автодобавлением строк)
        self.right_race_features_widget = QWidget()
        self.right_race_features_layout = QVBoxLayout(self.right_race_features_widget)
        self.right_race_features_layout.setSpacing(5)
        self.right_race_features_layout.setContentsMargins(0, 0, 0, 0)

        self.right_race_rows = []

        # Создаём начальные 3 строки
        for i in range(3):
            feature_input = QLineEdit()
            feature_input.setPlaceholderText("___")
            feature_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px;")
            feature_input.textChanged.connect(self.check_right_race_rows)
            self.right_race_rows.append(feature_input)
            self.right_race_features_layout.addWidget(feature_input)

        self.right_race_features_layout.addStretch()

        race_columns.addWidget(left_race_widget, 1)
        race_columns.addWidget(race_vline)
        race_columns.addWidget(self.right_race_features_widget, 1)

        race_scroll.setWidget(race_scroll_content)
        race_abilities_layout.addWidget(race_scroll)
        right_part.addWidget(race_abilities_block)

        #конец блока

        self.info_label = QLabel("")
        self.info_label.setStyleSheet("""
               QLabel {
                   color: #666;
                   font-size: 11px;
                   margin-top: 10px;
                   padding: 10px;
                   background-color: #f9f9f9;
                   border: 1px solid #ddd;
                   border-radius: 5px;
               }
           """)
        self.info_label.setWordWrap(True)
        self.info_label.show()
        right_part.addWidget(self.info_label)

        right_container = QWidget()
        right_container.setLayout(right_part)

        section2.addWidget(left_container, 1)
        section2.addWidget(vline)
        section2.addWidget(right_container, 3)

        main_layout.addLayout(section2)

        page1_content.setLayout(main_layout)
        scroll1.setWidget(page1_content)

        # Страница 2
        scroll2 = QScrollArea()
        scroll2.setWidgetResizable(True)
        scroll2.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        page2_content = QWidget()
        page2_layout = QVBoxLayout()
        page2_layout.setSpacing(10)

        # 1. Внешность
        appearance_block, appearance_layout = self.create_block("Внешность", "#E8E8E8")
        text_edit = QTextEdit()
        text_edit.setMinimumHeight(150)
        text_edit.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
        appearance_layout.addWidget(text_edit)
        page2_layout.addWidget(appearance_block)

        # 2. Биография и характер
        bio_block, bio_layout = self.create_block("Биография и характер", "#E8E8E8")
        bio_text = QTextEdit()
        bio_text.setMinimumHeight(150)
        bio_text.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
        bio_layout.addWidget(bio_text)
        page2_layout.addWidget(bio_block)

        # 3. Владение и Языки (в одной строке)
        languages_proficiencies_layout = QHBoxLayout()
        languages_proficiencies_layout.setSpacing(10)

        # Левая часть - Владение доспехами, оружием и инструментами
        proficiencies_block, proficiencies_layout = self.create_block("Владение доспехами, оружием и инструментами",
                                                                      "#E8E8E8")

        # Тренировка в броне
        armor_training_label = QLabel("Тренировка в броне:")
        armor_training_label.setStyleSheet("border: none; background: transparent; font-weight: bold; margin-top: 5px;")
        proficiencies_layout.addWidget(armor_training_label)

        armor_checkboxes_layout = QHBoxLayout()
        armor_checkboxes_layout.setSpacing(10)

        self.armor_light_checkbox = QCheckBox("Лёгкая")
        self.armor_medium_checkbox = QCheckBox("Средняя")
        self.armor_heavy_checkbox = QCheckBox("Тяжёлая")
        self.armor_shield_checkbox = QCheckBox("Щиты")

        for cb in [self.armor_light_checkbox, self.armor_medium_checkbox, self.armor_heavy_checkbox,
                   self.armor_shield_checkbox]:
            cb.setStyleSheet("border: none; background: transparent;")
            armor_checkboxes_layout.addWidget(cb)

        armor_checkboxes_layout.addStretch()
        proficiencies_layout.addLayout(armor_checkboxes_layout)

        # Разделительная линия
        line1 = QFrame()
        line1.setFrameShape(QFrame.HLine)
        line1.setFrameShadow(QFrame.Sunken)
        line1.setStyleSheet("border: 1px solid #999; margin-top: 5px; margin-bottom: 5px;")
        proficiencies_layout.addWidget(line1)

        # Владение оружием
        weapon_label = QLabel("Владение оружием:")
        weapon_label.setStyleSheet("border: none; background: transparent; font-weight: bold;")
        proficiencies_layout.addWidget(weapon_label)

        weapons_input = QTextEdit()
        weapons_input.setMinimumHeight(60)
        weapons_input.setMaximumHeight(80)
        weapons_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 3px; background: white;")
        weapons_input.setPlaceholderText("Оружие, которым владеет персонаж")
        proficiencies_layout.addWidget(weapons_input)
        self.weapons_input = weapons_input

        # Разделительная линия
        line2 = QFrame()
        line2.setFrameShape(QFrame.HLine)
        line2.setFrameShadow(QFrame.Sunken)
        line2.setStyleSheet("border: 1px solid #999; margin-top: 5px; margin-bottom: 5px;")
        proficiencies_layout.addWidget(line2)

        # Владение инструментами
        tools_label = QLabel("Владение инструментами:")
        tools_label.setStyleSheet("border: none; background: transparent; font-weight: bold;")
        proficiencies_layout.addWidget(tools_label)

        tools_input = QTextEdit()
        tools_input.setMinimumHeight(60)
        tools_input.setMaximumHeight(80)
        tools_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 3px; background: white;")
        tools_input.setPlaceholderText("Инструменты, которыми владеет персонаж")
        proficiencies_layout.addWidget(tools_input)
        self.tools_input = tools_input

        languages_proficiencies_layout.addWidget(proficiencies_block, 1)

        # Правая часть - Языки
        languages_block, languages_layout = self.create_block("Языки", "#E8E8E8")

        languages_input = QTextEdit()
        languages_input.setMinimumHeight(100)
        languages_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 5px; background: white;")
        languages_input.setPlaceholderText("Введите языки, которые знает персонаж")
        languages_layout.addWidget(languages_input)
        self.languages_input = languages_input

        self.languages_info_label = QLabel("")
        self.languages_info_label.setStyleSheet("""
            QLabel {
                color: #666;
                font-size: 10px;
                margin-top: 2px;
                padding: 2px;
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 3px;
            }
        """)
        self.languages_info_label.setWordWrap(True)
        self.languages_info_label.hide()
        languages_layout.addWidget(self.languages_info_label)

        self.race_languages_info_label = QLabel("")
        self.race_languages_info_label.setStyleSheet("""
            QLabel {
                color: #666;
                font-size: 10px;
                margin-top: 2px;
                padding: 2px;
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 3px;
            }
        """)
        self.race_languages_info_label.setWordWrap(True)
        self.race_languages_info_label.hide()
        languages_layout.addWidget(self.race_languages_info_label)

        languages_proficiencies_layout.addWidget(languages_block, 1)

        page2_layout.addLayout(languages_proficiencies_layout)

        # 4. Снаряжение и монеты (в одной строке)
        equipment_container = QWidget()
        equipment_container_layout = QHBoxLayout(equipment_container)
        equipment_container_layout.setSpacing(10)

        # Блок снаряжения
        equipment_block = QFrame()
        equipment_block.setStyleSheet("""
            QFrame {
                background-color: #E8E8E8;
                border: 1px solid #999;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        equipment_layout = QVBoxLayout()
        equipment_layout.setSpacing(5)
        equipment_layout.setContentsMargins(5, 5, 5, 5)

        # Заголовок
        equipment_title = QLabel("Снаряжение")
        equipment_title.setFont(QFont("Arial", 12, QFont.Bold))
        equipment_title.setAlignment(Qt.AlignCenter)
        equipment_title.setStyleSheet("border: none; background: transparent;")
        equipment_layout.addWidget(equipment_title)

        equip_columns = QHBoxLayout()

        # Левая колонка - Начальное обмундирование
        left_equip = QVBoxLayout()
        left_equip.setSpacing(5)

        left_title = QLabel("Начальное обмундирование")
        left_title.setFont(QFont("Arial", 9, QFont.Bold))
        left_title.setAlignment(Qt.AlignCenter)
        left_title.setStyleSheet("border: none; background: transparent; margin-bottom: 5px;")
        left_equip.addWidget(left_title)

        self.left_equip_rows = []
        self.left_equip_layout = QVBoxLayout()
        self.left_equip_layout.setSpacing(2)

        for i in range(1):
            equip_input = QLineEdit()
            equip_input.setPlaceholderText("___")
            equip_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
            equip_input.textChanged.connect(lambda text, side='left': self.check_equip_rows(side))
            self.left_equip_rows.append(equip_input)
            self.left_equip_layout.addWidget(equip_input)

        left_equip.addLayout(self.left_equip_layout)
        left_equip.addStretch()

        equip_vline = QFrame()
        equip_vline.setFrameShape(QFrame.VLine)
        equip_vline.setFrameShadow(QFrame.Sunken)
        equip_vline.setStyleSheet("border: 1px solid #999;")

        # Правая колонка - Дополнительное снаряжение
        right_equip = QVBoxLayout()
        right_equip.setSpacing(5)

        right_title = QLabel("Дополнительное снаряжение")
        right_title.setFont(QFont("Arial", 9, QFont.Bold))
        right_title.setAlignment(Qt.AlignCenter)
        right_title.setStyleSheet("border: none; background: transparent; margin-bottom: 5px;")
        right_equip.addWidget(right_title)

        self.right_equip_rows = []
        self.right_equip_layout = QVBoxLayout()
        self.right_equip_layout.setSpacing(2)

        for i in range(6):
            equip_input = QLineEdit()
            equip_input.setPlaceholderText("___")
            equip_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
            equip_input.textChanged.connect(lambda text, side='right': self.check_equip_rows(side))
            self.right_equip_rows.append(equip_input)
            self.right_equip_layout.addWidget(equip_input)

        right_equip.addLayout(self.right_equip_layout)
        right_equip.addStretch()

        equip_columns.addLayout(left_equip, 1)
        equip_columns.addWidget(equip_vline)
        equip_columns.addLayout(right_equip, 1)

        equipment_layout.addLayout(equip_columns)
        equipment_block.setLayout(equipment_layout)

        # БЛОК МОНЕТ (отдельный блок справа от снаряжения)
        coins_block = QFrame()
        coins_block.setStyleSheet("""
            QFrame {
                background-color: #E8E8E8;
                border: 1px solid #999;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        coins_block.setMaximumWidth(120)
        coins_block.setMinimumWidth(100)
        coins_layout = QVBoxLayout()
        coins_layout.setSpacing(5)
        coins_layout.setContentsMargins(5, 5, 5, 5)

        # Заголовок
        coins_title = QLabel("Монеты")
        coins_title.setFont(QFont("Arial", 12, QFont.Bold))
        coins_title.setAlignment(Qt.AlignCenter)
        coins_title.setStyleSheet("border: none; background: transparent;")
        coins_layout.addWidget(coins_title)

        # ПМ
        pm_layout = QVBoxLayout()
        pm_layout.setSpacing(2)
        pm_label = QLabel("ПМ")
        pm_label.setAlignment(Qt.AlignCenter)
        pm_label.setStyleSheet("border: none; background: transparent; font-size: 9px; font-weight: bold;")
        pm_input = QLineEdit()
        pm_input.setPlaceholderText("___")
        pm_input.setAlignment(Qt.AlignCenter)
        pm_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 3px; background: white;")
        pm_layout.addWidget(pm_label)
        pm_layout.addWidget(pm_input)
        coins_layout.addLayout(pm_layout)

        # ЗМ
        zm_layout = QVBoxLayout()
        zm_layout.setSpacing(2)
        zm_label = QLabel("ЗМ")
        zm_label.setAlignment(Qt.AlignCenter)
        zm_label.setStyleSheet("border: none; background: transparent; font-size: 9px; font-weight: bold;")
        zm_input = QLineEdit()
        zm_input.setPlaceholderText("___")
        zm_input.setAlignment(Qt.AlignCenter)
        zm_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 3px; background: white;")
        zm_layout.addWidget(zm_label)
        zm_layout.addWidget(zm_input)
        coins_layout.addLayout(zm_layout)

        # СМ
        sm_layout = QVBoxLayout()
        sm_layout.setSpacing(2)
        sm_label = QLabel("СМ")
        sm_label.setAlignment(Qt.AlignCenter)
        sm_label.setStyleSheet("border: none; background: transparent; font-size: 9px; font-weight: bold;")
        sm_input = QLineEdit()
        sm_input.setPlaceholderText("___")
        sm_input.setAlignment(Qt.AlignCenter)
        sm_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 3px; background: white;")
        sm_layout.addWidget(sm_label)
        sm_layout.addWidget(sm_input)
        coins_layout.addLayout(sm_layout)

        # ММ
        mm_layout = QVBoxLayout()
        mm_layout.setSpacing(2)
        mm_label = QLabel("ММ")
        mm_label.setAlignment(Qt.AlignCenter)
        mm_label.setStyleSheet("border: none; background: transparent; font-size: 9px; font-weight: bold;")
        mm_input = QLineEdit()
        mm_input.setPlaceholderText("___")
        mm_input.setAlignment(Qt.AlignCenter)
        mm_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 3px; background: white;")
        mm_layout.addWidget(mm_label)
        mm_layout.addWidget(mm_input)
        coins_layout.addLayout(mm_layout)

        coins_layout.addStretch()
        coins_block.setLayout(coins_layout)

        # Сохраняем ссылки на поля монет
        self.coins = {
            "ПМ": pm_input,
            "ЗМ": zm_input,
            "СМ": sm_input,
            "ММ": mm_input
        }

        # Добавляем оба блока в контейнер
        equipment_container_layout.addWidget(equipment_block, 3)
        equipment_container_layout.addWidget(coins_block)

        # Добавляем контейнер на страницу
        page2_layout.addWidget(equipment_container)

        # Конец страницы 2
        page2_content.setLayout(page2_layout)
        scroll2.setWidget(page2_content)

        # Страница 3
        scroll3 = QScrollArea()
        scroll3.setWidgetResizable(True)
        scroll3.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        page3_content = QWidget()
        page3_layout = QVBoxLayout()
        page3_layout.setSpacing(10)
        page3_layout.setContentsMargins(0, 0, 0, 0)

        title_label = QLabel("Справочник")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("margin-top: 5px; margin-bottom: 5px;")
        page3_layout.addWidget(title_label)

        buttons_block, buttons_layout = self.create_block("", "#E8E8E8")

        reference_categories = [
            ("Оружие", self.reference.get_weapons()),
            ("Броня", self.reference.get_armor()),
            ("Наборы инструментов", self.reference.get_tool_sets()),
            ("Языки", self.reference.get_languages()),
            ("Предметы", self.reference.get_items()),
            ("Расы", self.reference.get_races()),  # Изменено
            ("Классы", self.reference.get_classes()),  # Изменено
            ("Предыстории", self.reference.get_backgrounds())
        ]

        buttons_layout.setSpacing(10)

        for category_name, items in reference_categories:
            btn = QPushButton(category_name)
            btn.setMinimumHeight(40)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: white;
                    color: black;
                    border: 1px solid #999;
                    border-radius: 5px;
                    padding: 10px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #f0f0f0;
                }
                QPushButton:pressed {
                    background-color: #e0e0e0;
                }
            """)
            btn.clicked.connect(
                lambda checked, name=category_name, item_list=items: self.open_reference_window(name, item_list))
            buttons_layout.addWidget(btn)

        page3_layout.addWidget(buttons_block)
        page3_layout.addStretch()

        page3_content.setLayout(page3_layout)
        scroll3.setWidget(page3_content)

        # Страница 4 - Лицензия и атрибуция
        scroll4 = QScrollArea()
        scroll4.setWidgetResizable(True)
        scroll4.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        page4_content = QWidget()
        page4_layout = QVBoxLayout()
        page4_layout.setSpacing(10)
        page4_layout.setContentsMargins(20, 20, 20, 20)

        license_text = QTextEdit()
        license_text.setReadOnly(True)
        license_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ccc;
                border-radius: 5px;
                padding: 15px;
                background: white;
                font-size: 11px;
                line-height: 1.5;
            }
        """)

        license_html = """
        <h2>Лицензия и атрибуция</h2>

        <p>This work includes material from the <strong>System Reference Document 5.1 (“SRD 5.1”)</strong> by Wizards of the Coast LLC.</p>

        <p>Available at: <a href="https://dnd.wizards.com/resources/systems-reference-document">https://dnd.wizards.com/resources/systems-reference-document</a></p>

        <p>The SRD 5.1 is licensed under the <strong>Creative Commons Attribution 4.0 International License</strong> (CC BY 4.0).</p>

        <p>You can view a copy of this license at:<br>
        <a href="https://creativecommons.org/licenses/by/4.0/">https://creativecommons.org/licenses/by/4.0/</a></p>

        <hr>

        <h3>Использованные материалы</h3>
        <ul>
        <li>Классы: Варвар, Плут, Рейнджер</li>
        <li>Расы: Человек, Эльф, Тифлинг</li>
        <li>Предыстория: Прислужник</li>
        <li>Механики расчёта характеристик персонажа и его атрибутов</li>
        <li>Оружие, броня, предметы и снаряжение из SRD 5.1</li>
        </ul>

        <hr>

        <p><small>Данное приложение создано в ознакомительных и образовательных целях. Все права на оригинальные материалы принадлежат Wizards of the Coast LLC.</small></p>
        """

        license_text.setHtml(license_html)
        page4_layout.addWidget(license_text)

        page4_content.setLayout(page4_layout)
        scroll4.setWidget(page4_content)

        self.stacked_widget.addWidget(scroll1)  # Страница 1
        self.stacked_widget.addWidget(scroll2)  # Страница 2
        self.stacked_widget.addWidget(scroll3)  # Страница 3 (справочник)
        self.stacked_widget.addWidget(scroll4)  # Страница 4 (лицензия)

        outer_layout.addWidget(self.stacked_widget)

        self.setLayout(outer_layout)
        self.setWindowTitle('Лист персонажа')
        self.setGeometry(50, 50, 1100, 900)

        self.connect_save_signals()

    def add_weapon_row(self):
        row_layout = QHBoxLayout()
        row_layout.setSpacing(5)

        inputs = []
        for i in range(4):
            input_field = QLineEdit()
            input_field.setPlaceholderText("___")
            input_font = QFont()
            input_font.setPointSize(8)
            input_field.setFont(input_font)
            input_field.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px;")

            input_field.textChanged.connect(lambda text, row=len(self.weapon_rows): self.check_weapon_rows(row))

            inputs.append(input_field)
            row_layout.addWidget(input_field)

        self.weapons_container.addLayout(row_layout)
        self.weapon_rows.append(inputs)

    def check_weapon_rows(self, row_index):
        """Проверяет строки оружия и добавляет/удаляет их по необходимости"""
        if row_index >= len(self.weapon_rows):
            return

        # Проверяем последнюю строку
        last_row = self.weapon_rows[-1]
        last_row_filled = any(input_field.text().strip() for input_field in last_row)

        # Проверяем предпоследнюю строку (если она есть)
        prev_row_filled = False
        if len(self.weapon_rows) >= 2:
            prev_row = self.weapon_rows[-2]
            prev_row_filled = any(input_field.text().strip() for input_field in prev_row)

        # Если последняя строка заполнена и строк меньше 15, добавляем новую
        if last_row_filled and len(self.weapon_rows) < 15:
            self.add_weapon_row()

        # Если последняя строка пустая, а предпоследняя тоже пустая и строк больше 6, удаляем последнюю
        elif not last_row_filled and len(self.weapon_rows) > 6:
            if not prev_row_filled:
                self.remove_last_weapon_row()

        # Если заполненных строк меньше 6, но общее количество строк меньше 6, добавляем до 6
        # Подсчитываем количество заполненных строк
        filled_count = 0
        for row_inputs in self.weapon_rows:
            if any(input_field.text().strip() for input_field in row_inputs):
                filled_count += 1

        # Если заполненных строк меньше 6 и общее количество строк меньше 6, добавляем строки
        while filled_count < 6 and len(self.weapon_rows) < 6:
            self.add_weapon_row()
            filled_count = 0
            for row_inputs in self.weapon_rows:
                if any(input_field.text().strip() for input_field in row_inputs):
                    filled_count += 1

    def remove_last_weapon_row(self):
        if len(self.weapon_rows) > 6:
            last_layout = self.weapons_container.itemAt(self.weapons_container.count() - 1)
            if last_layout:
                while last_layout.count():
                    item = last_layout.takeAt(0)
                    if item.widget():
                        item.widget().deleteLater()
                self.weapons_container.removeItem(last_layout)
            self.weapon_rows.pop()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'pet'):
            max_x = self.width() - self.pet.sprite_size
            max_y = self.height() - self.pet.sprite_size

            new_x = max(0, min(self.pet.x(), max_x))
            new_y = max(0, min(self.pet.y(), max_y))
            self.pet.move(new_x, new_y)

    def check_equip_rows(self, side):
        if side == 'left':
            rows = self.left_equip_rows
            layout = self.left_equip_layout

            last_input = rows[-1]
            is_filled = bool(last_input.text().strip())

            # Проверяем, есть ли у текущего класса начальное обмундирование
            class_name = self.class_combo.currentText()
            class_info = self.reference.get_class_info(class_name) if class_name else {}
            starting_gear = class_info.get('начальное_обмундирование', [])
            max_rows = len(starting_gear) if starting_gear else 6

            if is_filled and len(rows) < max_rows:
                new_input = QLineEdit()
                new_input.setPlaceholderText("___")
                new_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
                new_input.textChanged.connect(lambda text, s=side: self.check_equip_rows(s))
                rows.append(new_input)
                layout.addWidget(new_input)
            elif not is_filled and len(rows) > 1:
                if len(rows) >= 2:
                    prev_input = rows[-2]
                    if not prev_input.text().strip():
                        last_widget = rows.pop()
                        layout.removeWidget(last_widget)
                        last_widget.deleteLater()
        else:
            # Правая колонка - Дополнительное снаряжение
            rows = self.right_equip_rows
            layout = self.right_equip_layout

            last_input = rows[-1]
            is_filled = bool(last_input.text().strip())

            # Проверяем предпоследнюю строку (если она есть)
            prev_filled = False
            if len(rows) >= 2:
                prev_input = rows[-2]
                prev_filled = bool(prev_input.text().strip())

            # Если последняя строка заполнена, добавляем новую (максимум 20)
            if is_filled and len(rows) < 20:
                new_input = QLineEdit()
                new_input.setPlaceholderText("___")
                new_input.setStyleSheet("border: 1px solid #ccc; border-radius: 2px; padding: 2px; background: white;")
                new_input.textChanged.connect(lambda text, s=side: self.check_equip_rows(s))
                rows.append(new_input)
                layout.addWidget(new_input)

            # Если последняя строка пустая, а предпоследняя тоже пустая и строк больше 7, удаляем последнюю
            elif not is_filled and len(rows) > 7:
                if not prev_filled:
                    last_widget = rows.pop()
                    layout.removeWidget(last_widget)
                    last_widget.deleteLater()

        # Обновляем таблицу оружия при изменении снаряжения
        self.update_weapons_table()

    def connect_save_signals(self):
        for child in self.findChildren(QLineEdit):
            child.textChanged.connect(self.save_state)
        for child in self.findChildren(QCheckBox):
            child.stateChanged.connect(self.save_state)
        for child in self.findChildren(QTextEdit):
            child.textChanged.connect(self.save_state)
        if hasattr(self, 'dex_mod'):
            self.dex_mod.textChanged.connect(self.calculate_ac)
            self.dex_mod.textChanged.connect(self.update_initiative_cell)
        if hasattr(self, 'level_input'):
            self.level_input.textChanged.connect(self.calculate_ac)
        if hasattr(self, 'k_mod'):
            self.k_mod.textChanged.connect(self.update_weapons_table)
        if hasattr(self, 'dex_mod'):
            self.dex_mod.textChanged.connect(self.update_weapons_table)
        if hasattr(self, 'level_input'):
            self.level_input.textChanged.connect(self.calculate_ac)
            self.level_input.textChanged.connect(self.update_class_abilities)
        if hasattr(self, 'prof_bonus_input'):
            self.prof_bonus_input.textChanged.connect(self.update_weapons_table)
            self.prof_bonus_input.textChanged.connect(self.update_passive_perception_cell)
        if hasattr(self, 'wis_mod'):
            self.wis_mod.textChanged.connect(self.update_passive_perception_cell)
        if "Восприятие" in self.skill_checkboxes:
            self.skill_checkboxes["Восприятие"].stateChanged.connect(self.update_passive_perception_cell)
        if hasattr(self, 'class_combo'):
            self.class_combo.currentTextChanged.connect(self.update_class_abilities)
        if hasattr(self, 'race_combo') and self.race_combo is not None:
            self.race_combo.currentTextChanged.connect(self.update_race_features)
        if hasattr(self, 'race_combo') and self.race_combo is not None:
            self.race_combo.currentTextChanged.connect(self.update_race_features)
            self.race_combo.currentTextChanged.connect(self.update_race_languages_info)

    def load_state(self):
        try:
            with open('last_state.json', 'r', encoding='utf-8') as f:
                self.saved_state = json.load(f)
        except FileNotFoundError:
            self.saved_state = {}

    def save_state(self):
        state = {}

        state['background'] = self.background_combo.currentText()
        state['class'] = self.class_combo.currentText()
        state['race'] = self.race_combo.currentText()
        state['level'] = self.level_input.text() if hasattr(self, 'level_input') else ""
        state['name'] = self.name_input.text() if hasattr(self, 'name_input') else ""

        # Сохраняем значения характеристик
        if hasattr(self, 'k_value'):
            state['str_value'] = self.k_value.text()
        if hasattr(self, 'dex_value'):
            state['dex_value'] = self.dex_value.text()
        if hasattr(self, 'con_value'):
            state['con_value'] = self.con_value.text()
        if hasattr(self, 'int_value'):
            state['int_value'] = self.int_value.text()
        if hasattr(self, 'wis_value'):
            state['wis_value'] = self.wis_value.text()
        if hasattr(self, 'cha_value'):
            state['cha_value'] = self.cha_value.text()

        for i, ability in enumerate(self.left_abilities):
            state[f'left_ability_{i}'] = ability.text()

        # Сохраняем все QLineEdit, но с уникальными ключами
        for child in self.findChildren(QLineEdit):
            if child == self.prof_bonus_input:
                continue
            if child.objectName():
                state[f'lineedit_{child.objectName()}'] = child.text()

        # Сохраняем снаряжение по индексам
        if hasattr(self, 'left_equip_rows'):
            for i, lineedit in enumerate(self.left_equip_rows):
                if isinstance(lineedit, QLineEdit):
                    state[f'left_equip_{i}'] = lineedit.text()

        if hasattr(self, 'right_equip_rows'):
            for i, lineedit in enumerate(self.right_equip_rows):
                if isinstance(lineedit, QLineEdit):
                    state[f'right_equip_{i}'] = lineedit.text()

        # Сохраняем QCheckBox
        for i, child in enumerate(self.findChildren(QCheckBox)):
            state[f'checkbox_{i}'] = child.isChecked()

        # Сохраняем QTextEdit
        for i, child in enumerate(self.findChildren(QTextEdit)):
            if child.toPlainText():
                state[f'textedit_{i}'] = child.toPlainText()

        # Сохраняем выбранные значения из выпадающих списков начального обмундирования
        if hasattr(self, 'left_equip_rows'):
            for i, widget in enumerate(self.left_equip_rows):
                if isinstance(widget, QComboBox):
                    state[f'starting_gear_choice_{i}'] = widget.currentText()

        if hasattr(self, 'death_successes'):
            for i, checkbox in enumerate(self.death_successes):
                state[f'death_success_{i}'] = checkbox.isChecked()
        if hasattr(self, 'death_fails'):
            for i, checkbox in enumerate(self.death_fails):
                state[f'death_fail_{i}'] = checkbox.isChecked()
        if hasattr(self, 'background_combo'):
            state['background_equipment_saved'] = self.background_combo.currentText() != ""

        # Сохраняем таблицу оружия (пользовательские данные)
        if hasattr(self, 'weapon_rows'):
            for i, row_inputs in enumerate(self.weapon_rows):
                for j, input_field in enumerate(row_inputs):
                    state[f'weapon_table_{i}_{j}'] = input_field.text()

        with open('last_state.json', 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

        # Сохраняем значения новых ячеек (только если они были изменены вручную)
        if hasattr(self, 'stats_cells'):
            for name, cell in self.stats_cells.items():
                # Сохраняем только если значение отличается от автоматического
                if name == "Скорость" and cell.text() != "30":
                    state[f'stat_cell_{name}'] = cell.text()
                elif name == "Размер" and cell.text() != "Средний":
                    state[f'stat_cell_{name}'] = cell.text()
                elif name == "Инициатива":
                    # Проверяем, не совпадает ли с модификатором ловкости
                    if hasattr(self, 'dex_mod') and cell.text() != self.dex_mod.text():
                        state[f'stat_cell_{name}'] = cell.text()
                elif name == "Пассивное восприятие":
                    # Проверяем, не совпадает ли с вычисленным значением
                    current_value = cell.text()
                    expected_value = ""
                    if hasattr(self, 'wis_mod') and hasattr(self, 'prof_bonus_input'):
                        wis_mod_text = self.wis_mod.text()
                        try:
                            wis_mod = int(wis_mod_text.replace('+', '')) if wis_mod_text else 0
                        except ValueError:
                            wis_mod = 0
                        prof_bonus_text = self.prof_bonus_input.text()
                        try:
                            prof_bonus = int(prof_bonus_text.replace('+', '')) if prof_bonus_text else 2
                        except ValueError:
                            prof_bonus = 2
                        perception_bonus = prof_bonus if self.skill_checkboxes.get("Восприятие",
                                                                                   False).isChecked() else 0
                        expected_value = str(10 + wis_mod + perception_bonus)
                    if current_value != expected_value:
                        state[f'stat_cell_{name}'] = current_value

        if hasattr(self, 'coins'):
            for coin_type, input_field in self.coins.items():
                state[f'coin_{coin_type}'] = input_field.text()

    def load_saved_data(self):
        lineedits = self.findChildren(QLineEdit)
        checkboxes = self.findChildren(QCheckBox)
        textedits = self.findChildren(QTextEdit)

        saved_class = self.saved_state.get('class', '')

        self.background_combo.setCurrentText(self.saved_state.get('background', ''))
        self.class_combo.setCurrentText(saved_class)
        self.race_combo.setCurrentText(self.saved_state.get('race', ''))

        # Восстанавливаем уровень
        if hasattr(self, 'level_input'):
            level_text = self.saved_state.get('level', '')
            if level_text:
                self.level_input.setText(level_text)

        # Восстанавливаем имя
        if hasattr(self, 'name_input'):
            name_text = self.saved_state.get('name', '')
            if name_text:
                self.name_input.setText(name_text)

        # Восстанавливаем значения характеристик
        if hasattr(self, 'k_value') and 'str_value' in self.saved_state:
            self.k_value.setText(self.saved_state['str_value'])
        if hasattr(self, 'dex_value') and 'dex_value' in self.saved_state:
            self.dex_value.setText(self.saved_state['dex_value'])
        if hasattr(self, 'con_value') and 'con_value' in self.saved_state:
            self.con_value.setText(self.saved_state['con_value'])
        if hasattr(self, 'int_value') and 'int_value' in self.saved_state:
            self.int_value.setText(self.saved_state['int_value'])
        if hasattr(self, 'wis_value') and 'wis_value' in self.saved_state:
            self.wis_value.setText(self.saved_state['wis_value'])
        if hasattr(self, 'cha_value') and 'cha_value' in self.saved_state:
            self.cha_value.setText(self.saved_state['cha_value'])

        for i, ability in enumerate(self.left_abilities):
            key = f'left_ability_{i}'
            if key in self.saved_state:
                ability.setText(self.saved_state[key])

        # Восстанавливаем снаряжение по специальным ключам
        if hasattr(self, 'left_equip_rows'):
            for i, lineedit in enumerate(self.left_equip_rows):
                if isinstance(lineedit, QLineEdit):
                    key = f'left_equip_{i}'
                    if key in self.saved_state:
                        lineedit.setText(self.saved_state[key])

        if hasattr(self, 'right_equip_rows'):
            for i, lineedit in enumerate(self.right_equip_rows):
                if isinstance(lineedit, QLineEdit):
                    key = f'right_equip_{i}'
                    if key in self.saved_state:
                        lineedit.setText(self.saved_state[key])

        # Восстанавливаем остальные QLineEdit
        for lineedit in lineedits:
            if lineedit == self.prof_bonus_input:
                continue
            if (hasattr(self, 'left_equip_rows') and lineedit in self.left_equip_rows) or \
                    (hasattr(self, 'right_equip_rows') and lineedit in self.right_equip_rows):
                continue
            if lineedit.objectName() and f'lineedit_{lineedit.objectName()}' in self.saved_state:
                lineedit.setText(self.saved_state[f'lineedit_{lineedit.objectName()}'])

        # Восстанавливаем чекбоксы
        for i, checkbox in enumerate(checkboxes):
            key = f'checkbox_{i}'
            if key in self.saved_state:
                checkbox.setChecked(self.saved_state[key])

        # Восстанавливаем текстовые поля
        for i, textedit in enumerate(textedits):
            key = f'textedit_{i}'
            if key in self.saved_state:
                textedit.setPlainText(self.saved_state[key])

        if hasattr(self, 'death_successes'):
            for i, checkbox in enumerate(self.death_successes):
                key = f'death_success_{i}'
                if key in self.saved_state:
                    checkbox.setChecked(self.saved_state[key])
        if hasattr(self, 'death_fails'):
            for i, checkbox in enumerate(self.death_fails):
                key = f'death_fail_{i}'
                if key in self.saved_state:
                    checkbox.setChecked(self.saved_state[key])

        if hasattr(self, 'level_input') and hasattr(self, 'current_hit_dice') and self.current_hit_dice:
            self.update_hit_dice()

        self.update_info_label()

        # После загрузки класса, восстанавливаем выпадающие списки
        if saved_class:
            QTimer.singleShot(100, self.restore_starting_gear_selections)

        QTimer.singleShot(150, self.calculate_ac)

        # Восстанавливаем таблицу оружия
        QTimer.singleShot(200, self.restore_weapons_table)

        self.update_initiative_cell()
        self.update_speed_cell()
        self.update_size_cell()
        self.update_passive_perception_cell()

        if hasattr(self, 'stats_cells'):
            for name, cell in self.stats_cells.items():
                key = f'stat_cell_{name}'
                if key in self.saved_state:
                    cell.setText(self.saved_state[key])

        QTimer.singleShot(200, self.update_class_abilities)
        QTimer.singleShot(200, self.update_race_features)
        QTimer.singleShot(100, self.update_race_languages_info)

        if hasattr(self, 'coins'):
            for coin_type, input_field in self.coins.items():
                key = f'coin_{coin_type}'
                if key in self.saved_state:
                    input_field.setText(self.saved_state[key])

    def update_class_abilities(self):
        """Обновляет список классовых умений на основе текущего класса и уровня"""
        # Проверяем, что атрибут существует
        if not hasattr(self, 'left_abilities'):
            print("left_abilities не найден")
            return

        # Получаем текущий класс и уровень
        class_name = self.class_combo.currentText()
        level_text = self.level_input.text() if hasattr(self, 'level_input') else ""

        print(f"Обновление умений: класс={class_name}, уровень={level_text}")

        # Сначала скрываем все строки
        for ability_input in self.left_abilities:
            if ability_input:
                ability_input.clear()
                ability_input.hide()

        if not class_name or not level_text:
            return

        try:
            current_level = int(level_text)
            if current_level < 1:
                current_level = 1
        except ValueError:
            return

        # Получаем информацию о классе из БД
        class_info = self.reference.get_class_info(class_name)
        if not class_info:
            print(f"Информация о классе {class_name} не найдена")
            return

        if 'классовые_умения' not in class_info:
            print(f"В классе {class_name} нет классовых умений")
            return

        abilities = class_info['классовые_умения']
        print(f"Найдено умений в БД: {len(abilities)}")

        filtered_abilities = []
        for ability in abilities:
            level = self.extract_ability_level(ability)
            if level is not None and level <= current_level:
                name = self.extract_ability_name(ability)
                filtered_abilities.append(f"{name} ({level} ур.)")
            elif level is None:
                name = self.extract_ability_name(ability)
                filtered_abilities.append(name)

        print(f"Отфильтровано умений для уровня {current_level}: {len(filtered_abilities)}")

        # Показываем только нужное количество строк
        for i, ability in enumerate(filtered_abilities):
            if i < len(self.left_abilities):
                self.left_abilities[i].setText(ability)
                self.left_abilities[i].show()
                print(f"Добавлено умение {i + 1}: {ability}")
            else:
                print(f"Не хватает строк для умения {i + 1}")

        # Принудительно обновляем layout
        if hasattr(self, 'left_abilities_widget'):
            self.left_abilities_widget.update()
            self.left_abilities_widget.parent().update()

    def extract_ability_level(self, ability_text):
        """Извлекает уровень из строки умения. Возвращает None если уровень не указан."""
        import re
        # Ищем "X уровень" или "(X уровень)" или "X/Y/Z уровень"
        match = re.search(r'\(?(\d+)(?:[/,]\s*\d+)*\s*уровень', ability_text)
        if match:
            # Если есть несколько уровней (9/13/17), ищем все числа
            all_numbers = re.findall(r'\d+', ability_text[match.start():match.end()])
            if len(all_numbers) > 1:
                return min(int(n) for n in all_numbers)
            return int(match.group(1))
        return None

    def extract_ability_name(self, ability_text):
        """Извлекает только название умения из строки (до первого дефиса или до упоминания уровня)"""
        import re
        # Ищем позицию первого дефиса
        dash_pos = ability_text.find(' - ')
        if dash_pos != -1:
            name = ability_text[:dash_pos]
        else:
            # Если дефиса нет, берём всё до первого упоминания уровня
            level_match = re.search(r'\s*[\(]?\d+\s*уровень', ability_text)
            if level_match:
                name = ability_text[:level_match.start()]
            else:
                name = ability_text

        # Убираем лишние пробелы и звёздочки
        name = name.strip().strip('*').strip()
        return name

    def extract_feature_name(self, feature_text):
        """Извлекает только название особенности из строки"""
        import re
        # Ищем название в формате **Название** - описание
        match = re.search(r'\*\*([^*]+)\*\*', feature_text)
        if match:
            return match.group(1)

        # Если нет звёздочек, ищем до дефиса или двоеточия
        for separator in [' - ', ': ', ' — ']:
            if separator in feature_text:
                return feature_text.split(separator)[0].strip()

        # Если разделителей нет, возвращаем как есть
        return feature_text.strip()

    def extract_feature_description(self, feature_text):
        """Извлекает описание особенности из строки"""
        import re
        # Убираем **Название** -
        text = re.sub(r'\*\*[^*]+\*\*\s*-\s*', '', feature_text)
        return text.strip()
    def restore_weapons_table(self):
        """Восстанавливает сохранённые данные таблицы оружия"""
        if not hasattr(self, 'weapon_rows'):
            return

        for i, row_inputs in enumerate(self.weapon_rows):
            for j, input_field in enumerate(row_inputs):
                key = f'weapon_table_{i}_{j}'
                if key in self.saved_state:
                    input_field.setText(self.saved_state[key])


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = CharacterSheet()
    window.show()
    sys.exit(app.exec_())