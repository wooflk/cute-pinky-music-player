import sys
from PyQt5.QtCore import Qt, QSize, QUrl
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QTabWidget, QSlider, QTextEdit, QFileDialog
)
from PyQt5.QtGui import QIcon, QPixmap, QKeySequence
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtWidgets import QShortcut
from PyQt5.QtWidgets import QGraphicsDropShadowEffect


class UiMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("woof's music player")
        self.setGeometry(200, 200, 400, 600)

        #stylesheets
        self.setStyleSheet("""
            QWidget { background-color: #f6e7f2; color: #4a3b47; font-size: 13px; }
            QTabWidget::pane { border: 1px solid #f0cbe0; border-radius: 12px; background: #fdf6fb; }
            QTabBar::tab { background: #f7cfe6; color: #4a3b47; padding: 8px 14px; border-radius: 12px; margin: 4px; }
            QTabBar::tab:selected { background: #ef9fc8; color: white; }
            QLabel#title { color: #4a3b47; font-weight: 600; font-size: 16px; }
            QLabel#subtitle { color: #8a6b80; font-size: 12px; }
            QPushButton { background: #f7cfe6; border: 1px solid #f0cbe0; border-radius: 12px; padding: 8px 12px; }
            QPushButton:hover { background: #f3bedc; }
            QPushButton:pressed { background: #eda8cf; }
            QPushButton#circle { background: #ffffff; border: 2px solid #ef9fc8; border-radius: 22px; padding: 10px; }
            QPushButton#circle:hover { background: #ffe9f4; }
            QSlider::groove:horizontal { height: 6px; background: #f0cbe0; border-radius: 3px; }
            QSlider::handle:horizontal { background: #ef9fc8; border: 2px solid #ffffff; width: 16px; height: 16px; margin: -6px 0; border-radius: 10px; }
            QSlider::sub-page:horizontal { background: #ef9fc8; border-radius: 3px; }
            QTextEdit { background: #fff7fb; border: 1px solid #f0cbe0; border-radius: 12px; padding: 8px; }
            #card { background: #fdf6fb; border: 1px solid #f0cbe0; border-radius: 16px; }
        """)

        self.player = QMediaPlayer()

        central = QWidget(self)
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("")
        main_layout.addWidget(self.tabs)

        # file tab
        files_tab = QWidget()
        files_layout = QVBoxLayout(files_tab)
        self.open_btn = QPushButton("open music file")
        self.open_btn.setStyleSheet("")
        self.open_btn.clicked.connect(self.open_file)
        files_layout.addWidget(self.open_btn)
        self.tabs.addTab(files_tab, "files")

        # player tab
        player_tab = QWidget()
        player_layout = QVBoxLayout(player_tab)

        card = QWidget()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 12, 12, 12)

        card_shadow = QGraphicsDropShadowEffect()
        card_shadow.setBlurRadius(24)
        card_shadow.setOffset(0, 6)
        card_shadow.setColor(Qt.gray)
        card.setGraphicsEffect(card_shadow)

        self.album_photo = QLabel()
        self.album_photo.setAlignment(Qt.AlignCenter)
        self.album_photo.setFixedSize(250, 250)
        self.album_photo.setStyleSheet("background: #f3d7ea; border-radius: 14px;")
        
        pixmap = QPixmap("icons/kitty.png")
        
        if not pixmap.isNull():
            self.album_photo.setPixmap(pixmap.scaled(250, 250, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            pixmap = QPixmap(250, 250)
            pixmap.fill(Qt.magenta)
            self.album_photo.setPixmap(pixmap)
        
        card_layout.addWidget(self.album_photo, alignment=Qt.AlignCenter)

        #track name & artist
        self.music_name = QLabel("title")
        self.music_name.setObjectName("title")
        self.music_name.setAlignment(Qt.AlignCenter)
        player_layout.addWidget(self.music_name)

        self.artist_name = QLabel("subtitle")
        self.artist_name.setObjectName("subtitle")
        self.artist_name.setAlignment(Qt.AlignCenter)
        player_layout.addWidget(self.artist_name)

        player_layout.addWidget(card)

        #time
        slider_layout = QHBoxLayout()
        self.current_time = QLabel("00:00")
        slider_layout.addWidget(self.current_time)

        self.slider = QSlider(Qt.Horizontal)
        slider_layout.addWidget(self.slider, stretch=1)

        self.total_time = QLabel("00:00")
        slider_layout.addWidget(self.total_time)

        player_layout.addLayout(slider_layout)

        #btns
        btn_layout = QHBoxLayout()
        self.backward = QPushButton()
        self.backward.setIcon(QIcon("icons/back.png"))
        self.backward.setIconSize(QSize(28, 28))

        self.pause = QPushButton()
        self.pause.setObjectName("circle")
        self.pause.setIcon(QIcon("icons/play.png"))
        self.pause.setIconSize(QSize(28, 28))
        
        self.pause.clicked.connect(self.toggle_play)

        circle_shadow = QGraphicsDropShadowEffect()
        circle_shadow.setBlurRadius(20)
        circle_shadow.setOffset(0, 4)
        circle_shadow.setColor(Qt.lightGray)
        self.pause.setGraphicsEffect(circle_shadow)

        self.forward = QPushButton()
        self.forward.setIcon(QIcon("icons/next.png"))
        self.forward.setIconSize(QSize(28, 28))

        btn_layout.addWidget(self.backward)
        btn_layout.addWidget(self.pause)
        btn_layout.addWidget(self.forward)

        player_layout.addLayout(btn_layout)

        # volume
        volume_layout = QHBoxLayout()
        vol_label = QLabel("volume")
        volume_layout.addWidget(vol_label)
        self.volume = QSlider(Qt.Horizontal)
        self.volume.setRange(0, 100)
        self.volume.setValue(70)
        self.player.setVolume(70)
        self.volume.valueChanged.connect(self.player.setVolume)
        volume_layout.addWidget(self.volume)
        player_layout.addLayout(volume_layout)

        self.player.positionChanged.connect(self.update_slider)
        self.player.durationChanged.connect(self.set_slider_range)
        self.slider.sliderMoved.connect(self.set_position)

        self.tabs.addTab(player_tab, "player")

        # abt programm
        about_tab = QWidget()
        about_layout = QVBoxLayout(about_tab)
        about_text = QTextEdit()
        about_text.setReadOnly(True)
        about_text.setText("poo")
        about_layout.addWidget(about_text)
        self.tabs.addTab(about_tab, "abt prgrmm")


    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Music File", "", "Music Files (*.mp3 *.wav)")
        if path:
            self.player.setMedia(QMediaContent(QUrl.fromLocalFile(path)))
            self.music_name.setText(path.split("/")[-1])
            self.slider.setValue(0)
            self.player.play()
            self.pause.setIcon(QIcon("icons/pause.png"))

    def toggle_play(self):
        if self.player.state() == QMediaPlayer.PlayingState:
            self.player.pause()
            self.pause.setIcon(QIcon("icons/play.png"))
        else:
            self.player.play()
            self.pause.setIcon(QIcon("icons/pause.png"))

    # обновление ползунка и времени
    def update_slider(self, position):
        self.slider.setValue(position)
        self.current_time.setText(self.format_ms(position))

    def set_slider_range(self, duration):
        self.slider.setRange(0, duration)
        self.total_time.setText(self.format_ms(duration))

    def set_position(self, position):
        self.player.setPosition(position)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = UiMainWindow()
    win.show()
    sys.exit(app.exec_())


