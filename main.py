import sys
from pathlib import Path as Pth
from PyQt6.QtWidgets import QApplication
from Code.Logic.runtime import Runtime


if __name__ == "__main__":
	app = QApplication(sys.argv)
	
	runtime = Runtime(work_dir=Pth(__file__).resolve().parent)
	runtime.run()

	app.aboutToQuit.connect(runtime.before_exit)
	app.exec()
