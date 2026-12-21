from PyQt6.QtWidgets import (
	QWidget,
	QLineEdit,
)
from PyQt6.QtWidgets import QStyle, QStyleOption
from PyQt6.QtGui import QPainter
from Code.Utils.Constants.coordinate import Coordinate
from Code.Utils.Constants.theme import Clr, Fnt
from Code.Utils.Constants.message import Message
from Code.UI.Component.CommonWidget.text_button import TextButton
from Code.UI.Component.CommonWidget.flow_layout import FlowLayout


class SearchLine(QWidget):
	"""Элемент UI. Поисковая строки с кнопками поиска и сброса фильтров.
	
	Attributes:
		search_input: Элемент UI. Виджет поисковой строки.
		btn_clear_sort: Элемент UI. Кнопка очистки фильтров.
		btn_search: Элемент UI. Кнопка применения фильтров с поиском.
	"""
	def __init__(self, width: int = None, height: int = None):
		"""Инициализирует поисковую строку.

		Args:
			width: Ширина кнопки.
			height: Высота кнопки.
		"""
		super().__init__()
		self._coordinate = Coordinate()
		self._message = Message()
		
		if width is not None:
			self.setFixedWidth(width)
		if height is not None:
			self.setFixedHeight(height)
		
		
		self._main_layout = FlowLayout(self)
		self.search_input = QLineEdit()
		self.btn_clear_sort = TextButton(25, 25, 12, True, 12) # TODO: Поменять на иконки
		self.btn_search = TextButton(25, 25, 12, True, 12) # TODO: Поменять на иконки

	def init_content(self):
		"""Инициализирует внутренние элементы UI.
		
		- Поисковая строка.
		- Кнопка сброса фильтров.
		- Кнопка применения фильтров и поиска.
		"""
		self.search_input.setObjectName("SearchImput")

		self.search_input.setFont(Fnt.shantell_sans(14))
		self.search_input.setPlaceholderText("Поиск...")
		self.search_input.setFixedHeight(40)

		self.btn_clear_sort.set_text('1')
		self.btn_search.set_text('2')

		self._main_layout.addWidget(self.search_input, 5, 5, fill_width=True, fill_height=True)
		self._main_layout.addWidget(self.btn_clear_sort, 10, 15, align_right=True)
		self._main_layout.addWidget(self.btn_search, 40, 15, align_right=True)

	def clear_sort_text(self):
		"""Очищает текстовое содержимое поисковой строки."""
		self.search_input.clear()

	def get_sort_text(self):
		"""Возвращает текстовое содержимое поисковой строки."""
		return self.search_input.text()
	
	def update_theme(self):
		"""Обвноление темы элемента UI."""
		self.setStyleSheet(f'''
			#SearchImput {{
				background-color: #2b2b2b;
				border: 2px solid {Clr.sub_bg()};
				border-radius: 10px;
				color: {Clr.white()};
				padding: 5px 75px 5px 8px;
			}}
		''')
		self.btn_clear_sort.set_color(Clr.sub_bg())
		self.btn_search.set_color(Clr.sub_bg())
		#self.setStyleSheet("background-color: red;")
	
	def paintEvent(self, event):
		opt = QStyleOption()
		opt.initFrom(self)
		painter = QPainter(self)
		self.style().drawPrimitive(QStyle.PrimitiveElement.PE_Widget, opt, painter, self)

	def showEvent(self, event):
		super().showEvent(event)
		self.update_theme()
