from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QPushButton
import sys

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setGeometry(3820//4, 2100//4, 500, 500)
        self.setWindowTitle("ClickRondo")
        self.setUpWindow()
        self.show()

    def setUpWindow(self):
        ...


app = QApplication(sys.argv)
mainForm = MainWindow()



app.exec()