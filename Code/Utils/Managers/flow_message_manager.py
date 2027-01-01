import logging
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QMainWindow
from Code.Utils.Managers.toast_manager import ToastManager
from Code.Utils.Patterns.singleton_meta import MetaSingleton


class _ToastSignalBridge(QObject):
	"""Мост для потокобезопасной передачи логов в GUI-поток."""
	message_received = pyqtSignal(str)


class FlowMessageManager(logging.Filter, metaclass=MetaSingleton):
	"""Перехватывает каждую запись и показывает предупреждения и ошибки всплывающими окнами."""
	_is_initialize: bool = False
	_manager = None
	_bridge = None

	LEVEL_MAP = {
		logging.WARNING: 'warning',
		logging.ERROR: 'error',
		logging.CRITICAL: 'critical',
	}

	def initialize(self, window: QMainWindow):
		self._is_initialize = True
		self._manager = ToastManager(window)
		self._bridge = _ToastSignalBridge()
		self._bridge.message_received.connect(self._manager._safe_show)

	def filter(self, record: logging.LogRecord) -> bool:
		if self._is_initialize:
			level = self.LEVEL_MAP.get(record.levelno)
			if level:
				self._bridge.message_received.emit(level)
		return True