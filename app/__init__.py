"""App package

This package exposes a convenience `main()` wrapper that runs the project's
top-level `main.py` script. This allows callers to do `from app import main`
and then call `main()` to start the application (or use it in tests).
"""
import os
import runpy


def main():
	"""Run the top-level main.py script in this workspace.

	Note: this executes the file as a script (like `python main.py`).
	"""
	root = os.path.dirname(os.path.dirname(__file__))
	main_path = os.path.join(root, "main.py")
	if not os.path.exists(main_path):
		raise FileNotFoundError(f"main.py not found at {main_path}")
	# run as __main__ so relative logic inside main.py behaves like script
	runpy.run_path(main_path, run_name="__main__")
