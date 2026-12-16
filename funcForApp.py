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


class Functions:

    def __init__(self):
        self.todayDay = datetime.date.today().day
        self.todayMonth = datetime.date.today().month
        self.todayYear = datetime.date.today().year
        self.today = datetime.date(self.todayYear, self.todayMonth, self.todayDay).replace(day=1).weekday()

        self.app = QApplication(sys.argv)
        self.root = QWidget()
        self.grid = QGridLayout()
        self.listWidget = QListWidget()
        self.lineEdit = QLineEdit()
        self.pushButton = QPushButton()
        self.leftButton = QPushButton()
        self.rightButton = QPushButton()
        self.labelMonthAndYear = QLabel()

        self.leftButton.setObjectName("leftButton")
        self.rightButton.setObjectName("rightButton")
        self.pushButton.setObjectName("pushButton")

        self.buttonGroup = QButtonGroup(self.root)
        self.monthDict = {0: 31, 1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
        self.listMonths = ['Декабрь', 'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
        self.labelList = ['ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС']


    def changeMonths(self, i:int):
        self.todayMonth += i
        return self.todayMonth %12

    def createMonthLists(self):
        startMonth = [i for i in range(self.monthDict.get((self.todayMonth - 1)) - self.today + 1, self.monthDict.get((self.todayMonth - 1)) + 1)]
        midMonth = [i for i in range(1, self.monthDict.get(self.todayMonth) + 1)]
        endMonth = [i for i in range(1, 43 -  len(startMonth) - len(midMonth))]
        print(self.todayMonth)

        buttonList = startMonth + midMonth + endMonth
        return buttonList, startMonth, midMonth
        

    def createGridTable(self, buttonList, startMonth, midMonth):
        for i in range(0, len(buttonList)):
            dateButton = QPushButton(str(buttonList[i]))
            dateButton.setCheckable(True)
            dateButton.clicked.connect(lambda: func.getInformationFromCsv(self.buttonGroup.checkedButton(), self.listWidget))
            self.buttonGroup.addButton(dateButton)
            if i < self.today or i >= len(startMonth) + len(midMonth):
                dateButton.setEnabled(False)
            self.grid.addWidget(dateButton, i // 7 + 2, i % 7)

        self.pushButton.setText('Добавить задачу')
        self.pushButton.clicked.connect(lambda: func.saveTextAndWriteIntoListWidget(self.lineEdit, self.buttonGroup.checkedButton()))
        self.pushButton.clicked.connect(lambda: func.getInformationFromCsv(self.buttonGroup.checkedButton(), self.listWidget))

        

    def creater(self):
        self.labelMonthAndYear.setText(str(func.changeMonths(0)))
        
        self.leftButton.clicked.connect(lambda : self.labelMonthAndYear.setText(str(func.changeMonths(-1))))
        self.rightButton.clicked.connect(lambda : self.labelMonthAndYear.setText(str(func.changeMonths(1))))


        self.grid.addWidget(self.listWidget, 8, 0, 3, 7)
        self.grid.addWidget(self.lineEdit, 11, 0, 1, 5)
        self.grid.addWidget(self.pushButton, 11, 5, 1, 2)
        for k in range(0, len(self.labelList)): 
            labelDate = QLabel()
            labelDate.setText(self.labelList[k])
            self.grid.addWidget(labelDate, 1, k)

        self.root.resize(400, 400)
        self.root.setLayout(self.grid)
        self.grid.addWidget(self.leftButton, 0, 0) 
        self.grid.addWidget(self.labelMonthAndYear, 0, 3) 
        self.grid.addWidget(self.rightButton, 0, 6)

        self.root.show()

        sys.exit(self.app.exec())        


    def saveTextAndWriteIntoListWidget(self, inputText: QLineEdit,
                                       dateButton: QAbstractButton):
        if inputText.text() == "":
            return
        text = inputText.text()
        date = dateButton.text()
        df = pd.DataFrame({'Date' : [date], 'Text' : [text]})
        df.to_csv('dateText.csv', index=False, mode="a", sep=",", header=not os.path.isfile("dateText.csv"))
        inputText.clear()

    def getInformationFromCsv(self, date: QAbstractButton, 
                              listWidget: QListWidget):
        try:
            listWidget.clear()
            df = pd.read_csv('dateText.csv', index_col='Date')
            dateText = df.loc[int(date.text())]
            allText = dateText['Text']
            if type(allText) == str:
                listWidget.addItem(allText)
            else:
                for item in allText:
                        listWidget.addItem(item)

        except Exception as e:
            print(e)
            listWidget.clear()


func = Functions()

group, start, mid = func.createMonthLists()
creater = func.createGridTable(group, start, mid)



func.creater()



