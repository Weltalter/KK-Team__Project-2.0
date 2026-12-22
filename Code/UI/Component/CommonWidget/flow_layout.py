from PyQt6.QtWidgets import QLayout, QWidgetItem
from PyQt6.QtCore import QSize, QRect


class FlowItem:
	"""Элемент UI. Компонент холста с плавующими координатами."""
	def __init__(self, item: QWidgetItem, x: int, y: int,
	             fill_width: bool = False, fill_height: bool = False,
				 align_right: bool = False, align_bottom: bool = False):
		"""Инициализирует компонент холста.

		Args:
			item: Новый виджет.
			x: Координата X нового виджета.
			y: Координата Y нового виджета.
			fill_width: Флаг. Нужно ли заполнять всю ширину холста.
			fill_height: Флаг. Нужно ли заполнять всю высоту холста.
			align_right: Флаг. Координата X считается с правого края.
			align_bottom: Флаг. Координата Y считается с нижнего края.
		"""
		self.item = item
		self.x = x
		self.y = y
		self.fill_width = fill_width
		self.fill_height = fill_height
		self.align_right = align_right
		self.align_bottom = align_bottom

class FlowLayout(QLayout):
	"""Элемент UI. Холст с плавающими координатами."""
	def __init__(self, parent=None):
		"""Инициализирует холст."""
		super().__init__(parent)
		self._items: list[FlowItem] = []

	def __del__(self):
		"""Очищает холст."""
		item = self.takeAt(0)
		while item:
			item = self.takeAt(0)

	def addWidget(self, widget, x: int = 0, y: int = 0, fill_width: bool = False, fill_height: bool = False,
	              align_right: bool = False, align_bottom: bool = False):
		"""Добавляет новый виджет на холст.

		Args:
			widget: Новый виджет.
			x: Координата X нового виджета.
			y: Координата Y нового виджета.
			fill_width: Флаг. Нужно ли заполнять всю ширину холста.
			fill_height: Флаг. Нужно ли заполнять всю высоту холста.
			align_right: Флаг. Координата X считается с правого края.
			align_bottom: Флаг. Координата Y считается с нижнего края.
		"""
		self.addChildWidget(widget)
		self.addItem(QWidgetItem(widget), x, y, fill_width, fill_height, align_right, align_bottom)

	def addItem(self, item: QWidgetItem, x: int = 0, y: int = 0, fill_width: bool = False, fill_height: bool = False,
	            align_right: bool = False, align_bottom: bool = False):
		"""Добавляет новый FlowItem компонент на холст.

		Args:
			item: Новый виджет.
			x: Координата X нового виджета.
			y: Координата Y нового виджета.
			fill_width: Флаг. Нужно ли заполнять всю ширину холста.
			fill_height: Флаг. Нужно ли заполнять всю высоту холста.
			align_right: Флаг. Координата X считается с правого края.
			align_bottom: Флаг. Координата Y считается с нижнего края.
		"""
		self._items.append(FlowItem(item, x, y, fill_width, fill_height, align_right, align_bottom))
		self.invalidate()

	def count(self) -> int:
		"""Возвращает количество виджетов на холсте."""
		return len(self._items)

	def itemAt(self, index: int) -> QWidgetItem | None:
		"""Возвращает виджет с холста по его идентификатору.

		Args:
			index: Идентификатор виджета.
		"""
		if 0 <= index < len(self._items):
			return self._items[index].item
		return None

	def takeAt(self, index: int) -> QWidgetItem | None:
		"""Забирает виджет с холста по идентификатору.

		Args:
			index: Идентификатор виджета.
		"""
		if 0 <= index < len(self._items):
			coord_item = self._items.pop(index)
			return coord_item.item
		return None

	def setGeometry(self, rect: QRect):
		"""Задает геометрию и расположение виджетов на холсте.

		Args:
			rect: Текущая геометрия холста.
		"""
		super().setGeometry(rect)
		
		for coord_item in self._items:
			item_size = coord_item.item.sizeHint()
			
			if coord_item.fill_width:
				actual_width = rect.width() - coord_item.x
				actual_x = rect.x() + coord_item.x
			elif coord_item.align_right:
				actual_width = item_size.width()
				actual_x = rect.x() + rect.width() - actual_width - coord_item.x
			else:
				actual_width = item_size.width()
				actual_x = rect.x() + coord_item.x

			if coord_item.fill_height:
				actual_height = rect.height() - coord_item.y
				actual_y = rect.y() + coord_item.y
			elif coord_item.align_bottom:
				actual_height = item_size.height()
				actual_y = rect.y() + rect.height() - actual_height - coord_item.y
			else:
				actual_height = item_size.height()
				actual_y = rect.y() + coord_item.y
			
			coord_item.item.setGeometry(
				QRect(
					actual_x, 
					actual_y, 
					actual_width, 
					actual_height
				)
			)

	def sizeHint(self) -> QSize:
		"""Выдает значение минимально допустимых размеров холста для корректного отображения всех виджетов"""
		if not self._items:
			return QSize(100, 100)

		max_x = 0
		max_y = 0

		for coord_item in self._items:
			hint = coord_item.item.sizeHint()
			right_edge = coord_item.x + hint.width()
			bottom_edge = coord_item.y + hint.height()
			
			if right_edge > max_x:
				max_x = right_edge
			if bottom_edge > max_y:
				max_y = bottom_edge

		return QSize(max_x, max_y)

	def minimumSize(self) -> QSize:
		"""Выдает значение минимально допустимых размеров холста для корректного отображения всех виджетов"""
		return self.sizeHint()

	def update_item_position(self, widget, new_x: int, new_y: int):
		"""Перемещает виджет на новую позицию на холсте
		
		Args:
			widget: Виджет.
			new_x: Новая координата X виджета.
			new_y: Новая координата Y виджета.
		"""
		for coord_item in self._items:
			if coord_item.item.widget() == widget:
				coord_item.x = new_x
				coord_item.y = new_y
				break
		self.invalidate()
