class IdGenerator:
	"""Библиотека скриптов.

	Класс генератор уникальных идентификаторов.
	
	Attributes:
		free_ids: Идентификаторы, которые стали свободными после удаления.
		highest_id: Самый старший незанятый идентификатор.
	"""
	def __init__(self):
		"""Инициализирует генератор идентификаторов."""
		self.free_ids = set()
		self.highest_id = 0

	def get_id(self) -> int:
		"""Возвращает первый свободный идентификатор или самый старший незанятый."""
		if self.free_ids:
			return self.free_ids.pop()
        
		self.highest_id += 1
		return self.highest_id

	def release_id(self, element_id: int):
		"""Освобождает идентификатор.
		
		Args:
			element_id: Идентификатор, который требуется освободить.
		"""
		self.free_ids.add(element_id)