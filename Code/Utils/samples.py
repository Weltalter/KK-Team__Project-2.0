from pathlib import Path as Pth
from datetime import time, date
from abc import ABC, abstractmethod
from pydantic import BaseModel, model_validator
from typing_extensions import Self
from Code.Utils.Patterns.property_tracker import PropertyTracker
from Code.Utils.Constants.enum import *


class BaseSample(PropertyTracker, BaseModel, ABC):
	sample_id: int = None

	def __init__(self, *args, **kwargs):
		super().__setattr__('_library_cls', None)
		super().__init__(*args, **kwargs)
		super().__setattr__('_is_changed', False)

	def bind_to_library(self, library_class):
		super().__setattr__('_library_cls', library_class)

	def on_property_changed(self, name: str, old_value, new_value) -> None:
		if self._library_cls:
			self._library_cls().notify_changed()

	@model_validator(mode="after")
	def _run_custom_validation(self) -> Self:
		self._ignore_changes = True
		try:
			self.post_init_logic()
		finally:
			self._ignore_changes = False
		return self

	@abstractmethod
	def post_init_logic(self) -> None:
		pass

class ApplicationSample(BaseSample):
	title: str = ''
	description: str = ''
	hashtags: list = None

	def post_init_logic(self):
		self.hashtags = [] if self.hashtags is None else list(self.hashtags)

class BookSample(BaseSample):
	title: str = ''
	poster: Pth = None
	annotation: str = ''
	authors: list = None
	pages: int = 0
	status: BookStatus = BookStatus.PLANNING
	rating: float = None
	comment: str = ''
	genres: list = None
	hashtags: list = None

	def post_init_logic(self):
		self.authors = [] if self.authors is None else list(self.authors)
		self.genres = [] if self.genres is None else list(self.genres)
		self.hashtags = [] if self.hashtags is None else list(self.hashtags)

class GameSample(BaseSample):
	title: str = ''
	poster: Pth = None
	description: str = ''
	release_date: date = date.min
	status: GameStatus = GameStatus.PLANNING
	coop_status: GameCoopStatus = GameCoopStatus.UNKNOWN
	rating: float = None
	comment: str = ''
	genres: list = None
	hashtags: list = None

	def post_init_logic(self):
		self.genres = [] if self.genres is None else list(self.genres)
		self.hashtags = [] if self.hashtags is None else list(self.hashtags)

class MedicineSample(BaseSample):
	title: str = ''
	description: str = ''
	medicine_type: MedicineType = MedicineType.OTHER
	effect_size: MedicineEffectSize = MedicineEffectSize.MODERATE
	expiration_date: date = date.min
	is_stock: bool = True
	comment: str = ''
	instruction: str = ''
	hashtags: list = None

	def post_init_logic(self):
		self.hashtags = [] if self.hashtags is None else list(self.hashtags)

class MovieSample(BaseSample):
	title: str = ''
	poster: Pth = None
	description: str = ''
	duration: time = time()
	release_date: date = date.min
	actors: list = None
	directors: list = None
	status: MovieStatus = MovieStatus.PLANNING
	rating: float = None
	comment: str = ''
	genres: list = None
	hashtags: list = None

	def post_init_logic(self):
		self.actors = [] if self.actors is None else list(self.actors)
		self.directors = [] if self.directors is None else list(self.directors)
		self.genres = [] if self.genres is None else list(self.genres)
		self.hashtags = [] if self.hashtags is None else list(self.hashtags)

class RecipeSample(BaseSample):
	title: str = ''
	poster: Pth = None
	ingredients: list = None
	dish_type: DishType = DishType.OTHER
	comment: str = ''
	preparation_steps: str = ''
	preparation_time: time = time()
	hashtags: list = None

	def post_init_logic(self):
		self.ingredients = [] if self.ingredients is None else list(self.ingredients)
		self.hashtags = [] if self.hashtags is None else list(self.hashtags)

class WebsiteSample(BaseSample):
	title: str = ''
	url: str = ''
	description: str = ''
	vpn: bool = False
	hashtags: list = None

	def post_init_logic(self):
		self.hashtags = [] if self.hashtags is None else list(self.hashtags)

class AccountSample(BaseSample):
	company_title: str = ''
	month: Month
	year: int = 0
	is_paid: bool = False
	address: str = ''
	payment_amount: int = 0
	meter: int = None
	dif_meter: int = None

	def post_init_logic(self):
		if self.month == Month.JANUARY:
			prev_month = Month.DECEMBER
			prev_year = self.year - 1
		else:
			prev_month = Month(self.month.value - 1)
			prev_year = self.year

		from Code.Utils.libraries import AccountLibrary
		
		library_instance = AccountLibrary()
		criteria = {'address': self.address, 'company_title': self.company_title, 'year': prev_year, 'month': prev_month}

		past_records = library_instance.find_by_criteria(criteria)

		if past_records and past_records[0].meter is not None:
			self.dif_meter = self.meter - past_records[0].meter
		else:
			self.dif_meter = 0
