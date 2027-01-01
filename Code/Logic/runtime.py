import logging
from pathlib import Path as Pth
from Code.Utils.Patterns.singleton_meta import MetaSingleton
from Code.UI.main_window import MainWindow
from Code.Utils.Managers.menu_manager import MenuManager
from Code.Utils.Constants.path import Path
from Code.Utils.Constants.setting import Setting
from Code.Utils.Constants.coordinate import Coordinate
from Code.Utils.Constants.theme import Theme
from Code.Utils.Constants.message import Message
from Code.Utils.Constants.icon import Icon
from Code.Utils.Managers.logger_manager import LoggerManager
from Code.Utils.libraries import (
	ApplicationLibrary,
	BookLibrary,
	GameLibrary,
	MedicineLibrary,
	MovieLibrary,
	RecipeLibrary,
	WebsiteLibrary,
	AccountLibrary
)


class Runtime(metaclass=MetaSingleton):
	def __init__(self, work_dir: Pth):
		self._initialize(work_dir=work_dir)

	def _initialize(self, work_dir: Pth):
		LoggerManager.initialize()

		logging.info('Система: Инициализация классов доступа...')
		self._path = Path(work_dir)
		self._setting = Setting()
		self._coordinate = Coordinate()
		self._theme = Theme()
		self._message = Message()
		self._icon = Icon()
		logging.info('Система: Инициализация классов доступа завершена')
		
		logging.info('Система: Инициализация менеджера меню...')
		self.menu_manager = MenuManager()
		logging.info('Система: Инициализация менеджера меню завершена')
		
		logging.info('Система: Инициализация библиотек...')
		self._l_application = ApplicationLibrary()
		self._l_application.load_data()

		self._l_book = BookLibrary()
		self._l_book.load_data()

		self._l_game = GameLibrary()
		self._l_game.load_data()

		self._l_medicine = MedicineLibrary()
		self._l_medicine.load_data()

		self._l_movie = MovieLibrary()
		self._l_movie.load_data()

		self._l_recipe = RecipeLibrary()
		self._l_recipe.load_data()

		self._l_website = WebsiteLibrary()
		self._l_website.load_data()
		
		self._l_account = AccountLibrary()
		self._l_account.load_data()
		logging.info('Система: Инициализация библиотек завершена')

	def run(self):
		self.test = MainWindow()
		self.test.show()

	def before_exit(self):
		logging.info('Система: Завершение работы...')
		logging.info('Система: Сохранение данных...')
		
		self._setting.save_conf()
		logging.info('Система: Настройки сохранены')

		self._l_application.save_data()
		self._l_book.save_data()
		self._l_game.save_data()
		self._l_medicine.save_data()
		self._l_movie.save_data()
		self._l_recipe.save_data()
		self._l_website.save_data()
		self._l_account.save_data()
		logging.info('Система: Библиотеки сохранены')
