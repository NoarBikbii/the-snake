from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)


KEY_TO_DIRECTION = {
    (UP, pg.K_UP): UP,
    (LEFT, pg.K_UP): UP,
    (RIGHT, pg.K_UP): UP,
    (DOWN, pg.K_DOWN): DOWN,
    (LEFT, pg.K_DOWN): DOWN,
    (RIGHT, pg.K_DOWN): DOWN,
    (UP, pg.K_LEFT): LEFT,
    (DOWN, pg.K_LEFT): LEFT,
    (RIGHT, pg.K_LEFT): LEFT,
    (UP, pg.K_RIGHT): RIGHT,
    (DOWN, pg.K_RIGHT): RIGHT,
    (LEFT, pg.K_RIGHT): RIGHT
}

# Цвета игры:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
# Цвет-отметка: если забыли передать цвет объекту.
DEFAULT_COLOR = (255, 0, 255)

# Скорость движения змейки:
SPEED = 10

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """Базовый класс объектов: хранит позицию и цвет тела."""

    def __init__(self, position=CENTER_POSITION, body_color=DEFAULT_COLOR):
        self.position = position
        self.body_color = body_color

    def draw_rect(self, position, color=None):
        """Рисуем одну ячейку в позиции.
        Если цвет не передан используем цвет объекта.
        """
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color or self.body_color, rect)

    def draw(self):
        """Отрисовка объектов. Предсказание ошибки."""
        raise NotImplementedError(
            f'Метод draw не реализован в классе {self.__class__.__name__}'
        )


class Apple(GameObject):
    """Класс Яблока."""

    def __init__(self, occupied_positions=None, body_color=APPLE_COLOR):
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=None):
        """Случайная позиция яблока."""
        if occupied_positions is None:
            occupied_positions = [CENTER_POSITION]
        while self.position in occupied_positions:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )

    def draw(self):
        """Отрисовка яблока на игровом поле."""
        self.draw_rect(self.position)


class Snake(GameObject):
    """Класс змейки."""

    def __init__(self):
        super().__init__(body_color=SNAKE_COLOR)
        self.length = 1
        self.positions = [self.position]
        self.last = None
        self.direction = choice(DIRECTIONS)
        self.next_direction = None

    def update_direction(self):
        """Направление движений по ходу игры."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def move(self):
        """Перемещение змейки."""
        head_x, head_y = self.get_head_position()
        direction_x, direction_y = self.direction
        head_x = (head_x + direction_x * GRID_SIZE) % SCREEN_WIDTH
        head_y = (head_y + direction_y * GRID_SIZE) % SCREEN_HEIGHT
        self.positions.insert(0, (head_x, head_y))
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Отрисовка головы змейки и стирание хвоста."""
        self.draw_rect(self.get_head_position())
        if self.last:
            self.draw_rect(self.last, BOARD_BACKGROUND_COLOR)

    def reset(self):
        """Сброс змейки в начало."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice(DIRECTIONS)
        self.next_direction = None


def handle_keys(snake):
    """Обрабатывает нажатие клавиш и задаёт новое направление змейки."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        if event.type == pg.KEYDOWN:
            new_direction = KEY_TO_DIRECTION.get((snake.direction, event.key))
            if new_direction:
                snake.next_direction = new_direction


def main():
    """Запуск игрового цикла."""
    pg.init()
    snake = Snake()
    apple = Apple()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)
        elif snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        apple.draw()
        snake.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
