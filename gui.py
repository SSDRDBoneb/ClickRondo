import sys
from typing import Callable, Iterable
from venv import logger
import gettext
import keyboard as kb
from back import Backend as bk
import threading
import time
from pygb import position
from PyQt6.QtWidgets import (QApplication, QWidget, QMainWindow, QLabel,
                              QPushButton, QSizePolicy, QFrame,
                              QHBoxLayout, QVBoxLayout, QLineEdit, QStackedWidget,
                              QComboBox)

from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QSize, Qt
from PyQt6.QtGui import QIcon, QDoubleValidator, QIntValidator

LANGS = ["en", "ru"]
SLEEP_AFTER_BUTTON = 1 # sec

translations = {
    lang: gettext.translation("messages", localedir="translations", languages=[lang], fallback=True)
    for lang in LANGS
}

def get_translator(lang: str):
    return translations.get(lang, translations["en"])

_ = get_translator("ru").gettext


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(600, 500)
        self.setWindowTitle("ClickRondo")
        self.setUpWindows()
        self.show()

    def setUpWindows(self):
        self.full_widget = QWidget() # Всё окно
        self.setCentralWidget(self.full_widget)

        self.main_horizontal_layout = QHBoxLayout(self.full_widget) # Разделитель на основную зону и меню
        self.main_horizontal_layout.setContentsMargins(2, 3, 2, 3)
        self.main_horizontal_layout.setSpacing(0)

        self.side_panel = SidePanel(width=200) # Создание боковой панели (меню)
        self.side_panel.addButton("home_btn", _("Home"))
        self.side_panel.getButton("home_btn").clicked.connect(lambda: self.changeWindow(0))
        self.side_panel.addButton("script_btn",_("Scripts"))
        self.side_panel.getButton("script_btn").clicked.connect(lambda: self.changeWindow(1))
        self.side_panel.addButton("calc_btn",_("Calc"))
        self.side_panel.getButton("calc_btn").clicked.connect(lambda: self.changeWindow(2))
        self.side_panel.addButton("settings_btn" ,_("Settings"))
        self.side_panel.getButton("settings_btn").clicked.connect(lambda: self.changeWindow(3))
        self.side_panel.setContent()

        self.content_stack = QStackedWidget()
        
        self.main_widget = self.setUpMainWidget()
        self.content_stack.addWidget(self.main_widget)
        self.script_widget = self.setUpSctiptWidget()
        self.content_stack.addWidget(self.script_widget)
        self.calc_widget = self.setUpCalcWidget()
        self.content_stack.addWidget(self.calc_widget)
        self.settings_widget = self.setUpSettingsWidget()
        self.content_stack.addWidget(self.settings_widget)


        self.main_horizontal_layout.addWidget(self.side_panel)
        self.main_horizontal_layout.addWidget(self.content_stack, 1)


    def setUpMainWidget(self) -> QWidget:
        main_widget = QWidget() # Контейнер для секторов основного окна
        main_widget_layout = QVBoxLayout(main_widget)

        main_top_frame = QFrame() # Основной верхний сектор
        main_top_frame.setFrameShape(QFrame.Shape.StyledPanel) 
        main_top_layout = QVBoxLayout(main_top_frame) # Слой для содержимого 
        ...
        main_top_layout.addStretch()


        main_bottom_left_frame = QFrame() # Левое нижнее окно для параметров мыши
        main_bottom_left_frame.setFrameShape(QFrame.Shape.StyledPanel)
        main_bottom_left_layout = QVBoxLayout(main_bottom_left_frame) # Слой для содержимого 

        input_areas_layout = QHBoxLayout(main_bottom_left_frame) # Слой x y
        self.input_x = getNumInput()
        self.input_x.setText(str(bk.x))
        label_x = QLabel("X: ")
        self.input_x.textChanged.connect(self.setCoords)
        self.input_y = getNumInput()
        self.input_y.setText(str(bk.y))
        label_y = QLabel("Y: ")
        self.input_y.textChanged.connect(self.setCoords)

        input_areas_layout.addWidget(label_x, 0)
        input_areas_layout.addWidget(self.input_x)
        input_areas_layout.addWidget(label_y, 0)
        input_areas_layout.addWidget(self.input_y)
        input_areas_layout.addStretch()
        #input_areas_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        main_bottom_left_layout.addLayout(input_areas_layout, 0)


        mouse_position_label = QLabel(_("Mouse position"))
        self.mouse_position_info_label = QLabel("X: 0\t Y: 0")

        iteration_limit_label = QLabel(_("iteration limit"))
        self.input_iteration_limit = getNumInput(lower=0)
        self.input_iteration_limit.textChanged.connect(self.setLimit)
        self.input_iteration_limit.setText(str(bk.iteration_lim))

        main_bottom_left_layout.addWidget(mouse_position_label)
        main_bottom_left_layout.addWidget(self.mouse_position_info_label)

        main_bottom_left_layout.addWidget(iteration_limit_label)
        main_bottom_left_layout.addWidget(self.input_iteration_limit)

        main_bottom_left_layout.addStretch()


        main_bottom_right_frame = QFrame() # Правое нижнее окно для горячих клавиш
        main_bottom_right_frame.setFrameShape(QFrame.Shape.StyledPanel)
        main_bottom_right_layout = QVBoxLayout(main_bottom_right_frame) # Слой для содержимого 
        main_bottom_right_layout.addWidget(QLabel(_("ALT+D")))
        main_bottom_right_layout.addWidget(QLabel(_("ALT+A")))
        main_bottom_right_layout.addWidget(QLabel(_("ALT+S")))
        main_bottom_right_layout.addStretch()

        main_bottom_container = QHBoxLayout(main_widget) # Хранилище для нижних панелей
        main_bottom_container.addWidget(main_bottom_left_frame, 0)
        main_bottom_container.addWidget(main_bottom_right_frame, 1)
        
        main_widget_layout.addWidget(main_top_frame, 7)
        main_widget_layout.addLayout(main_bottom_container, 3)


        main_widget_layout.setContentsMargins(1, 0, 0, 0)
        main_widget_layout.setSpacing(0)

        click_btn = QPushButton(_("Clicks"))
        click_point_btn = QPushButton(_("Clicks on point"))
        click_stop_btn = QPushButton(_("Stop"))

        click_btn.clicked.connect(lambda: click_func_btn(point=False))
        click_point_btn.clicked.connect(lambda: click_func_btn(point=True))
        click_stop_btn.clicked.connect(bk.stop)

        main_top_layout.addWidget(click_btn)
        main_top_layout.addWidget(click_point_btn)
        main_top_layout.addWidget(click_stop_btn)

        return main_widget

    def setUpSctiptWidget(self) -> QFrame:
        """ NOW VOID """
        script_widget = QFrame()
        script_widget.setFrameShape(QFrame.Shape.StyledPanel)

        ...

        return script_widget

    def setUpSettingsWidget(self) -> QFrame:
        """ NOW VOID """
        settings_widget = QFrame()
        settings_widget.setFrameShape(QFrame.Shape.StyledPanel)

        ...

        return settings_widget

    def setUpCalcWidget(self) -> QFrame:
        calc_widget = QFrame()
        calc_widget.setFrameShape(QFrame.Shape.StyledPanel)
        vbox_layout = QVBoxLayout(calc_widget)

        self.input_target = QLineEdit()
        self.input_target.setText("500")
        self.input_target.textChanged.connect(self.calculate_time)
        self.input_efficiency = QLineEdit()
        self.input_efficiency.setText("2")
        self.input_efficiency.textChanged.connect(self.calculate_time)
        self.input_start_value = QLineEdit()
        self.input_start_value.setText("0")
        self.input_start_value.textChanged.connect(self.calculate_time)
        self.input_per = QComboBox()
        self.input_per_dict = {_("sec"): 1, _("min"): 60, _("hour"): 3600}
        self.input_per.addItems(self.input_per_dict.keys())
        self.input_per.currentIndexChanged.connect(self.calculate_time)

        self.calc_res_sec = QLineEdit()
        self.calc_res_sec.setText("0")
        self.calc_res_sec.setReadOnly(True)

        self.calc_res_min = QLineEdit()
        self.calc_res_min.setText("0")
        self.calc_res_min.setReadOnly(True)

        self.calc_res_hour = QLineEdit()
        self.calc_res_hour.setText("0")
        self.calc_res_hour.setReadOnly(True)

        self.calc_res_day = QLineEdit()
        self.calc_res_day.setText("0")
        self.calc_res_day.setReadOnly(True)

        vbox_layout.addStretch()

        hbox_layout_target = self.set_h_box((QLabel(_("Target")), self.input_target))
        vbox_layout.addLayout(hbox_layout_target)

        hbox_layout_efficiency = self.set_h_box([QLabel(_("Efficiency")), self.input_efficiency])
        vbox_layout.addLayout(hbox_layout_efficiency)

        hbox_layout_per = self.set_h_box([QLabel(_("Per")), self.input_per])
        vbox_layout.addLayout(hbox_layout_per)

        hbox_layout_start = self.set_h_box([QLabel(_("Start Value")), self.input_start_value])
        vbox_layout.addLayout(hbox_layout_start)

        hbox_layout_res = self.set_h_box([QLabel(_("Res")), self.calc_res_sec, self.calc_res_min, self.calc_res_hour, self.calc_res_day])
        vbox_layout.addLayout(hbox_layout_res)

        vbox_layout.addStretch()



        return calc_widget

    def calculate_time(self) -> None:
        target_text = self.input_target.text().replace(",",".")
        effic_text = self.input_efficiency.text().replace(",",".")
        start_text = self.input_start_value.text().replace(",",".")
        per_koef = self.input_per_dict[self.input_per.currentText()] # Выпадающее поле с индексами соответсующие коэф умножения для приведения к секундам (*1, *60, *3600 ...). Можно использовать словарь, если нельзя задать числом

        try:
            target = float(target_text) if target_text else 0.0
            effic = float(effic_text) if effic_text else 0.0       
            start = float(start_text) if start_text else 0.0
        except:
            return

        res_time = 0
        try:
            res_time = (target - start)*per_koef/effic
            self.calc_res_sec.setText(f"{round(res_time, 2)} {_("sec")}")
            self.calc_res_min.setText(f"{round(res_time/60, 2)} {_("min")}")
            self.calc_res_hour.setText(f"{round(res_time/3600, 2)} {_("hour")}")
            self.calc_res_day.setText(f"{round(res_time/3600/24, 2)} {_("day")}")
        except ZeroDivisionError:
            res_time = "inf"
            self.calc_res_sec.setText(f"{res_time} {_("sec")}")
            self.calc_res_min.setText(f"{res_time} {_("min")}")
            self.calc_res_hour.setText(f"{res_time} {_("hour")}")
            self.calc_res_day.setText(f"{res_time} {_("day")}")
        

    def set_h_box(self, elems:Iterable[QWidget], left_stretch:bool = False, right_stretch:bool = True) -> QHBoxLayout:
        hbox = QHBoxLayout()
        if left_stretch:
            hbox.addStretch()

        for elem in elems:
            hbox.addWidget(elem)

        if right_stretch:
            hbox.addStretch()

        return hbox

    def setCoords(self) -> None:
        x_text = self.input_x.text()
        y_text = self.input_y.text()
        if not x_text: x_text = bk.x # Обработка на null
        if not y_text: y_text = bk.y
        x, y = int(x_text), int(y_text)
        bk.set_point(x, y)

    def setLimit(self) -> None:
        lim_text = self.input_iteration_limit.text()
        if not lim_text: return

        bk.set_iteration_limit(int(lim_text))

        
    def changeWindow(self, id: int) -> None:
        self.content_stack.setCurrentIndex(id)
        bk.logger.debug(f"Change to {id}")

