import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QLineEdit, QTextEdit, QPushButton, QMessageBox, QLabel
)


class Notes(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Менеджер Заметок")
        self.setGeometry(100, 100, 700, 500)

        self.current_note_id = None

        self.init_ui()
        self.create_table()
        self.load_notes()

    def connect_db(self):
        return sqlite3.connect("notes.db")

    def create_table(self):
        with self.connect_db() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def init_ui(self):
        main_layout = QHBoxLayout()

        left_layout = QVBoxLayout()
        self.note_list = QListWidget()
        self.note_list.itemClicked.connect(self.load_note)
        left_layout.addWidget(QLabel("Список заметок"))
        left_layout.addWidget(self.note_list)

        right_layout = QVBoxLayout()
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Заголовок")

        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText("Содержание")

        self.add_button = QPushButton("Добавить ")
        self.add_button.clicked.connect(self.add_note)

        self.save_edit_button = QPushButton("Сохранить/редактировать ")
        self.save_edit_button.clicked.connect(self.save_edit_note)

        self.delete_button = QPushButton("Удалить ")
        self.delete_button.clicked.connect(self.delete_note)

        right_layout.addWidget(QLabel("Заголовок: "))
        right_layout.addWidget(self.title_input)
        right_layout.addWidget(QLabel("Содержание: "))
        right_layout.addWidget(self.content_input)
        right_layout.addWidget(self.add_button)
        right_layout.addWidget(self.save_edit_button)
        right_layout.addWidget(self.delete_button)

        main_layout.addLayout(left_layout, 2)
        main_layout.addLayout(right_layout, 3)
        self.setLayout(main_layout)

    def load_notes(self):
        self.note_list.clear()
        with self.connect_db() as conn:
            cursor = conn.execute("SELECT id, title FROM notes ORDER BY created_at DESC")
            for note_id, title in cursor.fetchall():
                self.note_list.addItem(f"{note_id}: {title}")

    def load_note(self):
        item = self.note_list.currentItem()
        if not item:
            return

        note_id = int(item.text().split(":")[0])
        with self.connect_db() as conn:
            cursor = conn.execute("SELECT title, content FROM notes WHERE id = ?", (note_id,))
            note = cursor.fetchone()

        if note:
            self.title_input.setText(note[0])
            self.content_input.setPlainText(note[1])
            self.current_note_id = note_id

    def add_note(self):
        title = self.title_input.text().strip()
        content = self.content_input.toPlainText().strip()

        if not title:
            QMessageBox.warning(self, "Ошибка", "Заголовок не может быть пустым")
            return

        with self.connect_db() as conn:
            conn.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (title, content))

        self.clear_inputs()
        self.load_notes()

    def save_edit_note(self):
        if self.current_note_id is None:
            QMessageBox.information(self, "Не выбрана заметка", "Выберите заметку")
            return

        title = self.title_input.text().strip()
        content = self.content_input.toPlainText().strip()

        if not title:
            QMessageBox.warning(self, "Ошибка", "Заголовок не может быть пустым")
            return

        with self.connect_db() as conn:
            conn.execute(
                "UPDATE notes SET title = ?, content = ? WHERE id = ?",
                (title, content, self.current_note_id))

        self.clear_inputs()
        self.load_notes()

    def delete_note(self):
        if self.current_note_id is None:
            QMessageBox.information(self, "Не выбрана заметка", "Выберите заметку")
            return

        with self.connect_db() as conn:
            conn.execute("DELETE FROM notes WHERE id = ?", (self.current_note_id,))

        self.clear_inputs()
        self.load_notes()

    def clear_inputs(self):
        self.title_input.clear()
        self.content_input.clear()
        self.current_note_id = None


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Notes()
    window.show()
    sys.exit(app.exec())
