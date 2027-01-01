import zipfile
import logging
from pathlib import Path as Pth
from Code.Utils.Constants.path import Path


class ImportExport:
	@staticmethod
	def import_save(work_dir: str, target_path: str):
		"""Загрузка всех данных из архива.
		
		Args:
			work_dir: Рабочая директория.
			target_path: Путь к архиву импорта.
		"""
		archive_path = Pth(target_path)
		if not archive_path.is_file():
			logging.error('Импорт сохранения: Архив не найден')
			return

		save_dir = Pth(work_dir) / 'Saves'
		save_dir.mkdir(parents=True, exist_ok=True)

		with zipfile.ZipFile(archive_path, 'r') as zipf:
			for info in zipf.infolist():
				if info.is_dir():
					continue

				entry = Pth(info.filename)
				if entry.is_absolute() or '..' in entry.parts:
					logging.warning(f'Импорт сохранения: Пропущен подозрительный путь в архиве: {info.filename}')
					continue

				output_name = entry.with_suffix('.txt') if entry.suffix == '.exp' else entry.name
				output_path = save_dir / output_name

				output_path.parent.mkdir(parents=True, exist_ok=True)

				with open(output_path, 'wb') as f:
					f.write(zipf.read(info))
	
	@staticmethod
	def export_save(work_dir: str):
		"""Сохранение всех данных в архив.
		
		Args:
			work_dir: Рабочая директория.
		"""
		save_dir = Pth(work_dir) / 'Saves'
		if not save_dir.is_dir():
			logging.error('Экспорт сохранения: Директория с сохранениями не найдена')
			return

		archive_path = Pth(work_dir) / 'Save.zip'

		with zipfile.ZipFile(archive_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
			for file in save_dir.rglob('*'):
				if not file.is_file(): continue
				if not file.suffix == '.txt': continue

				arcname = file.relative_to(save_dir).with_suffix('.exp')
				zipf.write(file, arcname=arcname)
