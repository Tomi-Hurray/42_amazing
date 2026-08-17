NAME = a_maze_ing.py

PYTHON = python3
CONFIG = config.txt

SRCS = a_maze_ing.py \
       maze_building.py \
       parse_config.py \
	   print_hex.py \
	   interactive.py

all: run

run:
	$(PYTHON) $(NAME) $(CONFIG)

clean:
	rm -rf __pycache__ *.pyc

fclean: clean
	rm -f output.txt

re: fclean all

.PHONY: all run clean fclean re