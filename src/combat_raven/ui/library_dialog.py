from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QHBoxLayout,
)
from combat_raven.models.participant_template import ParticipantTemplate


class LibraryDialog(QDialog):
    """
    Dialog for selecting a participant template from the library.
    """

    def __init__(self, templates: list[ParticipantTemplate], parent=None) -> None:
        super().__init__(parent)

        self.templates = templates

        self.setWindowTitle("FROM LIBRARY")

        layout = QVBoxLayout(self)

        self.template_list = QListWidget()
        for template in self.templates:
            item = QListWidgetItem(template.name)
            self.template_list.addItem(item)

        self.select_button = QPushButton("SELECT")
        self.cancel_button = QPushButton("CANCEL")

        self.select_button.clicked.connect(self._select)
        self.cancel_button.clicked.connect(self.reject)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.select_button)
        button_layout.addWidget(self.cancel_button)

        layout.addWidget(self.template_list)
        layout.addLayout(button_layout)

    def _select(self):
        selected_items = self.template_list.selectedItems()
        if selected_items:
            selected_name = selected_items[0].text()
            for template in self.templates:
                if template.name == selected_name:
                    self.selected_template = template
                    break
            else:
                self.selected_template = None
            self.accept()