# Надо бы сделать из этого правда независимую настраиваемую конструкцию
class SidePanel(QFrame):
    def __init__(self, parent = None, width=300):
        super().__init__(parent)
        self._collapsed_width = 40
        self._full_width = width
        self._animation_duration = 200
        self._is_expanded = True
        self._button_menu_dict: dict[str, QPushButton] = {}


        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFixedWidth(width)
        self.setMinimumWidth(self._collapsed_width)

        self._animation = QPropertyAnimation(self, b"maximumWidth")
        self._animation.setDuration(self._animation_duration)
        
        self._animation.setEasingCurve(QEasingCurve.Type.OutQuad)
        self._animation.finished.connect(self.afterAnimation)
        

    def setContent(self):
        layout = QVBoxLayout(self)

        self.toggle_btn = QPushButton("☰")
        self.toggle_btn.clicked.connect(self.toggle)

        layout.insertWidget(0, self.toggle_btn)
        for button in self._button_menu_dict.values():
            layout.addWidget(button)

        layout.addStretch()


    def toggle(self) -> None:
        if self._is_expanded:
            self.collapse()
        else:
            self.expand()

    def addButton(self, name: str, text: str) -> None:
        self._button_menu_dict[name] = QPushButton(text)

    def getButton(self, key: str) -> QPushButton:
        return self._button_menu_dict[key]

    def setButtonVisible(self, visible=True) -> None:
        for button in self._button_menu_dict.values():
            button.setVisible(visible)


    def collapse(self) -> None:
        self._animation.stop() # Если уже была запущена (заспамили нам кнопку)

        self._animation.setStartValue(self.maximumWidth()) # Хоть у нас есть константа для максимальной ширины, но, в теории, в процессе старой анимации мы могли застрять на другом значении
        self._animation.setEndValue(self._collapsed_width)

        self._animation.start()

        self._is_expanded = False
        


    def expand(self):
        self._animation.stop() # Если уже была запущена (заспамили нам кнопку)

        self._animation.setStartValue(self.maximumWidth()) # Хоть у нас есть константа для максимальной ширины, но, в теории, в процессе старой анимации мы могли застрять на другом значении
        self._animation.setEndValue(self._full_width)

        self._animation.start()

        self.setButtonVisible(visible=True)
        self._is_expanded = True


    def afterAnimation(self) -> None:
        self.setButtonVisible(self._is_expanded)

