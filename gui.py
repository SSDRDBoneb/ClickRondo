import sys
from PyQt6.QtWidgets import (QApplication, QWidget, QMainWindow, QLabel,
                              QPushButton, QSizePolicy, QFrame,
                              QHBoxLayout, QVBoxLayout)

from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QSize, Qt
from PyQt6.QtGui import QIcon
import keyboard as kb
from back import Backend as bk

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(600, 500)
        self.setWindowTitle("ClickRondo")
        self.setUpWindow()
        self.show()

    def setUpWindow(self):
        self.full_widget = QWidget() # Всё окно
        self.setCentralWidget(self.full_widget)

        self.main_horizontal_layout = QHBoxLayout(self.full_widget) # Разделитель на основную зону и меню

        self.side_panel = SidePanel(width=200) # Создание боковой панели (меню)

        self.main_widget = QWidget() # Контейнер для секторов основного окна
        self.main_widget_layout = QVBoxLayout(self.main_widget)

        self.main_top_frame = QFrame() # Основной верхний сектор
        self.main_top_frame.setFrameShape(QFrame.Shape.StyledPanel) 
        self.main_top_layout = QVBoxLayout(self.main_top_frame) # Слой для содержимого 
        ...
        self.main_top_layout.addStretch()


        self.main_bottom_left_frame = QFrame() # Левое нижнее окно для параметров мыши
        self.main_bottom_left_frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.main_bottom_left_layout = QVBoxLayout(self.main_bottom_left_frame) # Слой для содержимого 
        ...
        self.main_bottom_left_layout.addStretch()


        self.main_bottom_right_frame = QFrame() # Правое нижнее окно для горячих клавиш
        self.main_bottom_right_frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.main_bottom_right_layout = QVBoxLayout(self.main_bottom_right_frame) # Слой для содержимого 
        ...
        self.main_bottom_right_layout.addStretch()

        self.main_bottom_container = QHBoxLayout(self.main_widget) # Хранилище для нижних панелей
        self.main_bottom_container.addWidget(self.main_bottom_left_frame)
        self.main_bottom_container.addWidget(self.main_bottom_right_frame)
        
        self.main_widget_layout.addWidget(self.main_top_frame, 7)
        self.main_widget_layout.addLayout(self.main_bottom_container, 3)

        self.setUpContentFrame()
        
        self.main_horizontal_layout.addWidget(self.side_panel)
        #main_horizontal_layout.addWidget(self.main_frame, 1)
        self.main_horizontal_layout.addWidget(self.main_widget, 1)

        self.main_horizontal_layout.setContentsMargins(0, 0, 0, 0)
        self.main_horizontal_layout.setSpacing(0)
        self.main_widget_layout.setContentsMargins(0, 0, 0, 0)
        self.main_widget_layout.setSpacing(0)

    def setUpContentFrame(self):
        self.main_top_layout.addWidget(QPushButton("Clicks"))
        self.main_top_layout.addWidget(QPushButton("Clicks on point"))



class SidePanel(QFrame):
    def __init__(self, parent = None, width=300):
        super().__init__(parent)
        self._collapsed_width = 40
        self._full_width = width
        self._animation_duration = 200
        self._is_expanded = True

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFixedWidth(width)
        self.setMinimumWidth(self._collapsed_width)

        self._animation = QPropertyAnimation(self, b"maximumWidth")
        self._animation.setDuration(self._animation_duration)
        
        self._animation.setEasingCurve(QEasingCurve.Type.OutQuad)
        self._animation.finished.connect(self.afterAnimation)

        self.setContent()
        

    def setContent(self):
        layout = QVBoxLayout(self)

        self.toggle_btn = QPushButton("☰")
        self.toggle_btn.clicked.connect(self.toggle)

        self._button_menu_list = []
        self._button_menu_list.append(QPushButton("Scripts"))
        self._button_menu_list.append(QPushButton("Settings"))
        self._button_menu_list.append(QPushButton("Calc"))

        layout.insertWidget(0, self.toggle_btn)
        for button in self._button_menu_list:
            layout.addWidget(button)


        layout.addStretch()


    def toggle(self):
        if self._is_expanded:
            self.collapse()
        else:
            self.expand()


    def setButtonVisible(self, visible=True):
        for button in self._button_menu_list:
            button.setVisible(visible)


    def collapse(self):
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


    def afterAnimation(self):
        self.setButtonVisible(self._is_expanded)


app = QApplication(sys.argv)
mainForm = MainWindow()

kb.add_hotkey("alt+a", bk.click_func_point)
kb.add_hotkey("alt+d", bk.click_func)
kb.add_hotkey("alt+s", bk.stop)

bk.set_const()
# Нужно, чтобы прога не закрывалась сразу же. По сути, hotkey для закрытия
#kb.wait("alt+x") 


app.exec()