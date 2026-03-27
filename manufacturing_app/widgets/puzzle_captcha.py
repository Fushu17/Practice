
from PyQt5.QtWidgets import QWidget, QGridLayout, QPushButton, QLabel, QVBoxLayout
from PyQt5.QtCore import Qt, QSize, QTimer
from PyQt5.QtGui import QPixmap, QFont, QIcon
import random


class PuzzlePiece(QPushButton):


    def __init__(self, piece_id, pixmap, parent=None):
        super().__init__(parent)
        self.piece_id = piece_id
        self.original_pixmap = pixmap
        self.is_selected = False
        self.selected_order = None


        self.setFixedSize(120, 120)
        self.setIcon(QIcon(pixmap))
        self.setIconSize(QSize(120, 120))
        self.setStyleSheet("""
            QPushButton {
                border: 3px solid #cccccc;
                border-radius: 8px;
                background-color: white;
            }
            QPushButton:hover {
                border: 3px solid #4CAF50;
                background-color: #f0f8f0;
            }
        """)

    def select(self, order):

        self.is_selected = True
        self.selected_order = order

        colors = ['#4CAF50', '#2196F3', '#FF9800', '#F44336']
        color = colors[order - 1] if order <= len(colors) else '#4CAF50'

        self.setStyleSheet(f"""
            QPushButton {{
                border: 3px solid {color};
                border-radius: 8px;
                background-color: #e8f5e9;
            }}
            QPushButton:hover {{
                border: 3px solid {color};
                background-color: #c8e6c9;
            }}
        """)

        self.setText(str(order))
        self.setFont(QFont("Arial", 20, QFont.Bold))

    def deselect(self):

        self.is_selected = False
        self.selected_order = None
        self.setText("")
        self.setStyleSheet("""
            QPushButton {
                border: 3px solid #cccccc;
                border-radius: 8px;
                background-color: white;
            }
            QPushButton:hover {
                border: 3px solid #4CAF50;
                background-color: #f0f8f0;
            }
        """)

    def reset(self):

        self.deselect()

    def flash_red(self):

        original_style = self.styleSheet()
        self.setStyleSheet("""
            QPushButton {
                border: 3px solid #f44336;
                border-radius: 8px;
                background-color: #ffebee;
            }
        """)
        QTimer.singleShot(300, lambda: self.setStyleSheet(original_style))


class PuzzleCaptcha(QWidget):


    def __init__(self, pieces_paths):
        super().__init__()
        self.pieces_paths = pieces_paths
        self.pieces = []
        self.current_order = []
        self.correct_order = [1, 2, 3, 4]
        self.init_ui()
        self.shuffle_pieces()

    def init_ui(self):

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)


        instruction = QLabel(
            "🔐 Подтверждение: нажмите на фрагменты в правильном порядке\n"
            "Правильный порядок: 1 → 2 → 3 → 4 (слева направо, сверху вниз)"
        )
        instruction.setAlignment(Qt.AlignCenter)
        instruction.setWordWrap(True)
        instruction.setStyleSheet("""
            QLabel {
                background-color: #e3f2fd;
                border-radius: 5px;
                padding: 8px;
                font-size: 11px;
                color: #1976d2;
            }
        """)
        main_layout.addWidget(instruction)

        main_layout.addSpacing(10)


        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)


        for piece_id in range(1, 5):
            pixmap = QPixmap(self.pieces_paths[piece_id])
            if pixmap.isNull():
                print(f"Предупреждение: не удалось загрузить изображение {self.pieces_paths[piece_id]}")
                pixmap = QPixmap(120, 120)
                pixmap.fill(Qt.gray)

            pixmap = pixmap.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            piece = PuzzlePiece(piece_id, pixmap)
            piece.clicked.connect(lambda checked, p=piece: self.on_piece_clicked(p))
            self.pieces.append(piece)

        main_layout.addLayout(self.grid_layout)

        main_layout.addSpacing(10)


        self.order_label = QLabel("Выбранный порядок: [ ? ] → [ ? ] → [ ? ] → [ ? ]")
        self.order_label.setAlignment(Qt.AlignCenter)
        self.order_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                font-weight: bold;
                padding: 6px;
                background-color: #f5f5f5;
                border-radius: 5px;
            }
        """)
        main_layout.addWidget(self.order_label)

        main_layout.addSpacing(5)


        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(5)

        reset_button = QPushButton("🔄 Перемешать фрагменты")
        reset_button.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                color: white;
                border-radius: 5px;
                padding: 6px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f57c00;
            }
        """)
        reset_button.clicked.connect(self.reset)
        buttons_layout.addWidget(reset_button)

        clear_button = QPushButton("🗑️ Очистить выбор")
        clear_button.setStyleSheet("""
            QPushButton {
                background-color: #9e9e9e;
                color: white;
                border-radius: 5px;
                padding: 6px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        clear_button.clicked.connect(self.clear_selection)
        buttons_layout.addWidget(clear_button)

        main_layout.addLayout(buttons_layout)

        self.setLayout(main_layout)

    def shuffle_pieces(self):

        for i in reversed(range(self.grid_layout.count())):
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                self.grid_layout.removeWidget(widget)

        shuffled = self.pieces.copy()
        random.shuffle(shuffled)

        positions = [(0, 0), (0, 1), (1, 0), (1, 1)]
        for i, piece in enumerate(shuffled):
            row, col = positions[i]
            self.grid_layout.addWidget(piece, row, col)

        self.clear_selection()

    def on_piece_clicked(self, piece: PuzzlePiece):

        if piece.is_selected:
            return

        expected_next = len(self.current_order) + 1

        if piece.piece_id == expected_next:
            piece.select(expected_next)
            self.current_order.append(piece.piece_id)
            self.update_order_display()
        else:
            piece.flash_red()

    def update_order_display(self):

        order_display = []
        for i in range(1, 5):
            if i <= len(self.current_order):
                order_display.append(str(self.current_order[i-1]))
            else:
                order_display.append("?")

        self.order_label.setText(f"Выбранный порядок: [{' → '.join(order_display)}]")

        if len(self.current_order) == 4:
            if self.current_order == self.correct_order:
                self.order_label.setStyleSheet("""
                    QLabel {
                        font-size: 12px;
                        font-weight: bold;
                        padding: 6px;
                        background-color: #c8e6c9;
                        border-radius: 5px;
                        color: #2e7d32;
                    }
                """)
            else:
                self.order_label.setStyleSheet("""
                    QLabel {
                        font-size: 12px;
                        font-weight: bold;
                        padding: 6px;
                        background-color: #ffcdd2;
                        border-radius: 5px;
                        color: #c62828;
                    }
                """)

    def clear_selection(self):

        for piece in self.pieces:
            piece.reset()
        self.current_order = []
        self.order_label.setText("Выбранный порядок: [ ? ] → [ ? ] → [ ? ] → [ ? ]")
        self.order_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                font-weight: bold;
                padding: 6px;
                background-color: #f5f5f5;
                border-radius: 5px;
            }
        """)

    def check_solution(self) -> bool:

        return self.current_order == self.correct_order

    def reset(self):

        self.shuffle_pieces()
        self.clear_selection()