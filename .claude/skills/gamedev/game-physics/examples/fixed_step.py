"""Tiny 2D puzzle token bouncing on a floor. No engine dependencies."""
from dataclasses import dataclass

HZ = 120
NS_PER_SECOND = 1_000_000_000
DT = 1.0 / HZ
GRAVITY = 9.81
RESTITUTION = 0.45
REST_SPEED = 0.15


@dataclass
class Token:
    height: float = 1.0   # Distance from the token's bottom to the floor.
    speed: float = 0.0
    phase: int = 0

    def tick(self) -> None:
        self.speed -= GRAVITY * DT
        self.height += self.speed * DT
        if self.height <= 0:
            self.height = 0
            self.speed = -min(self.speed, 0.0) * RESTITUTION
            if self.speed < REST_SPEED:
                self.speed = 0

    def advance_ns(self, elapsed_ns: int) -> None:
        if not 0 <= elapsed_ns <= 250_000_000:
            raise ValueError("expected a frame between 0 and 250 ms")
        steps, self.phase = divmod(self.phase + elapsed_ns * HZ, NS_PER_SECOND)
        for _ in range(steps):
            self.tick()


def main() -> None:
    steady, alternating = Token(), Token()
    for _ in range(200):
        steady.advance_ns(10_000_000)
    for _ in range(100):
        alternating.advance_ns(4_000_000)
        alternating.advance_ns(16_000_000)
    if steady != alternating or steady.height != 0 or steady.speed != 0:
        raise AssertionError((steady, alternating))
    print("same state after 2 s; resting on floor")


if __name__ == "__main__":
    main()
