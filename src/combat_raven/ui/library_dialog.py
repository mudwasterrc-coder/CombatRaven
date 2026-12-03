from PySide6.QtWidgets import (
    QDialog,
    QSpinBox,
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

    def __init__(self, templates: list[ParticipantTemplate], d20=None, parent=None) -> None:
        super().__init__(parent)

        self.d20 = d20 

        self.templates = templates

        self.setWindowTitle("FROM LIBRARY")

        layout = QVBoxLayout(self)

        self.template_list = QListWidget()
        for template in self.templates:
            item = QListWidgetItem(template.name)
            self.template_list.addItem(item)
        self.template_list.currentRowChanged.connect(self._propose_initiative)

        self.roll_button = QPushButton("ROLL")
        self.roll_button.clicked.connect(lambda: self._propose_initiative(self.template_list.currentRow()))
        
        self.add_button = QPushButton("ADD")
        self.add_button.clicked.connect(self.accept)

        self.cancel_button = QPushButton("CANCEL")

        self.cancel_button.clicked.connect(self.reject)

        self.initiative_input = QSpinBox()
        self.initiative_input.setRange(-10, 50)

        self.count_input = QSpinBox()
        self.count_input.setRange(1, 20)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.cancel_button)

        button_layout.addWidget(self.initiative_input)

        layout.addWidget(self.template_list)
        layout.addLayout(button_layout)


    def _propose_initiative(self, row: int) -> None:
        if row < 0:
            return

        template = self.templates[row]
        self.initiative_input.setValue(template.roll_initiative(self.d20))

    def selected_template(self) -> ParticipantTemplate | None:
        """
        Returns the currently selected template, or None if no template is selected.
        """
        row = self.template_list.currentRow()
        if row < 0:
            return None
        return self.templates[row]