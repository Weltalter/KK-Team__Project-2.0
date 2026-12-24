import inspect


class PropertyTracker:
	"""Класс прослойка, которая детектирует изменения полей класса.

	При наследовании другим классом этого переопределяется метод __setattr__,
	который отвечает за изменение полей класса. Если изменение, согласно стеку
	вызовов, произошло не в '__init__' или '_read_conf', то поднимается флаг изменения.
	
	Attributes:
		is_changed: Флаг изменения состояния полей класса.
	"""
	def __init__(self, *args, **kwargs):
		super().__setattr__('is_changed', False)
		super().__init__(*args, **kwargs)

	def __setattr__(self, name, value):
		if name == 'is_changed':
			super().__setattr__(name, value)
			return

		is_internal = False
		frame = inspect.currentframe()
		try:
			while frame:
				func_name = frame.f_code.co_name
				if func_name in ('__init__', '_read_conf'):
					is_internal = True
					break
				frame = frame.f_back
		finally:
			del frame

		if not is_internal:
			current_value = getattr(self, name, None)
			if current_value != value:
				super().__setattr__('is_changed', True)

		super().__setattr__(name, value)
