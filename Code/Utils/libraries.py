import json
import logging
from pathlib import Path
from typing import Any
from pydantic import BaseModel, TypeAdapter
from Code.Utils.Patterns.singleton_meta import MetaSingleton
from Code.Utils.samples import *
from Code.Utils.Scripts.id_generator import IdGenerator


class LibrarySingletonMeta(type(BaseModel), MetaSingleton):
	pass

class LibraryActions(PropertyTracker):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		super().__setattr__('_id_generator', IdGenerator())

	def export_data(self, file_path: str = None):
		if not self._is_changed:
			logging.info(f'Библиотека "{self.__class__.__name__}": Изменений нет, экспорт отменен')
			return
		
		if file_path is None:
			file_path = f'{self.__class__.__name__}.txt'
		
		logging.info(f'Библиотека "{self.__class__.__name__}": Экспорт данных в {file_path}...')
		json_data = self.model_dump_json()

		with open(file_path, "w", encoding="utf-8") as f:
			f.write(json_data)

		self._is_changed = False
		logging.info(f'Библиотека "{self.__class__.__name__}": Экспорт данных завершен')

	def import_data(self, file_path: str = None):
		if file_path is None:
			file_path = f'{self.__class__.__name__}.txt'
		
		logging.info(f'Библиотека "{self.__class__.__name__}": Импорт данных из {file_path}...')
		
		path = Path(file_path)
		if not path.exists() or path.stat().st_size == 0:
			logging.info(f'Библиотека "{self.__class__.__name__}": Не найден файл для импорта')
			return None

		with open(file_path, "r", encoding="utf-8") as f:
			json_data = f.read()

		raw_data = json.loads(json_data)
		objects_type = self.__class__.model_fields['objects'].annotation
		adapter = TypeAdapter(objects_type)

		self._ignore_changes = True
		try:
			self.objects = adapter.validate_python(raw_data.get('objects', {}))
			for sample in self.objects.values():
				sample.bind_to_library(self.__class__)
			self._id_generator.sync_with_ids(self.objects.keys())
		finally:
			self._ignore_changes = False

		self._is_changed = False
		logging.info(f'Библиотека "{self.__class__.__name__}": Импорт данных завершен')
		return self

	def add(self, sample: BaseSample):
		sample._ignore_changes = True
		try:
			sample.sample_id = self._id_generator.get_id()
			sample.bind_to_library(self.__class__)
		finally:
			sample._ignore_changes = False

		self.objects[sample.sample_id] = sample
		self._is_changed = True

	def remove(self, sample_id: int):
		self._id_generator.release_id(sample_id)
		removed = self.objects.pop(sample_id, None)
		if removed:
			self._is_changed = True
		return removed

	def notify_changed(self):
		self._is_changed = True

	def find_by_criteria(self, criteria: dict[str, Any]) -> list[BaseSample]:
		if not criteria:
			return list(self.objects.values())

		matched_samples = []

		for sample in self.objects.values():
			is_match = True
			
			for field_name, expected_value in criteria.items():
				if not hasattr(sample, field_name):
					is_match = False
					break
				
				actual_value = getattr(sample, field_name)

				if hasattr(actual_value, 'value') and not hasattr(expected_value, 'value'):
					if actual_value.value != expected_value:
						is_match = False
						break
				else:
					if actual_value != expected_value:
						is_match = False
						break
			
			if is_match:
				matched_samples.append(sample)

		return matched_samples

class ApplicationLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	objects: dict[int, ApplicationSample] = {}

class BookLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	objects: dict[int, BookSample] = {}

class GameLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	objects: dict[int, GameSample] = {}

class MedicineLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	objects: dict[int, MedicineSample] = {}

class MovieLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	objects: dict[int, MovieSample] = {}

class RecipeLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	objects: dict[int, RecipeSample] = {}

class WebsiteLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	objects: dict[int, WebsiteSample] = {}

class AccountLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	objects: dict[int, AccountSample] = {}
