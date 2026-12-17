from PyQt6.QtWidgets import (
	QWidget,
	QScrollArea,
)
from PyQt6.QtCore import Qt, pyqtSignal
from Code.Utils.Constants.coordinate import Coordinate
from Code.Utils.Constants.theme import Clr, Fnt
from Code.Utils.Scripts.id_generator import IdGenerator
from Code.UI.Component.CommonWidget.rounded_text_button import RoundedTextButton
from Code.UI.Component.CommonWidget.flow_layout import FlowLayout
from Code.Utils.Constants.enum import FilterState


class FilterButton(RoundedTextButton):
	"""Элемент UI. Кнопка фильтрации.

	Кнопка имеет три различных состояния:
		- **NEUTRAL** (серый фон).
		- **DISABLE** (красный фон).
		- **ENABLE** (зеленый фон).
	
	Attributes:
		filter_changed: Сигнал-оповещение о смене состояния фильтра.
	"""
	_index: int = None
	_filter_state: FilterState = FilterState.NEUTRAL
	filter_changed = pyqtSignal(int, FilterState)

	def __init__(self, index: int, text: str):
		"""Инициализирует кнопку фильтрации.

		Args:
			index: Текущий идентификатор в списке фильтров текущего состояния
			text: Имя фильтра.
		"""
		self._coordinate = Coordinate()

		width, height = Fnt.px_size(Fnt.shantell_sans(self._coordinate.filter_btn_font_size), text)
		btn_width_margin = self._coordinate.filter_width_margin
		btn_height_margin = self._coordinate.filter_height_margin

		super().__init__(width=width+btn_width_margin,
						 height=height+btn_height_margin,
						 radius=(height+btn_height_margin)//2,
						 border_flag=False, font_size=self._coordinate.filter_btn_font_size)

		self._index = index
		self.set_text(text)
		self.set_color(Clr.filter_bg(self._filter_state))
		self.clicked.connect(self._change_state)

	def change_index(self, new_index: int):
		"""Меняет уникальный идентификатор на другой.

		Args:
			new_index: Новый идентификатор фильтра.
		"""
		self._index = new_index

	def clear_state(self):
		"""Сбрасывает состояние фильтра в нейтральное.

		Меняет цвет фона кнопки на соответствующий.
		"""
		self._filter_state = FilterState(0)
		self.set_color(Clr.filter_bg(self._filter_state))

	def _change_state(self):
		"""Меняет состояние фильтра на следующее в FilterState.

		Меняет цвет фона кнопки на соответствующий.
		"""
		self.filter_changed.emit(self._index, self._filter_state)
		self._filter_state = FilterState((self._filter_state + 1) % 3)
		self.set_color(Clr.filter_bg(self._filter_state))

