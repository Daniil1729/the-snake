from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER_SCREEN = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (168, 228, 160)

# Цвет головы змейки
HEAD_COLOR = (237, 118, 14)

# Скорость движения змейки:
SPEED = 10

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


# Тут опишите все классы игры.
class GameObject:
    """Базовый класс,
    хранит общие свойста игровых обьектов.
    Инициализирует базовые атрибуты объекта,
    задаёт начальную позицию в центре экрана и
    цвет объекта.
    """

    def __init__(self, body_color=BOARD_BACKGROUND_COLOR):
        self.position = CENTER_SCREEN
        self.body_color = body_color

    def draw(self):
        """Заглушка для переопределения в дочерних классах"""
        raise NotImplementedError('Метод реализуется в дочерних классах.')


class Apple(GameObject):
    """Класс для объекта - яблоко.
    Устанавливает цвет и
    генерирует случайную позицию яблока.
    """

    def __init__(self, body_color=APPLE_COLOR):
        super().__init__(body_color)
        self.position = self.randomize_position(occupied_coordinates=set())

    def randomize_position(self, occupied_coordinates):
        """Генерирует случайную позицию яблока в пределах игрового поля.

        Возвращает:
            tuple: координаты (x, y), кратные GRID_SIZE.
        """
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_coordinates:
                return self.position

    def draw(self):
        """Отрисовывает яблоко на игровом поле.

        Яблоко рисуется как закрашенный прямоугольник заданного цвета
        с цветной рамкой по контуру.
        """
        rect = pg.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс для обьекта - змейка.
    Устанвливает длину, позицию в центре экрана,
    начальное направление движения,
    цвет тела и головы.
    """

    def __init__(self, body_color=SNAKE_COLOR, head_color=HEAD_COLOR):
        super().__init__(body_color)
        self.length = 1
        self.positions = [CENTER_SCREEN]
        self.direction = RIGHT
        self.next_direction = None
        self.head_color = head_color

    def update_direction(self):
        """Устанавливает текущее направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку и проверяет,
        на столкновение головы с телом.
        При столкновении вызвает метод reset.
        """
        self.update_direction()

        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction

        new_head = (
            head_x + dir_x * GRID_SIZE,
            head_y + dir_y * GRID_SIZE,
        )

        new_x, new_y = new_head
        new_x = new_x % SCREEN_WIDTH
        new_y = new_y % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions[-1]
            self.positions.pop()

    def draw(self):
        """Отрисовывает змейку на экране:
        тело и голову с отдельным цветом.
        """
        if self.last:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

        for position in self.positions[1:]:
            rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, self.body_color, rect)
            pg.draw.rect(screen, BORDER_COLOR, rect, 1)

        head_rect = pg.Rect(self.get_head_position(), (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.head_color, head_rect)
        pg.draw.rect(screen, HEAD_COLOR, head_rect, 1)

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def reset(self):
        """Сбрасывает состояние змейки: устанавливает,
        начальные параметры и случайное направление.
        """
        self.length = 1
        self.positions = [CENTER_SCREEN]
        self.direction = choice([RIGHT, LEFT, UP, DOWN])


def handle_keys(game_object):
    """Обрабатывает действия пользователя."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Запускает игровой цикл:
    Выполняет:
    1. Инициализирует игровые обьекты(змейка и яблоко).
    2. Запускает цикл:
        - обрабатывает нажание клавиш;
        - обновляет позицию змейки;
        - проверяется съедено ли яблоко;
        - отрисовка змейки и яблока;
        - обновление экрана;
        - установка скорости игры.
    """
    # Инициализация PyGame:
    pg.init()
    # Тут нужно создать экземпляры классов.
    apple = Apple(APPLE_COLOR)
    snake = Snake(SNAKE_COLOR)

    while True:

        handle_keys(snake)
        snake.update_direction()
        snake.move()
        occupied_coordinates = set(snake.positions)

        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            occupied_coordinates = set(snake.positions)
            apple.position = apple.randomize_position(occupied_coordinates)

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.position = apple.randomize_position(occupied_coordinates)

        screen.fill(BOARD_BACKGROUND_COLOR)
        snake.draw()
        apple.draw()
        pg.display.update()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
