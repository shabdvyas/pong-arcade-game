"""Classic Pong with two AI paddles and spin physics."""
import random
from dataclasses import dataclass, field

WIDTH, HEIGHT, PADDLE = 60, 20, 5

@dataclass
class Ball:
    x: float = WIDTH / 2
    y: float = HEIGHT / 2
    vx: float = 1.1
    vy: float = 0.45
    def reset(self, direction, rng):
        self.x, self.y = WIDTH / 2, HEIGHT / 2
        self.vx = direction * rng.uniform(0.9, 1.2)
        self.vy = rng.uniform(-0.6, 0.6)

@dataclass
class Paddle:
    x: int
    y: float = HEIGHT / 2
    speed: float = 0.85
    score: int = 0
    last_move: float = 0.0
    def covers(self, y):
        return abs(y - self.y) <= PADDLE / 2
    def move_towards(self, target):
        delta = max(-self.speed, min(self.speed, target - self.y))
        self.y = max(PADDLE / 2, min(HEIGHT - PADDLE / 2, self.y + delta))
        self.last_move = delta

@dataclass
class Pong:
    seed: int = 3
    target: int = 5
    ball: Ball = field(default_factory=Ball)
    left: Paddle = field(default_factory=lambda: Paddle(1))
    right: Paddle = field(default_factory=lambda: Paddle(WIDTH - 2))
    rally: int = 0
    longest: int = 0
    frames: int = 0
    def __post_init__(self):
        self.rng = random.Random(self.seed)
        self.ball.reset(1, self.rng)
    @property
    def winner(self):
        if self.left.score >= self.target: return "Left"
        if self.right.score >= self.target: return "Right"
        return None
    def ai_target(self, paddle, attacking):
        # Predict where the ball crosses this paddle, with a little error.
        if not attacking:
            return HEIGHT / 2
        t = abs((paddle.x - self.ball.x) / self.ball.vx) if self.ball.vx else 0
        y = self.ball.y + self.ball.vy * t
        while y < 0 or y > HEIGHT:
            y = -y if y < 0 else 2 * HEIGHT - y
        return y + self.rng.uniform(-1.2, 1.2)
    def bounce(self, paddle, direction):
        offset = (self.ball.y - paddle.y) / (PADDLE / 2)
        self.ball.vx = direction * min(2.2, abs(self.ball.vx) * 1.06 + 0.04)
        self.ball.vy = offset * 1.1 + paddle.last_move * 0.35
        self.rally += 1
        self.longest = max(self.longest, self.rally)
    def point(self, scorer, direction):
        scorer.score += 1
        self.rally = 0
        self.ball.reset(direction, self.rng)
    def step(self):
        self.frames += 1
        self.left.move_towards(self.ai_target(self.left, self.ball.vx < 0))
        self.right.move_towards(self.ai_target(self.right, self.ball.vx > 0))
        b = self.ball
        b.x += b.vx; b.y += b.vy
        if b.y <= 0 or b.y >= HEIGHT:
            b.y = max(0.0, min(float(HEIGHT), b.y)); b.vy *= -1
        if b.x <= self.left.x + 1 and b.vx < 0 and self.left.covers(b.y):
            self.bounce(self.left, 1)
        elif b.x >= self.right.x - 1 and b.vx > 0 and self.right.covers(b.y):
            self.bounce(self.right, -1)
        elif b.x < 0:
            self.point(self.right, -1)
        elif b.x > WIDTH:
            self.point(self.left, 1)
    def render(self):
        grid = [[" "] * WIDTH for _ in range(HEIGHT + 1)]
        for p, ch in ((self.left, "|"), (self.right, "|")):
            for dy in range(-PADDLE // 2, PADDLE // 2 + 1):
                grid[int(p.y) + dy][p.x] = ch
        grid[max(0, min(HEIGHT, int(self.ball.y)))][max(0, min(WIDTH - 1, int(self.ball.x)))] = "o"
        return "\n".join("".join(r) for r in grid)

def play(seed=3):
    game = Pong(seed=seed)
    while not game.winner and game.frames < 20000:
        game.step()
    return game

if __name__ == "__main__":
    g = play()
    print(g.render())
    print(f"Winner: {g.winner}  Score: {g.left.score}-{g.right.score}")
    print(f"Frames: {g.frames}  Longest rally: {g.longest} hits")
