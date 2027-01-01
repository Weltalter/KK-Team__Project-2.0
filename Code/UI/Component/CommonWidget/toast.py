from PyQt6.QtCore import Qt, QTimer
from Code.UI.Component.CommonWidget.text_button import TextButton


class Toast(TextButton):
	"""Всплывающее уведомление с цветной рамкой. Закрывается по таймеру или клику."""

	STYLES = {
		'warning':  ("#CCF9A825", 'warning', 3000),
		'error':    ('#CCE53935', 'error', 4000),
		'critical': ("#CC931313", 'critical', 8000),
	}

	WIDTH, HEIGHT = 120, 40

	def __init__(self, parent, manager, level: str):
		self._manager = manager
		bg_color, label, lifetime = self.STYLES.get(level, self.STYLES['error'])

		super().__init__(width=self.WIDTH, height=self.HEIGHT, radius=6, border_flag=True, font_size=14, parent=parent)
		self.set_text(label)
		self.set_color(bg_color)

		self.clicked.connect(self._close)

		self._hide_timer = QTimer(self)
		self._hide_timer.setSingleShot(True)
		self._hide_timer.timeout.connect(self._close)
		self._hide_timer.start(lifetime)

	def set_position(self, x: int, y: int):
		"""Задаёт позицию тоста и поднимает его над остальными."""
		self.move(x, y)
		self.raise_()
		self.show()

	def _close(self):
		"""Единая точка закрытия: и по таймеру, и по клику."""
		self._hide_timer.stop()
		self.hide()
		self.deleteLater()
		self._manager.on_toast_closed(self)