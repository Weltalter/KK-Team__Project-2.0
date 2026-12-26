from PyQt6.QtGui import QPainter, QPen, QColor, QPainterPath
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtWidgets import QPushButton
from Code.Utils.Scripts.math_scripts import MathScripts
from Code.Utils.Constants.theme import Clr, Fnt
from Code.Utils.Constants.coordinate import Coordinate
from Code.Utils.Constants.setting import Setting


class TextButton(QPushButton):
	"""Элемент UI. Кнопка с текстом."""
	def __init__(self, width: int = 20, height: int = 20, radius: int = 0, border_flag: bool = False, font_size: int = 14, parent=None):
		"""Инициализирует кнопку с текстом.

		Args:
			width: Ширина кнопки.
			height: Высота кнопки.
			radius: Радиус скругления кнопки.
			border_flag: Флаг наличия границы кнопки.
			font_size: Размер шрифта.
			parent: Родительский элемент кнопки.
		"""
		super().__init__(parent=parent)
		self.setFixedSize(width, height)
		self.radius = radius
		self._border_flag = border_flag

		self._setting = Setting()
		self._coordinate = Coordinate()

		self.setFont(Fnt.shantell_sans(font_size))

		self._current_color = None
		self._base_color = None
		self._hover_color = None
		self._pressed_color = None

	def set_text(self, text: str = ''):
		"""Назначает кнопке текст.

		Args:
			text: Новый текст кнопки.
		"""
		self.setText(text)
		self._update_style()

	def set_color(self, color: str = '#000000'):
		"""Назначает кнопке фоновый цвет.

		Args:
			text: Новый фоновый цвет кнопки.
		"""
		self._current_color = color
		self._base_color = color
		self._hover_color = MathScripts.adjust_brightness(self._base_color, self._setting.hover_color_brightness)
		self._pressed_color = MathScripts.adjust_brightness(self._base_color, self._setting.pressed_color_brightness)
		self._update_style()

	def _update_style(self):
		"""Обновляет внутренний стиль кнопки."""
		self.setStyleSheet(f"""
			QPushButton {{
				background-color: transparent;
				color: {Clr.font()};
				border: none;
				padding: {self._coordinate.button_margin}px;
			}}
		""")

	def paintEvent(self, event):
		painter = QPainter(self)
		painter.setRenderHint(QPainter.RenderHint.Antialiasing)

		rect = QRectF(1, 1, float(self.width()) - 2, float(self.height()) - 2)
		path = QPainterPath()
		path.addRoundedRect(rect, self.radius, self.radius)

		if self._current_color:
			painter.fillPath(path, QColor(self._current_color))

		painter.end()

		super().paintEvent(event)

		painter = QPainter(self)
		painter.setRenderHint(QPainter.RenderHint.Antialiasing)

		if self._border_flag:
			pen = QPen(QColor(Clr.main_brd()), 2)
			painter.setPen(pen)
			painter.drawPath(path)

		painter.end()

	def enterEvent(self, event):
		super().enterEvent(event)
		if self._hover_color:
			self._current_color = self._hover_color
			self._update_style()

	def leaveEvent(self, event):
		super().leaveEvent(event)
		if self._base_color:
			self._current_color = self._base_color
			self._update_style()

	def mousePressEvent(self, event):
		if event.button() == Qt.MouseButton.LeftButton:
			if self._pressed_color:
				self._current_color = self._pressed_color
				self._update_style()
		super().mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		super().mouseReleaseEvent(event)
		if self.underMouse() and self._hover_color:
			self._current_color = self._hover_color
			self._update_style()
	
	def hideEvent(self, event):
		super().hideEvent(event)
		if self._base_color:
			self._current_color = self._base_color
			self._update_style()
