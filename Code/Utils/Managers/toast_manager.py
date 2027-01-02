from PyQt6.QtCore import QObject
from Code.Utils.Constants.coordinate import Coordinate
from Code.UI.Component.CommonWidget.toast import Toast


class ToastManager(QObject):
	"""Управляет стопкой всплывающих уведомлений в правом нижнем углу."""

	def __init__(self, window):
		super().__init__()
		self._coordinate = Coordinate()
		self._window = window
		self._toasts = []

	def show(self, level: str):
		"""Создаёт тост и ставит его в конец стопки."""
		toast = Toast(self._window, self, level)
		self._toasts.append(toast)
		self._relayout()

	def on_toast_closed(self, toast: Toast):
		"""Убирает закрытый тост и пересобирает стопку."""
		if toast in self._toasts:
			self._toasts.remove(toast)
			self._relayout()

	def _relayout(self):
		"""Раскладывает тосты стопкой от правого нижнего угла вверх."""
		y = self._window.height() - self._coordinate.toast_height_margin
		for toast in reversed(self._toasts):
			y -= toast.height()
			toast.set_position(
				self._window.width() - toast.width() - self._coordinate.toast_width_margin,
				y,
			)
			y -= self._coordinate.toast_offset

	def _safe_show(self, level: str):
		"""Слот для сигнала: защищает от рекурсии логирования."""
		try:
			self.show(level)
		except Exception:
			pass