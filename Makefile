NAME = a_maze_ing.py

PYTHON = python3
CONFIG = config.txt

SRCS = a_maze_ing.py \
       maze_building.py \
       parse_config.py \
	   print_hex.py \
	   interactive.py

all: run

install:
	$(PIP) install flake8 mypy

run:
	$(PYTHON) $(NAME) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(NAME) $(CONFIG)

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

clean:
	rm -rf __pycache__ .mypy_cache *.pyc

fclean: clean
	rm -f output.txt

re: fclean all

.PHONY: all install run debug lint lint-strict clean fclean re