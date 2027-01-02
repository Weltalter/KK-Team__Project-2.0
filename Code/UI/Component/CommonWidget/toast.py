from PyQt6.QtCore import QTimer
from Code.Utils.Constants.coordinate import Coordinate
from Code.Utils.Constants.message import Message
from Code.Utils.Constants.theme import Clr
from Code.Utils.Constants.setting import Setting
from Code.UI.Component.CommonWidget.text_button import TextButton


class Toast(TextButton):
	"""Всплывающее уведомление с цветной рамкой. Закрывается по таймеру или клику."""

	def __init__(self, parent, manager, level: str):
		self._coordinate = Coordinate()
		self._message = Message()
		self._setting = Setting()
		self._manager = manager

		match level:
			case 'warning':
				bg_color, label, lifetime = Clr.toast_warning, self._message.toast_warning, self._setting.toast_warning_timeout
			case 'error':
				bg_color, label, lifetime = Clr.toast_error, self._message.toast_error, self._setting.toast_error_timeout
			case 'critical':
				bg_color, label, lifetime = Clr.toast_critical, self._message.toast_critical, self._setting.toast_critical_timeout

		super().__init__(width=self._coordinate.toast_width, height=self._coordinate.toast_height,
		                 radius=self._coordinate.toast_radius, border_flag=True,
						 font_size=self._coordinate.toast_font_size, parent=parent)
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