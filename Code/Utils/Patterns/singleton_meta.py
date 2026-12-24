class MetaSingleton(type):
	"""Паттерн синглтон.
	
	Синглтон - это порождающий паттерн проектирования, который гарантирует, что у класса есть только один экземпляр,
	и даёт к нему глобальную точку доступа."""
	_instances = {}
	
	def __call__(cls, *args, **kwargs):
		if cls._instances.get(cls) is None:
			cls._instances[cls] = super().__call__(*args, **kwargs)
		return cls._instances[cls]
