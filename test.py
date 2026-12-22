from PyQt6.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout

class MyWindow(QWidget): # <-- НАСЛЕДУЕМСЯ от QWidget
    def __init__(self):
        super().__init__() # <-- Обязательно вызываем конструктор родителя
        
        # Теперь мы можем обращаться к методам QWidget через self
        self.setWindowTitle("Я сам являюсь окном")
        self.resize(300, 200)
        
        self.layout = QVBoxLayout(self)
        self.btn = QPushButton("Нажми меня")
        self.layout.addWidget(self.btn)

if __name__ == "__main__":
    app = QApplication([])
    window = MyWindow() # Создаем экземпляр нашего класса
    window.show()
    app.exec()