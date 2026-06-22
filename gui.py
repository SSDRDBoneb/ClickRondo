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
        main_widget = QWidget() # Всё окно
        self.setCentralWidget(main_widget)

        main_horizontal_layout = QHBoxLayout(main_widget) # Разделитель на основную зону и меню

        self.side_panel = SidePanel(width=200) # Создание боковой панели (меню)
        self.content_frame = QFrame() # Основное правое окно 
        self.content_frame.setFrameShape(QFrame.Shape.StyledPanel) 
        self.content_layout = QHBoxLayout(self.content_frame) # Содержимое основного окна

        self.setUpContentFrame()
        
        main_horizontal_layout.addWidget(self.side_panel)
        main_horizontal_layout.addWidget(self.content_frame, 1)

    def setUpContentFrame(self):
        self.content_layout.addWidget(QPushButton("Clicks"))
        self.content_layout.addWidget(QPushButton("Clicks on point"))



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