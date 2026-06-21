import sys
from PyQt6.QtWidgets import (QApplication, QWidget, QMainWindow, QLabel,
                              QPushButton, QSizePolicy, QFrame,
                              QHBoxLayout, QVBoxLayout)

from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QSize, Qt
from PyQt6.QtGui import QIcon

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(1000, 1000)
        self.setWindowTitle("ClickRondo")
        self.setUpWindow()
        self.show()

    def setUpWindow(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        main_horizontal_layout = QHBoxLayout(main_widget)

        self.side_panel = SidePanel(width=200)
        content_frame = QFrame()
        content_frame.setFrameShape(QFrame.Shape.StyledPanel)
        content_layout = QVBoxLayout(content_frame)

        content_layout.addStretch()

        main_horizontal_layout.addWidget(self.side_panel)
        main_horizontal_layout.addWidget(content_frame, 1)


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
        
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)

        self.setContent()
        

    def setContent(self):
        layout = QVBoxLayout(self)

        self.toggle_btn = QPushButton("☰")
        self.toggle_btn.clicked.connect(self.toggle)

        layout.insertWidget(0, self.toggle_btn)
        layout.addWidget(QPushButton("Scripts"))
        layout.addWidget(QPushButton("Settings"))


        layout.addStretch()


    def toggle(self):
        if self._is_expanded:
            self.collapse()
        else:
            self.expand()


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

        self._is_expanded = True

app = QApplication(sys.argv)
mainForm = MainWindow()



app.exec()