# Думаю, это лучше уже удалить и забыть...
class CalcSide(QFrame):
    ...


def getNumInput(parent: QWidget|None = None, lower: int = -30000, upper: int = 30000) -> QLineEdit:
    line = QLineEdit(parent=parent)
    line.setValidator(QIntValidator(lower, upper))
    line.setMaximumWidth(100)
    return line


def click_func_btn(point: bool = False) -> None:
    bk.logger.info(f"Pressed Button (point={point})")
    time.sleep(SLEEP_AFTER_BUTTON)
    bk.click_func(point=point)

def update_position(label: QLabel) -> None:
    while True:
        try: 
            time.sleep(1/bk.update_frequency) # Для не чрезмерной нагрузки системы
            x, y = position()
            label.setText(f"X: {x} Y: {y}")
        except RuntimeError: # Возникает при закрытии приложения, т.к. лейбл удаляется
            ...


app = QApplication(sys.argv)
mainForm = MainWindow()

kb.add_hotkey("alt+a", lambda: bk.click_func(True))
kb.add_hotkey("alt+d", bk.click_func)
kb.add_hotkey("alt+s", bk.stop)


threading.Thread(target=update_position, args=(mainForm.mouse_position_info_label, ), daemon=True).start()

bk.set_const()

app.exec()