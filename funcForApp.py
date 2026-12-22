import sys
import datetime #импорт
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QApplication, QRadioButton, QTextEdit, QWidget, QVBoxLayout, QHBoxLayout,
                             QLineEdit, QPushButton, QListWidget, QListWidgetItem,
                             QProgressBar, QLabel, QMessageBox, QGridLayout, QAbstractButton, QButtonGroup)
import pandas as pd
import os
import csv
import datetime


STYLE_QSS = """
/* Общий фон окна */
QWidget {
    background-color: #1E1E2E;
    color: #CDD6F4;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 14px;
}

/* Заголовок с месяцем и годом */
QLabel#monthLabel {
    font-size: 17px;
    font-weight: bold;
    color: #FFFFFF;
    padding: 6px;
}

/* Дни недели (ПН - ВС) */
QLabel#weekDayLabel {
    color: #89B4FA;
    font-weight: bold;
    font-size: 12px;
    padding: 4px 0;
}

/* Кнопки переключения месяцев (< и >) */
QPushButton#navButton {
    background-color: #313244;
    color: #CDD6F4;
    border: none;
    border-radius: 8px;
    font-weight: bold;
    min-width: 34px;
    min-height: 34px;
}
QPushButton#navButton:hover {
    background-color: #45475A;
    color: #FFFFFF;
}
QPushButton#navButton:pressed {
    background-color: #585B70;
}

/* Кнопки чисел календаря */
QPushButton {
    background-color: #2A2B3C;
    color: #CDD6F4;
    border: 1px solid #313244;
    border-radius: 8px;
    min-width: 38px;
    min-height: 38px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #3B3D54;
    border: 1px solid #89B4FA;
}
QPushButton:checked {
    background-color: #89B4FA;
    color: #11111B;
    font-weight: bold;
    border: 1px solid #89B4FA;
}
/* Неактивные числа соседних месяцев */
QPushButton:disabled {
    background-color: #181825;
    color: #585B70;
    border: 1px solid #1E1E2E;
}

/* Кнопка "Добавить задачу" */
QPushButton#addButton {
    background-color: #A6E3A1;
    color: #11111B;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 8px 14px;
}
QPushButton#addButton:hover {
    background-color: #94E2D5;
}
QPushButton#addButton:pressed {
    background-color: #74C7EC;
}

/* Поле ввода задачи */
QLineEdit {
    background-color: #2A2B3C;
    color: #FFFFFF;
    border: 1px solid #45475A;
    border-radius: 8px;
    padding: 8px 12px;
    selection-background-color: #89B4FA;
    selection-color: #11111B;
}
QLineEdit:focus {
    border: 1px solid #89B4FA;
}

/* Список задач */
QListWidget {
    background-color: #181825;
    border: 1px solid #313244;
    border-radius: 10px;
    padding: 6px;
    outline: none;
}
QListWidget::item {
    background-color: #2A2B3C;
    color: #CDD6F4;
    border-radius: 6px;
    padding: 8px 10px;
    margin-bottom: 4px;
}
QListWidget::item:hover {
    background-color: #313244;
}
QListWidget::item:selected {
    background-color: #45475A;
    color: #FFFFFF;
}
"""

        # self.app = QApplication(sys.argv)
        # self.app.setStyleSheet(STYLE_QSS)