class FilterField(QScrollArea):
	"""Элемент UI. Поле фильтрации.

	Содержит кнопки с тремя возможными состояниями фильтрации. Подстраивает расположение
	кнопок под текущий размер поля. Выдает информацию о текущем состоянии всех кнопок.
	"""
	def __init__(self, width=None, height=None):
		"""Инициализирует поле фильтрации.

		Args:
			width: Ширина поля фильтрации.
			height: Высота поля фильтрации.
		"""
		super().__init__()
		self._coordinate = Coordinate()

		self._filter: dict[FilterState, dict[int, FilterButton]] = {FilterState.NEUTRAL: {}, FilterState.DISABLE: {}, FilterState.ENABLE: {}}
		self._all_btn: list[FilterButton] = []
		self._generator: dict[FilterState, IdGenerator] = {FilterState.NEUTRAL: IdGenerator(), FilterState.DISABLE: IdGenerator(), FilterState.ENABLE: IdGenerator()}

		if width is not None:
			self.setFixedWidth(width)
		if height is not None:
			self.setFixedHeight(height)

		self.setWidgetResizable(True)
		self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
		self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
		self.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")

		self._container = QWidget()
		self._container.setStyleSheet("background-color: transparent;") 
		
		self._flow_layout = FlowLayout(self._container)
		
		self.setWidget(self._container)

	def init_filter(self, filters: list[str]):
		"""Инициализирует фильтры поля фильтрации.

		Args:
			filters: Список имен фильтров.
		"""
		for text in filters:
			btn_id = self._generator[FilterState.NEUTRAL].get_id()
			btn = FilterButton(index=btn_id, text=text)
			btn.filter_changed.connect(self.filter_changed)

			self._filter[FilterState.NEUTRAL][btn_id] = btn
			self._all_btn.append(btn)
			
			self._flow_layout.addWidget(btn, 0, 0)

	def _reposition_buttons(self):
		"""Перерасчитывает положение кнопок.

		Проводит адаптивный перерасчет положения кнопок при изменении размера поля фильтрации.
		"""
		padding = self._coordinate.filter_btn_padding
		x_cor = padding
		y_cor = padding
		max_width = self.viewport().width()

		for btn in self._all_btn:
			self._flow_layout.update_item_position(btn, x_cor, y_cor)

			x_cor += btn.width() + padding
			if x_cor + btn.width() + padding > max_width:
				x_cor = padding
				y_cor += btn.height() + padding

		self._flow_layout.activate()
		self._container.adjustSize()

	def filter_changed(self, index: int, state: FilterState):
		"""Фиксирует изменение состояния фильтра.

		Фиксирует изменение состояния фильтра во внутренних списках и перераспределяет уникальные
		идентификаторы измененного фильтра в предыдущем и новом списках.

		Args:
			index: Текущий идентификатор в списке фильтров текущего состояния.
			state: Текущее состояние фильтра.
		"""
		btn_state = FilterState((state + 1) % 3)
		btn_id = self._generator[btn_state].get_id()

		self._filter[btn_state][btn_id] = self._filter[state][index]
		self._filter[btn_state][btn_id].change_index(btn_id)

		del self._filter[state][index]
		self._generator[state].release_id(index)

	def clear_filter(self):
		"""Сбрасывает состояние всех фильтров в нейтральное.

		Сбрасывает состояние всех фильтров в нейтральное и перераспределяет уникальные
		идентификаторы измененных фильтров в предыдущем и нейтральном списках.
		"""
		for key in list(self._filter[FilterState.ENABLE].keys()):
			btn_id = self._generator[FilterState.NEUTRAL].get_id()
			self._filter[FilterState.NEUTRAL][btn_id] = self._filter[FilterState.ENABLE][key]
			self._filter[FilterState.NEUTRAL][btn_id].change_index(btn_id)
			self._filter[FilterState.NEUTRAL][btn_id].clear_state()
			
			del self._filter[FilterState.ENABLE][key]
			self._generator[FilterState.ENABLE].release_id(key)
			
		for key in list(self._filter[FilterState.DISABLE].keys()):
			btn_id = self._generator[FilterState.NEUTRAL].get_id()
			self._filter[FilterState.NEUTRAL][btn_id] = self._filter[FilterState.DISABLE][key]
			self._filter[FilterState.NEUTRAL][btn_id].change_index(btn_id)
			self._filter[FilterState.NEUTRAL][btn_id].clear_state()
			
			del self._filter[FilterState.DISABLE][key]
			self._generator[FilterState.DISABLE].release_id(key)

	def get_neutral_filter(self):
		"""Возвращает список нейтральных фильтров.

		Returns:
			Список фильтров нейтральных на данный момент.
		"""
		return [tag.text() for tag in list(self._filter[FilterState.NEUTRAL].values())]
	
	def get_disable_filter(self):
		"""Возвращает список не активных фильтров.

		Returns:
			Список фильтров не активных на данный момент.
		"""
		return [tag.text() for tag in list(self._filter[FilterState.DISABLE].values())]
	
	def get_enable_filter(self):
		"""Возвращает список активных фильтров.

		Returns:
			Список фильтров активных на данный момент.
		"""
		return [tag.text() for tag in list(self._filter[FilterState.ENABLE].values())]

	def resizeEvent(self, event):
		super().resizeEvent(event)
		self._reposition_buttons()
