from typing import Callable, Any
from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema


class TrackedList(list):
	"""Список, уведомляющий владельца при любом изменении элементов."""

	def __init__(self, iterable=(), on_change: Callable[[], None] = None):
		super().__init__(iterable)
		self._on_change = on_change

	def _notify(self):
		if self._on_change:
			self._on_change()

	def append(self, item: Any) -> None:
		super().append(item)
		self._notify()

	def extend(self, iterable) -> None:
		items = list(iterable)
		if items:
			super().extend(items)
			self._notify()

	def insert(self, index: int, item: Any) -> None:
		super().insert(index, item)
		self._notify()

	def remove(self, item: Any) -> None:
		super().remove(item)
		self._notify()

	def pop(self, index: int = -1) -> Any:
		val = super().pop(index)
		self._notify()
		return val

	def clear(self) -> None:
		if len(self) > 0:
			super().clear()
			self._notify()

	def __setitem__(self, index, value) -> None:
		super().__setitem__(index, value)
		self._notify()

	def __delitem__(self, index) -> None:
		super().__delitem__(index)
		self._notify()

	@classmethod
	def __get_pydantic_core_schema__(cls, source_type: Any, handler: GetCoreSchemaHandler):
		list_schema = handler(list)
		return core_schema.no_info_after_validator_function(cls, list_schema)

class PropertyTracker:
	"""Класс прослойка, которая детектирует изменения полей класса.

	При наследовании другим классом этого переопределяется метод __setattr__,
	который отвечает за изменение полей класса. Если изменение, согласно стеку
	вызовов, произошло не в '__init__' или '_read_conf', то поднимается флаг изменения."""
	def __init__(self, *args, **kwargs):
		super().__setattr__('_is_changed', False)
		super().__setattr__('_ignore_changes', False)
		super().__init__(*args, **kwargs)

	def on_property_changed(self, name: str, old_value, new_value) -> None:
		"""Хук, вызываемый при реальном изменении отслеживаемого поля.
		
		Args:
			name: Имя измененного поля.
			old_value: Старое значение поля.
			new_value: Новое значение поля.
		"""
		pass

	def _handle_collection_mutation(self, name: str, collection: Any) -> None:
		if not getattr(self, '_ignore_changes', False):
			super().__setattr__('_is_changed', True)
			self.on_property_changed(name, collection, collection)

	def _wrap_value(self, name: str, value: Any) -> Any:
		if isinstance(value, TrackedList):
			value._on_change = lambda: self._handle_collection_mutation(name, value)
			return value
		if isinstance(value, list):
			return TrackedList(value, on_change=lambda: self._handle_collection_mutation(name, value))
		return value

	def __setattr__(self, name: str, value: Any) -> None:
		if name.startswith('_'):
			super().__setattr__(name, value)
			return

		wrapped_value = self._wrap_value(name, value)

		if not getattr(self, '_ignore_changes', False):
			current_value = self.__dict__.get(name, None)
			if current_value != wrapped_value:
				super().__setattr__('_is_changed', True)
				super().__setattr__(name, wrapped_value)
				self.on_property_changed(name, current_value, wrapped_value)
				return

		super().__setattr__(name, wrapped_value)