class Functions:

    def __init__(self):
        self.todayDay = datetime.date.today().day
        self.todayMonth = datetime.date.today().month
        self.todayYear = datetime.date.today().year
        self.root = QWidget()
        self.grid = QGridLayout()
        self.listWidget = QListWidget()
        self.lineEdit = QLineEdit()
        self.pushButton = QPushButton()
        self.pushButton.setObjectName("addButton") 
        self.leftButton = QPushButton("◀")
        self.leftButton.setObjectName("navButton")
        self.rightButton = QPushButton("▶")
        self.rightButton.setObjectName("navButton") 
        self.labelMonthAndYear = QLabel()
        self.labelMonthAndYear.setObjectName("monthLabel")
        self.buttonGroup = QButtonGroup(self.root)
        self.monthDict = {0: 31, 1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
        self.listMonths = ['Декабрь', 'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
        self.labelList = ['ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС']


    def createMonthLists(self):
        self.today = datetime.date(self.todayYear, self.todayMonth, self.todayDay).replace(day=1).weekday()
        self.startMonth = [i for i in range(self.monthDict.get((self.todayMonth - 1)) - self.today + 1, self.monthDict.get((self.todayMonth - 1)) + 1)]
        self.midMonth = [i for i in range(1, self.monthDict.get(self.todayMonth) + 1)]
        self.endMonth = [i for i in range(1, 43 -  len(self.startMonth) - len(self.midMonth))]

        self.buttonList = self.startMonth + self.midMonth + self.endMonth

    def changeMonths(self, i:int): 
        totalMonths = self.todayYear * 12 + (self.todayMonth - 1) + i
        self.todayYear = totalMonths // 12
        self.todayMonth = totalMonths % 12 + 1
        self.createMonthLists()
        self.createGridTable()
        
        return f'{self.listMonths[self.todayMonth % 12]}, {self.todayYear}'
        

    def createGridTable(self):
        for i in range(0, len(self.buttonList)):
            dateButton = QPushButton(str(self.buttonList[i]))
            dateButton.setCheckable(True)
            dateButton.clicked.connect(lambda: self.getInformationFromCsv(self.buttonGroup.checkedButton(), self.listWidget))
            self.buttonGroup.addButton(dateButton)
            if i < self.today or i >= len(self.startMonth) + len(self.midMonth):
                dateButton.setEnabled(False)
            self.grid.addWidget(dateButton, i // 7 + 2, i % 7)

        self.pushButton.setText('Добавить задачу')
        self.pushButton.clicked.connect(lambda: self.saveTextAndWriteIntoListWidget(self.lineEdit, self.buttonGroup.checkedButton()))
        self.pushButton.clicked.connect(lambda: self.getInformationFromCsv(self.buttonGroup.checkedButton(), self.listWidget))

    def creater(self):
        self.grid.addWidget(self.listWidget, 8, 0, 3, 7)
        self.grid.addWidget(self.lineEdit, 11, 0, 1, 5)
        self.grid.addWidget(self.pushButton, 11, 5, 1, 2)
        for k in range(0, len(self.labelList)): 
            labelDate = QLabel()
            labelDate.setObjectName("weekDayLabel")
            labelDate.setText(self.labelList[k])
            self.grid.addWidget(labelDate, 1, k)

        self.root.resize(400, 400)
        self.root.setLayout(self.grid)
        self.grid.addWidget(self.leftButton, 0, 0) 
        self.grid.addWidget(self.labelMonthAndYear, 0, 1, 1, 5) 
        self.grid.addWidget(self.rightButton, 0, 6)

        self.labelMonthAndYear.setText(self.changeMonths(0))
        
        self.leftButton.clicked.connect(lambda : self.labelMonthAndYear.setText(self.changeMonths(-1)))
        self.rightButton.clicked.connect(lambda : self.labelMonthAndYear.setText(self.changeMonths(1))) 

        self.root.show()

    def saveTextAndWriteIntoListWidget(self, inputText: QLineEdit,
                                       dateButton: QAbstractButton):
        text = inputText.text()
        if inputText.text() == "":
            return
        date = dateButton.text()
        df = pd.DataFrame({'Date' : [f'{date}.{self.todayMonth}.{self.todayYear}'], 'Text' : [text]})
        df.to_csv('dateText.csv', index=False, mode="a", sep=",", header=not os.path.isfile("dateText.csv"))
        inputText.clear()

    def getInformationFromCsv(self, date: QAbstractButton, 
                              listWidget: QListWidget):
        try:
            listWidget.clear()
            df = pd.read_csv('dateText.csv', index_col='Date')
            dateText = df.loc[f'{date.text()}.{self.todayMonth}.{self.todayYear}']
            allText = dateText['Text']
            if type(allText) == str:
                listWidget.addItem(allText)
            else:
                for item in allText:
                        listWidget.addItem(item)

        except Exception as e:
            print(e)
            listWidget.clear()


class Login(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Вход")
        self.resize(300, 180)

        self.regInput = QLineEdit()
        self.regInput.setPlaceholderText("Логин")

        self.passInput = QLineEdit()
        self.passInput.setPlaceholderText("Пароль")
        self.passInput.setEchoMode(QLineEdit.EchoMode.Password)

        self.loginButton = QPushButton("Войти")
        self.loginButton.setObjectName("addButton")
        self.loginButton.clicked.connect(self.open_calendar)

        layout = QVBoxLayout(self)
        layout.addWidget(self.regInput)
        layout.addWidget(self.passInput)
        layout.addWidget(self.loginButton)


    def open_calendar(self):
        self.calendar = Functions()
        self.calendar.creater()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE_QSS)  # Применяем стили ко всему приложению сразу (и к Login, и к Functions)

    window = Login()
    window.show()

    sys.exit(app.exec())



