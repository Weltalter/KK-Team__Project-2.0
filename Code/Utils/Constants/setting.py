import logging
from configparser import ConfigParser, ExtendedInterpolation
from Code.Utils.Patterns.singleton_meta import MetaSingleton
from Code.Utils.Patterns.property_tracker import PropertyTracker
from Code.Utils.Constants.path import Path


class Setting(PropertyTracker, metaclass=MetaSingleton):
	def __init__(self):
		super().__init__()

		self._ignore_changes = True
		logging.info('Модуль "Setting": Инициализация...')
		file_path = Path().setting_path
		self._config = ConfigParser(interpolation=ExtendedInterpolation())
		self._config.read(file_path, encoding='utf-8')
		self._read_conf()
		logging.info('Модуль "Setting": Инициализация завершена')
		self._ignore_changes = False

	def _read_conf(self):
		self._ignore_changes = True
		if 'current' in self._config:
			self.theme_id = self._config.getint('current', 'theme_id')
			self.theme_title = self._config.get('current', 'theme_title')
			self.language_id = self._config.getint('current', 'language_id')
			self.language_title = self._config.get('current', 'language_title')

			self.maximum_velocity = self._config.getfloat('current', 'maximum_velocity')
			self.deceleration_factor = self._config.getfloat('current', 'deceleration_factor')
			self.mouse_press_event_delay = self._config.getfloat('current', 'mouse_press_event_delay')
			self.hover_pixmap_brightness = self._config.getfloat('current', 'hover_pixmap_brightness')
			self.pressed_pixmap_brightness = self._config.getfloat('current', 'pressed_pixmap_brightness')
			self.hover_color_brightness = self._config.getfloat('current', 'hover_color_brightness')
			self.pressed_color_brightness = self._config.getfloat('current', 'pressed_color_brightness')
			self.toast_warning_timeout = self._config.getint('current', 'toast_warning_timeout')
			self.toast_error_timeout = self._config.getint('current', 'toast_error_timeout')
			self.toast_critical_timeout = self._config.getint('current', 'toast_critical_timeout')
		else:
			logging.critical('Секция "current" не найдена')
		self._ignore_changes = False

	def save_conf(self):
		if not self._is_changed:
			logging.info('Модуль "Setting": Изменений нет, перезапись файла отменена')
			return

		logging.info('Модуль "Setting": Обнаружены изменения, сохранение в файл...')

		if 'current' not in self._config:
			self._config.add_section('current')

		self._config.set('current', 'theme_id', str(self.theme_id))
		self._config.set('current', 'theme_title', str(self.theme_title))
		self._config.set('current', 'language_id', str(self.language_id))
		self._config.set('current', 'language_title', str(self.language_title))

		file_path = Path().setting_path
		try:
			with open(file_path, 'w', encoding='utf-8') as configfile:
				self._config.write(configfile)
			
			logging.info(f'Модуль "Setting": Данные успешно перезаписаны в {file_path}')
			
			self._is_changed = False
			
		except Exception as e:
			logging.error(f'Модуль "Setting": Не удалось сохранить файл конфигурации')