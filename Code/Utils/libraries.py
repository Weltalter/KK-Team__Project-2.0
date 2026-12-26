import os
import shutil
import tempfile
import json
import logging
from pathlib import Path as Pth
from typing import Any
from pydantic import BaseModel, PrivateAttr, TypeAdapter, ValidationError
from Code.Utils.Constants.path import Path
from Code.Utils.Patterns.singleton_meta import MetaSingleton
from Code.Utils.samples import *
from Code.Utils.Scripts.id_generator import IdGenerator


class LibrarySingletonMeta(type(BaseModel), MetaSingleton):
	"""Метакласс синглтон сборника с функционалом базового класса pydantic."""
	pass

class LibraryActions(PropertyTracker):
	"""Класс действий, которыми могут оперировать все сборники."""
	_is_changed: bool = PrivateAttr(default=False)
	_ignore_changes: bool = PrivateAttr(default=False)
	_id_generator: IdGenerator = PrivateAttr(default_factory=IdGenerator)
	
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		super().__setattr__('_id_generator', IdGenerator())

	@property
	def _library_file(self) -> Pth:
		save_dir = Path().work_dir / 'Saves'
		if not save_dir.is_absolute():
			save_dir = Pth(__file__).resolve().parent.parent / save_dir
		return save_dir / f'{self.__class__.__name__}.txt'

	def export_data(self, create_backup: bool = True) -> bool:
		"""Атомарно сохраняет данные библиотеки в JSON с опциональным созданием .bak копии.
		
		Args:
			file_path: Путь сохранения json файла.
			create_backup: Флаг необходимости бэкапа.
		"""
		if not self._is_changed:
			logging.info(f'Библиотека "{self.__class__.__name__}": Изменений нет, экспорт отменен')
			return True
		target_path = Pth(self._library_file).resolve()
		target_path.parent.mkdir(parents=True, exist_ok=True)
		backup_path = target_path.with_suffix(target_path.suffix + '.bak')

		logging.info(f'Библиотека "{self.__class__.__name__}": Экспорт данных в {target_path}...')

		try:
			json_data = self.model_dump_json(indent=4)

			if create_backup and target_path.exists() and target_path.stat().st_size > 0:
				shutil.copy2(target_path, backup_path)

			with tempfile.NamedTemporaryFile(
				mode="w",
				dir=target_path.parent,
				prefix=f".{target_path.stem}_",
				suffix=".tmp",
				delete=False,
				encoding="utf-8"
			) as tmp_file:
				tmp_file.write(json_data)
				temp_path = Pth(tmp_file.name)

			os.replace(temp_path, target_path)

			self._is_changed = False
			logging.info(f'Библиотека "{self.__class__.__name__}": Экспорт данных успешно завершен')
			return True

		except Exception as e:
			logging.error(f'Библиотека "{self.__class__.__name__}": Ошибка при экспорте данных: {e}')
			if 'temp_path' in locals() and temp_path.exists():
				try:
					temp_path.unlink()
				except OSError:
					pass
			return False

	def import_data(self):
		"""Загружает данные из JSON. При повреждении основного файла пытается восстановиться из .bak.
		
		Args:
			file_path: Путь загрузки json файла.
		"""
		target_path = Pth(self._library_file).resolve()
		backup_path = target_path.with_suffix(target_path.suffix + '.bak')

		logging.info(f'Библиотека "{self.__class__.__name__}": Импорт данных из {target_path}...')

		candidates = [target_path]
		if backup_path.exists():
			candidates.append(backup_path)

		for current_path in candidates:
			if not current_path.exists() or current_path.stat().st_size == 0:
				continue

			try:
				with open(current_path, "r", encoding="utf-8") as f:
					raw_data = json.load(f)

				if not isinstance(raw_data, dict) or 'objects' not in raw_data:
					logging.error(f'Библиотека "{self.__class__.__name__}": В файле {current_path} отсутствует корневой ключ "objects"')
					continue

				objects_type = self.__class__.model_fields['objects'].annotation
				adapter = TypeAdapter(objects_type)

				self._ignore_changes = True
				try:
					self.objects = adapter.validate_python(raw_data['objects'])
					for sample in self.objects.values():
						sample.bind_to_library(self.__class__)
					self._id_generator.sync_with_ids(self.objects.keys())
				finally:
					self._ignore_changes = False

				self._is_changed = False

				if current_path == backup_path:
					logging.warning(f'Библиотека "{self.__class__.__name__}": Данные восстановлены из резервной копии {backup_path}')
					self._is_changed = True
				else:
					logging.info(f'Библиотека "{self.__class__.__name__}": Импорт данных завершен')

				return self

			except (json.JSONDecodeError, ValidationError, ValueError, OSError) as e:
				logging.error(f'Библиотека "{self.__class__.__name__}": Ошибка чтения/валидации файла {current_path}: {e}')

		logging.warning(f'Библиотека "{self.__class__.__name__}": Не удалось загрузить данные (файлы отсутствуют или повреждены)')
		return None

	def add(self, sample: BaseSample):
		"""Добавляет новую запись в сборник.
		
		Args:
			sample: Запись, которую необходимо добавить.
		"""
		sample._ignore_changes = True
		try:
			sample.sample_id = self._id_generator.get_id()
			sample.bind_to_library(self.__class__)
		finally:
			sample._ignore_changes = False

		self.objects[sample.sample_id] = sample
		self._is_changed = True

	def remove(self, sample_id: int):
		"""Удаляет запись из сборника.
		
		Args:
			sample_id: Идентификатор записи, которую необходимо удалить.
		"""
		self._id_generator.release_id(sample_id)
		removed = self.objects.pop(sample_id, None)
		if removed:
			self._is_changed = True
		return removed

	def notify_changed(self):
		"""Поднимает флаг изменения внутренней записи."""
		self._is_changed = True

	def find_by_criteria(self, criteria: dict[str, Any]) -> list[BaseSample]:
		"""Поиск записей по списку критериев.
		
		Args:
			criteria: Словарь критериев поиска.
		"""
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
	"""Сборник приложений."""
	objects: dict[int, ApplicationSample] = {}

class BookLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	"""Сборник книг."""
	objects: dict[int, BookSample] = {}

class GameLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	"""Сборник игр."""
	objects: dict[int, GameSample] = {}

class MedicineLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	"""Сборник медицинских препаратов."""
	objects: dict[int, MedicineSample] = {}

class MovieLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	"""Сборник фильмов."""
	objects: dict[int, MovieSample] = {}

class RecipeLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	"""Сборник рецептов."""
	objects: dict[int, RecipeSample] = {}

class WebsiteLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	"""Сборник сайтов."""
	objects: dict[int, WebsiteSample] = {}

class AccountLibrary(LibraryActions, BaseModel, metaclass=LibrarySingletonMeta):
	"""Сборник счетов."""
	objects: dict[int, AccountSample] = {}
