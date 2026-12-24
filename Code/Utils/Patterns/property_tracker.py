import inspect


class PropertyTracker:
	"""Класс прослойка, которая детектирует изменения полей класса.

	При наследовании другим классом этого переопределяется метод __setattr__,
	который отвечает за изменение полей класса. Если изменение, согласно стеку
	вызовов, произошло не в '__init__' или '_read_conf', то поднимается флаг изменения."""
	def __init__(self, *args, **kwargs):
		super().__setattr__('_is_changed', False)
		super().__setattr__('_ignore_changes', False)
		super().__init__(*args, **kwargs)

	def __setattr__(self, name, value):
		if name in ('_is_changed', '_ignore_changes'):
			super().__setattr__(name, value)
			return

		if not getattr(self, '_ignore_changes', False):
			if getattr(self, name, None) != value:
				super().__setattr__('_is_changed', True)

		super().__setattr__(name, value)
