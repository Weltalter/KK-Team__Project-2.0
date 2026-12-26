from PyQt6.QtGui import QPixmap, QPainter, QPen, QColor, QPainterPath
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QPushButton
from Code.Utils.Scripts.math_scripts import MathScripts
from Code.Utils.Constants.theme import Clr
from Code.Utils.Constants.setting import Setting
from Code.Utils.Constants.icon import Icon


class IconButton(QPushButton):
	"""Элемент UI. Кнопка с иконкой."""
	def __init__(self, width: int = 20, height: int = 20, radius: int = 0, path_to_icon: str = None, border_flag: bool = False, bg_color: str = None, parent=None):
		"""Инициализирует кнопку с иконкой.

		Args:
			width: Ширина кнопки.
			height: Высота кнопки.
			radius: Радиус скругления кнопки.
			path_to_icon: Путь к иконке кнопки.
			border_flag: Флаг наличия границы кнопки.
			bg_color: Фоновый цвет кнопки.
			parent: Родительский элемент кнопки.
		"""
		super().__init__(parent=parent)
		self.setFixedSize(width, height)

		self._setting = Setting()
		self._icon = Icon()

		self._radius = radius
		self._icon_path = path_to_icon
		self._border_flag = border_flag
		self._bg_color = bg_color
		self._current_pixmap = None
		self._base_pixmap = None
		self._hover_pixmap = None
		self._pressed_pixmap = None


		if path_to_icon:
			self.setIcon(path_to_icon, bg_color)

	def setIcon(self, path_to_icon: str = None, bg_color: str = None):
		"""Назначает кнопке иконку и фоновый цвет.

		Args:
			path_to_icon: Путь к иконке кнопки.
			bg_color: Фоновый цвет кнопки.
		"""
		_icon: str = None
		_bg: str = None

		if path_to_icon is None:
			_icon = self._icon_path
		else:
			_icon = path_to_icon

		if bg_color is None:
			_bg = self._bg_color
		else:
			_bg = bg_color
		
		if _icon is None:
			_icon = self._icon.i_reload
		if _icon.lower().endswith('.svg'):
			screen = self.screen() if self.window() else None
			dpr = screen.devicePixelRatio() if screen else 1.0
			
			target_width = int(self.width() * dpr)
			target_height = int(self.height() * dpr)
			
			base = QPixmap(target_width, target_height)
			if _bg is None:
				base.fill(Qt.GlobalColor.transparent)
			else:
				base.fill(QColor(_bg))
			
			renderer = QSvgRenderer(_icon)
			painter = QPainter(base)
			painter.setRenderHint(QPainter.RenderHint.Antialiasing)
			painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
			
			padding = 1
			
			render_rect = QRectF(
				padding, 
				padding, 
				float(target_width) - (padding * 2.0), 
				float(target_height) - (padding * 2.0)
			)
			
			renderer.render(painter, render_rect)
			painter.end()
			
			base.setDevicePixelRatio(dpr)
		else:
			base = QPixmap(_icon)
			if base.isNull():
				return

			dpr = self.devicePixelRatioF()
			base = base.scaled(
				int(self.width() * dpr),
				int(self.height() * dpr),
				Qt.AspectRatioMode.IgnoreAspectRatio,
				Qt.TransformationMode.SmoothTransformation
			)
			base.setDevicePixelRatio(dpr)

		self._base_pixmap = base
		self._hover_pixmap = MathScripts.pixmap_brightness(self._base_pixmap, self._setting.hover_pixmap_brightness)
		self._pressed_pixmap = MathScripts.pixmap_brightness(self._base_pixmap, self._setting.pressed_pixmap_brightness)
		
		self._current_pixmap = self._base_pixmap
		self.update()

	def paintEvent(self, event):
		painter = QPainter(self)
		painter.setRenderHint(QPainter.RenderHint.Antialiasing)
		painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

		rect = QRectF(1, 1, float(self.width()) - 2, float(self.height()) - 2)
		path = QPainterPath()
		path.addRoundedRect(rect, self._radius, self._radius)

		if self._current_pixmap:
			dpr = self._current_pixmap.devicePixelRatio() or 1.0
			p_width = self._current_pixmap.width() / dpr
			p_height = self._current_pixmap.height() / dpr

			x = (float(self.width()) - p_width) / 2.0
			y = (float(self.height()) - p_height) / 2.0
			target_rect = QRectF(x, y, p_width, p_height)

			painter.save()
			painter.setClipPath(path)
			painter.drawPixmap(target_rect, self._current_pixmap, QRectF(self._current_pixmap.rect()))
			painter.restore()

		if self._border_flag:
			pen = QPen(QColor(Clr.main_brd()), 2)
			painter.setPen(pen)
			painter.drawPath(path)

		painter.end()

	def enterEvent(self, event):
		super().enterEvent(event)
		if self._hover_pixmap:
			self._current_pixmap = self._hover_pixmap
			self.update()

	def leaveEvent(self, event):
		super().leaveEvent(event)
		if self._base_pixmap:
			self._current_pixmap = self._base_pixmap
			self.update()

	def mousePressEvent(self, event):
		if event.button() == Qt.MouseButton.LeftButton:
			if self._pressed_pixmap:
				self._current_pixmap = self._pressed_pixmap
				self.update()
		super().mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		super().mouseReleaseEvent(event)
		if self.underMouse() and self._hover_pixmap:
			self._current_pixmap = self._hover_pixmap
			self.update()
	
	def hideEvent(self, event):
		super().hideEvent(event)
		if self._base_pixmap:
			self._current_pixmap = self._base_pixmap
			self.update()
