# Tetris Game (Python and Pygame)

A classic Tetris clone written in Python with Pygame. It has smooth held-key movement, wall kicks, a next-piece preview, scoring with level progression and a pause and restart system.

## Features

- All seven tetrominoes (I, J, L, O, S, T, Z) on a 10 x 20 grid.
- Rotation for every piece, pre-calculated once for speed, with simple wall kicks so you can rotate next to a wall.
- Next-piece preview box.
- Scoring that rewards clearing several lines at once: 100, 300, 500 or 800 points for 1, 2, 3 or 4 lines, multiplied by your level.
- Levels increase every 10 lines. The fall speed starts at 0.8 seconds per row and gets faster each level, down to a minimum of 0.1 seconds.
- Hold-to-repeat movement with a delay and repeat interval.
- Pause, restart, game-over screen and an on-screen FPS counter. Runs at 60 FPS.

## Controls

| Key | Action |
|---|---|
| Left / Right | Move |
| Up | Rotate |
| Down | Soft drop |
| Space | Hard drop |
| P | Pause or resume |
| R | Restart |

## Run it

Requires Python 3 and Pygame.

```
pip install pygame
python Tetris.py
```

## Project structure

| Part | Role |
|---|---|
| `Tetris` class | Game state: field, pieces, collision, line clearing, scoring and drawing |
| `main()` | Window, input handling, held-key repeat and the game loop |

## Keywords

Tetris, Tetris clone, Python game, Pygame, 2D game development, game loop, collision detection, wall kick, arcade game, beginner game project.

## License

MIT License. See [LICENSE](LICENSE).
