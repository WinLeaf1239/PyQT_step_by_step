import sys
from pathlib import Path
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QSlider, QLabel, QFileDialog, QListWidget)


def fmt(ms: int) -> str:
    s = ms // 1000
    return f"{s // 60:02d}:{s % 60:02d}"


class PlayerWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Аудиоплеер")
        self.resize(450, 200)

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.audio.setVolume(0.7)

        self.tracks: list[QUrl] = []
        self.current_index = -1

        root = QVBoxLayout(self)
        
        self.info_label = QLabel("Нет треков")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.info_label)

        self.seek = QSlider(Qt.Orientation.Horizontal)
        root.addWidget(self.seek)

        controls = QHBoxLayout()
        self.play_btn = QPushButton("▶")
        stop_btn = QPushButton("⏹")
        
        controls.addWidget(self.play_btn)
        controls.addWidget(stop_btn)
        root.addLayout(controls)

        self.play_btn.clicked.connect(self.toggle_play)
        stop_btn.clicked.connect(self.player.stop)
        
        self.player.positionChanged.connect(self.on_position_changed)
        self.player.durationChanged.connect(lambda d: self.seek.setRange(0, max(0, d)))
        self.seek.sliderMoved.connect(self.player.setPosition)
        
        self.player.mediaStatusChanged.connect(self.on_media_status)
        
        #момент связи: Здесь создается второе окно. В его конструктор передается self (текущий экземпляр PlayerWindow). Это ссылка на объект, а не его копия. Второе окно получает прямой доступ ко всем публичным методам и данным первого окна.
        self.playlist_window = PlaylistWindow(player_ref=self)
        self.playlist_window.show()

    def add_files_to_playlist(self, file_paths: list[str]):
        for path in file_paths:
            self.tracks.append(QUrl.fromLocalFile(path))
            self.playlist_window.add_item_to_list(Path(path).name)
        
        if self.current_index == -1 and self.tracks:
            self.play_index(0)

    def play_index(self, index: int):
        if not self.tracks:
            return
        
        self.current_index = index % len(self.tracks)
        
        url = self.tracks[self.current_index]
        self.player.setSource(url)
        self.player.play()
        
        track_name = self.playlist_window.get_item_text(self.current_index)
        self.info_label.setText(f"Играет: {track_name}")
        self.playlist_window.highlight_row(self.current_index)

    def play_next(self):
        self.play_index(self.current_index + 1)

    def play_prev(self):
        self.play_index(self.current_index - 1)

    def toggle_play(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
            self.play_btn.setText("▶")
        else:
            self.player.play()
            self.play_btn.setText("⏸")

    def on_position_changed(self, pos):
        self.seek.blockSignals(True)
        self.seek.setValue(pos)
        self.seek.blockSignals(False)
        self.info_label.setText(f"{fmt(pos)} / {fmt(self.player.duration())}")

    def on_media_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.play_next()


class PlaylistWindow(QWidget):
    def __init__(self, player_ref: PlayerWindow):
        super().__init__()
        self.setWindowTitle("Список треков")
        self.resize(300, 400)

        self.player = player_ref

        root = QVBoxLayout(self)

        self.list_widget = QListWidget()
        root.addWidget(self.list_widget, 1)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Добавить файлы…")
        prev_btn = QPushButton("⏮")
        next_btn = QPushButton("⏭")

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(prev_btn)
        btn_layout.addWidget(next_btn)
        root.addLayout(btn_layout)

        add_btn.clicked.connect(self.on_add_clicked)
        prev_btn.clicked.connect(self.player.play_prev)
        next_btn.clicked.connect(self.player.play_next)
        
        self.list_widget.itemDoubleClicked.connect(self.on_item_double_clicked)

    def on_add_clicked(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Выберите аудиофайлы", "", 
            "Аудио (*.mp3 *.wav *.ogg *.flac *.m4a);;Все файлы (*)"
        )
        if paths:
            self.player.add_files_to_playlist(paths)

    def on_item_double_clicked(self, item):
        row = self.list_widget.row(item)
        self.player.play_index(row)

    def add_item_to_list(self, filename: str):
        self.list_widget.addItem(filename)

    def get_item_text(self, index: int) -> str:
        return self.list_widget.item(index).text()

    def highlight_row(self, index: int):
        self.list_widget.setCurrentRow(index)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_player = PlayerWindow()
    main_player.show()
    sys.exit(app.exec())