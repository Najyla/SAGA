import math
import os
import random

import pygame as pg

IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img') + os.sep
AUDIO_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 'audio'
)

BANNER_FRAMES = 120

_MIDDLE = [
    "######.##### ## #####.######",
    "     #.##### ## #####.#     ",
    "     #.##          ##.#     ",
    "     #.## ###--### ##.#     ",
    "######.## #      # ##.######",
    "      .   #      #   .      ",
    "######.## #      # ##.######",
    "     #.## ######## ##.#     ",
    "     #.##          ##.#     ",
    "     #.## ######## ##.#     ",
    "######.## ######## ##.######",
]

_TOP = {
    1: [
        "#............#",
        "#.####.#####.#",
        "#o####.#####.#",
        "#.####.#####.#",
        "#.............",
        "#.####.##.####",
        "#.####.##.####",
        "#......##....#",
    ],
    2: [
        "#............#",
        "#.###.###.##.#",
        "#o###.###.##.#",
        "#.###.###.##.#",
        "#.............",
        "#.##.#.##.####",
        "#.##.#.##.####",
        "#............#",
    ],
    3: [
        "#............#",
        "#.#.######.#.#",
        "#o#.######.#.#",
        "#.#.######.#.#",
        "#.............",
        "#.###.#.####.#",
        "#.###.#.####.#",
        "#............#",
    ],
    4: [
        "#............#",
        "#.##.###.#.#.#",
        "#o##.###.#.#.#",
        "#.##.###.#.#.#",
        "#.............",
        "#.#.####.#.###",
        "#.#.####.#.###",
        "#............#",
    ],
    5: [
        "#............#",
        "#.#####.####.#",
        "#o#####.####.#",
        "#.#####.####.#",
        "#.............",
        "#.##.#.##.#.##",
        "#.##.#.##.#.##",
        "#......##....#",
    ],
}

_BOTTOM = {
    1: [
        "#............#",
        "#.####.#####.#",
        "#.####.#####.#",
        "#o..##....... ",
        "###.##.##.####",
        "###.##.##.####",
        "#......##....#",
        "#.##########.#",
        "#.##########.#",
        "#.............",
    ],
    2: [
        "#............#",
        "#.###.#.####.#",
        "#.###.#.####.#",
        "#o..#........ ",
        "###.#.##.#####",
        "###.#.##.#####",
        "#............#",
        "#.##########.#",
        "#.##########.#",
        "#.............",
    ],
    3: [
        "#............#",
        "#.##.#####.#.#",
        "#.##.#####.#.#",
        "#o........... ",
        "###.##.##.####",
        "###.##.##.####",
        "#......##....#",
        "#.##########.#",
        "#.##########.#",
        "#.............",
    ],
    4: [
        "#............#",
        "#.####.#####.#",
        "#.####.#####.#",
        "#o..##....... ",
        "###.##.##.####",
        "###.##.##.####",
        "#............#",
        "#.##.####.##.#",
        "#.##.####.##.#",
        "#.............",
    ],
    5: [
        "#............#",
        "#.#####.####.#",
        "#.#####.####.#",
        "#o........... ",
        "###.##.##.####",
        "###.##.##.####",
        "#............#",
        "#.###.####.#.#",
        "#.###.####.#.#",
        "#.............",
    ],
}

LEVELS = [
    {"top": 1, "bottom": 1, "color": (25, 25, 255),  "harmless_ticks": 16, "chase_radius": 10},
    {"top": 2, "bottom": 2, "color": (0, 150, 80),   "harmless_ticks": 14, "chase_radius": 11},
    {"top": 3, "bottom": 3, "color": (160, 32, 240), "harmless_ticks": 12, "chase_radius": 12},
    {"top": 4, "bottom": 4, "color": (230, 120, 0),  "harmless_ticks": 10, "chase_radius": 13},
    {"top": 5, "bottom": 5, "color": (0, 170, 200),  "harmless_ticks": 8,  "chase_radius": 14},
    {"top": 3, "bottom": 4, "color": (220, 30, 90),  "harmless_ticks": 6,  "chase_radius": 15},
]


def _mirror(half):
    return list(half + half[::-1])


def build_map(level_index):
    cfg = LEVELS[level_index]
    rows = [list("#" * 28)]
    rows += [_mirror(h) for h in _TOP[cfg["top"]]]
    rows += [list(r) for r in _MIDDLE]
    rows += [_mirror(h) for h in _BOTTOM[cfg["bottom"]]]
    rows.append(list("#" * 28))
    return rows


def build_neon_paths(game_map, inset=0.08, corner=0.22, arc_points=5):
    rows = len(game_map)
    cols = len(game_map[0])
    sub_w, sub_h = 55, 61
    max_x, max_y = sub_w * 0.5, sub_h * 0.5

    def is_open(tx, ty):
        return 0 <= tx < cols and 0 <= ty < rows and game_map[ty][tx] != '#'

    def span(i):
        k = i // 2
        return (k,) if i % 2 == 0 else (k, k + 1)

    cache = {}

    def is_free(i, j):
        if i < 0 or j < 0 or i >= sub_w or j >= sub_h:
            return True
        key = (i, j)
        if key not in cache:
            cache[key] = any(is_open(x, y) for x in span(i) for y in span(j))
        return cache[key]

    edges = {}

    def add_edge(a, b):
        edges.setdefault(a, []).append(b)

    for j in range(sub_h):
        for i in range(sub_w):
            if is_free(i, j):
                continue
            if is_free(i, j - 1):
                add_edge((i, j), (i + 1, j))
            if is_free(i + 1, j):
                add_edge((i + 1, j), (i + 1, j + 1))
            if is_free(i, j + 1):
                add_edge((i + 1, j + 1), (i, j + 1))
            if is_free(i - 1, j):
                add_edge((i, j + 1), (i, j))

    loops = []
    while edges:
        start = next(iter(edges))
        loop = [start]
        cur = start
        prev = None
        while True:
            outs = edges[cur]
            if len(outs) == 1 or prev is None:
                nxt = outs.pop(0)
            else:
                d = (cur[0] - prev[0], cur[1] - prev[1])

                def turn(o):
                    return d[0] * (o[1] - cur[1]) - d[1] * (o[0] - cur[0])

                nxt = max(outs, key=turn)
                outs.remove(nxt)
            if not outs:
                del edges[cur]
            prev, cur = cur, nxt
            if cur == start:
                break
            loop.append(cur)
        loops.append(loop)

    def corners_only(loop):
        n = len(loop)
        result = []
        for k in range(n):
            p, c, q = loop[k - 1], loop[k], loop[(k + 1) % n]
            if (c[0] - p[0]) * (q[1] - c[1]) - (c[1] - p[1]) * (q[0] - c[0]) != 0:
                result.append(c)
        return result

    def to_tiles(point):
        x, y = point[0] * 0.5, point[1] * 0.5
        if x <= 0:
            x = inset
        elif x >= max_x:
            x = max_x - inset
        if y <= 0:
            y = inset
        elif y >= max_y:
            y = max_y - inset
        return (x, y)

    def rounded(poly):
        n = len(poly)
        out = []
        for k in range(n):
            p, c, q = poly[k - 1], poly[k], poly[(k + 1) % n]
            len_p = math.hypot(p[0] - c[0], p[1] - c[1])
            len_q = math.hypot(q[0] - c[0], q[1] - c[1])
            r = min(corner, len_p / 2, len_q / 2)
            a = (c[0] + (p[0] - c[0]) * r / len_p, c[1] + (p[1] - c[1]) * r / len_p)
            b = (c[0] + (q[0] - c[0]) * r / len_q, c[1] + (q[1] - c[1]) * r / len_q)
            for t in range(arc_points + 1):
                u = t / arc_points
                out.append((
                    (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0],
                    (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1],
                ))
        return out

    paths = []
    for loop in loops:
        poly = [to_tiles(p) for p in corners_only(loop)]
        if len(poly) >= 3:
            paths.append(rounded(poly))

    door_cells = [(x, y) for y, row in enumerate(game_map) for x, c in enumerate(row) if c == '-']
    door = None
    if door_cells:
        xs = [x for x, _ in door_cells]
        door = (min(xs) - 0.5, door_cells[0][1] + 0.25, max(xs) + 1.0)

    return paths, door


def draw_polyline(surface, color, points, width, closed=True):
    count = len(points)
    last = count if closed else count - 1
    for i in range(last):
        pg.draw.line(surface, color, points[i], points[(i + 1) % count], width)
    if width >= 3:
        radius = width // 2
        for point in points:
            pg.draw.circle(surface, color, point, radius)


def enable_dpi_awareness():
    if os.name != 'nt':
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def auto_scale(max_scale=26, min_scale=10):
    info = pg.display.Info()
    screen_w = info.current_w if info.current_w > 0 else 1366
    screen_h = info.current_h if info.current_h > 0 else 768
    usable_h = screen_h - 120
    usable_w = screen_w - 40
    scale = int(min(usable_h / 38.2, usable_w / 27.5))
    return max(min_scale, min(max_scale, scale))


class PacMan:
    def __init__(self, scale=None):
        pg.display.init()
        if scale is None:
            scale = auto_scale()
        self.scale = scale
        self.maze_offset_y = int(round(scale * 3.2))

        self.white = (255, 255, 255)
        self.black = (  0,   0,   0)
        self.blue  = ( 25,  25, 255)

        os.environ.setdefault('SDL_VIDEO_CENTERED', '1')
        self.window = pg.display.set_mode((int(round(scale * 27.5)), int(round(scale * 38.2))))
        pg.display.set_caption('Pac-Man')

        pg.font.init()
        self.font = pg.font.SysFont("Courier New", scale * 2, bold=True)
        self.hud_font = pg.font.SysFont("Courier New", max(14, int(scale * 1.35)), bold=True)

        self.clock = pg.time.Clock()
        self.audio_enabled = False
        self.sounds = {}
        self.audio_channels = {}

        try:
            pg.mixer.init()
            pg.mixer.set_num_channels(8)

            self.audio_enabled = True

            self.audio_channels = {
                'ambience': pg.mixer.Channel(0),
                'effects': pg.mixer.Channel(1),
                'music': pg.mixer.Channel(2),
            }

            audio_files = {
                'siren': 'siren_loop.flac',
                'eatghost': 'pacman_eatghost.wav',
                'intermission': 'pacman_intermission.wav',
                'eatfruit': 'pacman_eatfruit.wav',
                'intro': 'pacman_intro.mp3',
                'death': 'pacman_death.mp3',
                'waka': 'waka_waka.mp3',
            }

            volumes = {
                'siren': 0.2,
                'waka': 0.45,
                'eatghost': 0.7,
                'eatfruit': 0.7,
                'intro': 0.6,
                'death': 0.7,
                'intermission': 0.6,
            }

            for name, filename in audio_files.items():
                path = os.path.join(AUDIO_DIR, filename)
                try:
                    sound = pg.mixer.Sound(path)
                    sound.set_volume(volumes.get(name, 1.0))
                    self.sounds[name] = sound
                except pg.error as e:
                    print(f'Erro ao carregar {filename}: {e}')
        except pg.error as e:
            print(f'Audio desativado: {e}')

        self.sprite_frame = 0
        self.sprite_speed = 2
        self.anim_tick = 0
        self.pac_idx = 2

        self.score = 0
        self.high_score = 0
        self.lives = 5
        self.end_game = False
        self.game_won = False
        self.harmless_mode = False
        self.harmless_mode_timer = 0
        self.harmless_mode_ghost_blue   = False
        self.harmless_mode_ghost_orange = False
        self.harmless_mode_ghost_pink   = False
        self.harmless_mode_ghost_red    = False

        self.pac_man_pos            = [self.scale * 13.1, self.scale * 22.6]
        self.pac_man_direction      = [self.scale / 16, 0]
        self.pac_man_next_direction = [self.scale / 16, 0]

        self.ghost_blue_pos   = [self.scale * 12, self.scale * 13]
        self.ghost_orange_pos = [self.scale * 12, self.scale * 14.5]
        self.ghost_pink_pos   = [self.scale * 14, self.scale * 13]
        self.ghost_red_pos    = [self.scale * 14, self.scale * 14.5]
        self.ghost_blue_direction   = [0, 0]
        self.ghost_orange_direction = [0, 0]
        self.ghost_pink_direction   = [0, 0]
        self.ghost_red_direction    = [0, 0]
        self.ghost_blue_next_direction   = [0, 0]
        self.ghost_orange_next_direction = [0, 0]
        self.ghost_pink_next_direction   = [0, 0]
        self.ghost_red_next_direction    = [0, 0]
        self.distance_ghost_blue_to_pac_man   = self.distance_ghost_to_pac_man(self.ghost_blue_pos)
        self.distance_ghost_orange_to_pac_man = self.distance_ghost_to_pac_man(self.ghost_orange_pos)
        self.distance_ghost_pink_to_pac_man   = self.distance_ghost_to_pac_man(self.ghost_pink_pos)
        self.distance_ghost_red_to_pac_man    = self.distance_ghost_to_pac_man(self.ghost_red_pos)
        self.reset_ghost_facing()

        self.sprite_size = (int(round(self.scale * 1.3)), int(round(self.scale * 1.3)))

        pac_frames = [self.load_sprite(f'Pac_Man_{n}.png') for n in range(1, 18)]
        self.pac_rot = {
            'right': pac_frames,
            'down':  [pg.transform.rotate(f, -90) for f in pac_frames],
            'left':  [pg.transform.flip(f, True, False) for f in pac_frames],
            'up':    [pg.transform.rotate(f, 90) for f in pac_frames],
        }

        life_size = max(12, int(round(self.scale * 1.15)))
        self.life_icon = pg.transform.smoothscale(self.pac_rot['left'][2], (life_size, life_size))

        self.ghost_sprites = {}
        for color in ('Blue', 'Orange', 'Pink', 'Red'):
            base = [self.load_sprite(f'{color}_Ghost_Down_Right_{n}.png') for n in (0, 1)]
            table = {}
            for v in ('Up', 'Down'):
                for h in ('Left', 'Right'):
                    frames = [self.load_sprite(f'{color}_Ghost_{v}_{h}_{n}.png', required=False) for n in (0, 1)]
                    table[(v, h)] = frames if all(f is not None for f in frames) else base
            self.ghost_sprites[color.lower()] = table

        self.ghost_harmless = [self.load_sprite(f'Harmless_Ghost_{n}.png') for n in (0, 1)]

        self.load_level(0)
        self.play_audio('intro', channel='music')

    def load_sprite(self, filename, required=True):
        path = IMG_DIR + filename
        if not required and not os.path.exists(path):
            return None
        image = pg.image.load(path).convert_alpha()
        return pg.transform.scale(image, self.sprite_size)

    def play_audio(self, name, channel='effects', loops=0):
        if not self.audio_enabled:
            return
        sound = self.sounds.get(name)
        if sound:
            self.audio_channels[channel].play(sound, loops=loops)

    def update_game_audio(self):
        if not self.audio_enabled or self.end_game or self.game_won:
            return
        music = self.audio_channels['music']
        ambience = self.audio_channels['ambience']
        if not music.get_busy() and not ambience.get_busy():
            if 'siren' in self.sounds:
                ambience.play(self.sounds['siren'], loops=-1)

    def stop_game_audio(self):
        if not self.audio_enabled:
            return
        for channel in self.audio_channels.values():
            channel.stop()

    def load_level(self, index):
        config = LEVELS[index]
        self.level = index
        self.map = build_map(index)
        self.wall_color = config["color"]
        self.harmless_ticks = config["harmless_ticks"]
        self.chase_radius = config["chase_radius"]
        self.level_banner = BANNER_FRAMES

        self.walls = set()
        self.dots = set()
        self.pellets = set()
        for y, row in enumerate(self.map):
            for x, cell in enumerate(row):
                if cell == '#' or cell == '-':
                    self.walls.add((x, y))
                elif cell == '.':
                    self.dots.add((x, y))
                elif cell == 'o':
                    self.pellets.add((x, y))

        self.build_maze_surface()

    def build_maze_surface(self):
        s = self.scale
        width = self.window.get_width()
        maze_h = int(round(s * 31.2))
        paths, door = build_neon_paths(self.map)
        line_w = max(2, int(round(s * 0.12)))
        pixel_paths = [[(x * s, y * s) for x, y in path] for path in paths]

        core = pg.Surface((width, maze_h), 0, 32)
        core.fill(self.black)
        for points in pixel_paths:
            draw_polyline(core, self.wall_color, points, line_w)
        if door:
            x0, y0, x1 = door
            pg.draw.line(core, (255, 184, 222), (x0 * s, y0 * s), (x1 * s, y0 * s), line_w + 1)

        surface = core.copy()
        for divisor in (4, 8):
            small = pg.transform.smoothscale(core, (max(1, width // divisor), max(1, maze_h // divisor)))
            glow = pg.transform.smoothscale(small, (width, maze_h))
            surface.blit(glow, (0, 0), special_flags=pg.BLEND_RGB_ADD)

        highlight = tuple(int(c + (255 - c) * 0.6) for c in self.wall_color)
        for points in pixel_paths:
            draw_polyline(surface, highlight, points, max(1, line_w // 3))

        self.maze_surface = surface.convert()

    def reset_ghost_facing(self):
        self.ghost_facing = {
            'blue':   ['Down', 'Right'],
            'orange': ['Down', 'Right'],
            'pink':   ['Down', 'Right'],
            'red':    ['Down', 'Right'],
        }

    def update_facing(self, color, direction):
        facing = self.ghost_facing[color]
        if direction[0] < 0:
            facing[1] = 'Left'
        elif direction[0] > 0:
            facing[1] = 'Right'
        if direction[1] < 0:
            facing[0] = 'Up'
        elif direction[1] > 0:
            facing[0] = 'Down'

    def reset_round(self):
        self.end_game = False
        self.harmless_mode = False
        self.harmless_mode_timer = 0
        self.harmless_mode_ghost_blue   = False
        self.harmless_mode_ghost_orange = False
        self.harmless_mode_ghost_pink   = False
        self.harmless_mode_ghost_red    = False
        self.pac_man_pos            = [self.scale * 13.1, self.scale * 22.6]
        self.pac_man_direction      = [self.scale / 16, 0]
        self.pac_man_next_direction = [self.scale / 16, 0]
        self.ghost_blue_pos   = [self.scale * 12, self.scale * 13]
        self.ghost_orange_pos = [self.scale * 12, self.scale * 14.5]
        self.ghost_pink_pos   = [self.scale * 14, self.scale * 13]
        self.ghost_red_pos    = [self.scale * 14, self.scale * 14.5]
        self.ghost_blue_direction   = [0, 0]
        self.ghost_orange_direction = [0, 0]
        self.ghost_pink_direction   = [0, 0]
        self.ghost_red_direction    = [0, 0]
        self.ghost_blue_next_direction   = [0, 0]
        self.ghost_orange_next_direction = [0, 0]
        self.ghost_pink_next_direction   = [0, 0]
        self.ghost_red_next_direction    = [0, 0]
        self.distance_ghost_blue_to_pac_man   = self.distance_ghost_to_pac_man(self.ghost_blue_pos)
        self.distance_ghost_orange_to_pac_man = self.distance_ghost_to_pac_man(self.ghost_orange_pos)
        self.distance_ghost_pink_to_pac_man   = self.distance_ghost_to_pac_man(self.ghost_pink_pos)
        self.distance_ghost_red_to_pac_man    = self.distance_ghost_to_pac_man(self.ghost_red_pos)
        self.reset_ghost_facing()
        self.sprite_speed = 2

    def clear_window(self):
        pg.draw.rect(self.window, self.black, (0, 0, self.window.get_width(), self.window.get_height()))

    def move(self, key):
        if key == 'r':
            self.stop_game_audio()
            self.restart()
        elif key == 'w' or key == 'up':
            if self.pac_man_direction[0] == 0 and self.pac_man_direction[1] > 0:
                self.pac_man_direction[0] = 0
                self.pac_man_direction[1] = -self.scale / 16
                self.pac_man_next_direction[0] = 0
                self.pac_man_next_direction[1] = -self.scale / 16
            elif self.pac_man_direction[0] != 0 and self.pac_man_direction[1] == 0:
                self.pac_man_next_direction[0] = 0
                self.pac_man_next_direction[1] = -self.scale / 16
        elif key == 'a' or key == 'left':
            if self.pac_man_direction[0] > 0 and self.pac_man_direction[1] == 0:
                self.pac_man_direction[0] = -self.scale / 16
                self.pac_man_direction[1] = 0
                self.pac_man_next_direction[0] = -self.scale / 16
                self.pac_man_next_direction[1] = 0
            elif self.pac_man_direction[0] == 0 and self.pac_man_direction[1] != 0:
                self.pac_man_next_direction[0] = -self.scale / 16
                self.pac_man_next_direction[1] = 0
        elif key == 's' or key == 'down':
            if self.pac_man_direction[0] == 0 and self.pac_man_direction[1] < 0:
                self.pac_man_direction[0] = 0
                self.pac_man_direction[1] = self.scale / 16
                self.pac_man_next_direction[0] = 0
                self.pac_man_next_direction[1] = self.scale / 16
            elif self.pac_man_direction[0] != 0 and self.pac_man_direction[1] == 0:
                self.pac_man_next_direction[0] = 0
                self.pac_man_next_direction[1] = self.scale / 16
        elif key == 'd' or key == 'right':
            if self.pac_man_direction[0] < 0 and self.pac_man_direction[1] == 0:
                self.pac_man_direction[0] = self.scale / 16
                self.pac_man_direction[1] = 0
                self.pac_man_next_direction[0] = self.scale / 16
                self.pac_man_next_direction[1] = 0
            elif self.pac_man_direction[0] == 0 and self.pac_man_direction[1] != 0:
                self.pac_man_next_direction[0] = self.scale / 16
                self.pac_man_next_direction[1] = 0

    def board(self):
        self.window.blit(self.maze_surface, (0, self.maze_offset_y))
        s = self.scale
        oy = self.maze_offset_y
        dot_radius = max(2, int(round(s / 5)))
        for x, y in self.dots:
            pg.draw.circle(self.window, self.white, (int(x * s + s / 4), int(oy + y * s + s / 4)), dot_radius)
        if (pg.time.get_ticks() // 250) % 2 == 0:
            pellet_radius = int(round(s / 2))
            for x, y in self.pellets:
                pg.draw.circle(self.window, self.white, (int(x * s + s / 4), int(oy + y * s + s / 4)), pellet_radius)

    def animation_step(self):
        self.anim_tick += 1
        if self.sprite_frame == 60:
            self.sprite_frame = 0
        else:
            self.sprite_frame += self.sprite_speed

    def direction_key(self, direction):
        x_dir, y_dir = direction[0], direction[1]
        if x_dir == 0 and y_dir > 0:
            return 'down'
        elif x_dir < 0 and y_dir == 0:
            return 'left'
        elif x_dir == 0 and y_dir < 0:
            return 'up'
        return 'right'

    def nearby_walls(self, position):
        s = self.scale
        tx = int((position[0] + s * 0.65) // s)
        ty = int((position[1] + s * 0.65) // s)
        walls = self.walls
        return [(x, y) for y in range(ty - 3, ty + 4) for x in range(tx - 3, tx + 4) if (x, y) in walls]

    def wall_hit(self, wall_x, wall_y, position):
        s = self.scale
        x_wall = (wall_x * s) - (s * 0.65)
        y_wall = (wall_y * s) - (s * 0.65)
        wall_size = s * 1.85
        x_agent = position[0] + (s * 0.65)
        y_agent = position[1] + (s * 0.65)
        return x_wall <= x_agent <= x_wall + wall_size and y_wall <= y_agent <= y_wall + wall_size

    def collider(self, position, direction):
        if not self.end_game:
            position[0] += direction[0]
            position[1] += direction[1]
            for wall_x, wall_y in self.nearby_walls(position):
                if self.wall_hit(wall_x, wall_y, position):
                    position[0] -= direction[0]
                    position[1] -= direction[1]

        return position

    def turning_corner(self, position, direction, next_direction):
        shifted = [position[0] + next_direction[0] * 16, position[1] + next_direction[1] * 16]
        turned_corner = True
        for wall_x, wall_y in self.nearby_walls(shifted):
            if self.wall_hit(wall_x, wall_y, shifted):
                turned_corner = False
                break
        if turned_corner:
            direction[0] = next_direction[0]
            direction[1] = next_direction[1]

        return direction, next_direction

    def collect_dots(self):
        s = self.scale
        x_pac_man = self.pac_man_pos[0] + (s * 0.65)
        y_pac_man = self.pac_man_pos[1] + (s * 0.65)
        tx = int(x_pac_man // s)
        ty = int(y_pac_man // s)
        for y in range(ty - 2, ty + 3):
            for x in range(tx - 2, tx + 3):
                cell = (x, y)
                if cell in self.dots:
                    x_dot = (x * s) + (s / 4)
                    y_dot = (y * s) + (s / 4)
                    radius = s / 5
                    if x_dot - radius <= x_pac_man <= x_dot + radius and y_dot - radius <= y_pac_man <= y_dot + radius:
                        self.dots.discard(cell)
                        self.map[y][x] = ' '
                        self.score += 1
                        self.play_audio('waka')
                elif cell in self.pellets:
                    x_dot = (x * s) + (s / 4)
                    y_dot = (y * s) + (s / 4)
                    radius = s / 2
                    if x_dot - radius <= x_pac_man <= x_dot + radius and y_dot - radius <= y_pac_man <= y_dot + radius:
                        self.pellets.discard(cell)
                        self.map[y][x] = ' '
                        self.score += 5
                        self.play_audio('eatfruit')
                        self.harmless_mode = True
                        self.harmless_mode_timer = 0
                        self.harmless_mode_ghost_blue   = True
                        self.harmless_mode_ghost_orange = True
                        self.harmless_mode_ghost_pink   = True
                        self.harmless_mode_ghost_red    = True

    def pacman_tunnel(self, position):
        x_pos = position[0]
        y_pos = position[1]
        if position[0] >= self.scale * 27.5:
            x_pos = 0 - (self.scale * 1.3)
        elif position[0] <= -(self.scale * 1.3):
            x_pos = self.scale * 27.5
        return [x_pos, y_pos]

    def player(self):
        old_x, old_y = self.pac_man_pos[0], self.pac_man_pos[1]
        self.pac_man_direction, self.pac_man_next_direction = self.turning_corner(self.pac_man_pos, self.pac_man_direction, self.pac_man_next_direction)
        self.pac_man_pos = self.collider(self.pac_man_pos, self.pac_man_direction)
        self.pac_man_pos = self.pacman_tunnel(self.pac_man_pos)
        x = round(self.pac_man_pos[0])
        y = round(self.maze_offset_y + self.pac_man_pos[1])
        moved = self.pac_man_pos[0] != old_x or self.pac_man_pos[1] != old_y
        sprites = self.pac_rot[self.direction_key(self.pac_man_direction)]

        if self.end_game:
            step = min(11, max(0, (self.sprite_frame - 1) // 5))
            self.window.blit(sprites[5 + step], (x, y))
        else:
            if moved:
                self.pac_idx = (1, 2, 3, 4, 5, 4, 3, 2)[(self.anim_tick // 2) % 8] - 1
            self.window.blit(sprites[self.pac_idx], (x, y))

    def ghost_render(self, color, position):
        x = round(position[0])
        y = round(self.maze_offset_y + position[1])
        if color == 'harmless':
            frames = self.ghost_harmless
        else:
            vertical, horizontal = self.ghost_facing[color]
            frames = self.ghost_sprites[color][(vertical, horizontal)]
        self.window.blit(frames[(self.anim_tick // 6) % 2], (x, y))

    def random_direction_for_ghost(self):
        move_up_or_sideways = random.randint(0, 1)
        x_direction = random.randint(0, 1)
        y_direction = random.randint(0, 1)
        if move_up_or_sideways == 0:
            return [-self.scale / 16, 0] if x_direction == 0 else [self.scale / 16, 0]
        return [0, -self.scale / 16] if y_direction == 0 else [0, self.scale / 16]

    def random_next_direction_for_ghost(self, direction):
        new_direction = [0, 0]
        if direction[0] != 0:
            new_direction[1] = -self.scale / 16 if random.randint(0, 1) == 0 else self.scale / 16
        elif direction[1] != 0:
            new_direction[0] = -self.scale / 16 if random.randint(0, 1) == 0 else self.scale / 16
        return new_direction

    def distance_ghost_to_pac_man(self, ghost_pos):
        ghost_x = ghost_pos[0] + (self.scale * 0.65)
        ghost_y = ghost_pos[1] + (self.scale * 0.65)
        pac_man_x = self.pac_man_pos[0] + (self.scale * 0.65)
        pac_man_y = self.pac_man_pos[1] + (self.scale * 0.65)
        delta_x = (ghost_x - pac_man_x) ** 2
        delta_y = (ghost_y - pac_man_y) ** 2
        return (delta_x + delta_y) ** 0.5

    def direction_ghost_to_pac_man(self, position, direction):
        new_direction = [0, 0]
        delta_x = position[0] - self.pac_man_pos[0]
        delta_y = position[1] - self.pac_man_pos[1]
        if direction[1] != 0:
            new_direction[0] = self.scale / 16 if delta_x <= 0 else -self.scale / 16
        if direction[0] != 0:
            new_direction[1] = self.scale / 16 if delta_y <= 0 else -self.scale / 16
        return new_direction

    def direction_harmless_ghost_to_pac_man(self, position, direction):
        new_direction = [0, 0]
        delta_x = position[0] - self.pac_man_pos[0]
        delta_y = position[1] - self.pac_man_pos[1]
        if direction[1] != 0:
            new_direction[0] = -self.scale / 16 if delta_x <= 0 else self.scale / 16
        if direction[0] != 0:
            new_direction[1] = -self.scale / 16 if delta_y <= 0 else self.scale / 16
        return new_direction

    def new_random_direction_for_ghost(self, position, direction):
        new_direction = [0, 0]
        pos = [position[0], position[1]]

        if direction[0] != 0:
            new_direction[1] = -self.scale / 8 if random.randint(0, 1) == 0 else self.scale / 8
        elif direction[1] != 0:
            new_direction[0] = -self.scale / 8 if random.randint(0, 1) == 0 else self.scale / 8

        new_position = self.collider(pos, new_direction)

        if position == new_position:
            new_direction[0] *= -1
            new_direction[1] *= -1
            new_position = self.collider(pos, new_direction)

        new_direction[0] /= 2
        new_direction[1] /= 2

        return new_position, new_direction

    def ghost_intelligence(self, ghost_pos, ghost_direction, ghost_next_direction, distance_ghost_to_pac_man, harmless_ghost_mode):
        start_pos = [ghost_pos[0], ghost_pos[1]]
        distance = self.distance_ghost_to_pac_man(ghost_pos)
        if distance <= self.scale * self.chase_radius:
            if harmless_ghost_mode:
                ghost_next_direction = self.direction_harmless_ghost_to_pac_man(ghost_pos, ghost_direction)
            else:
                ghost_next_direction = self.direction_ghost_to_pac_man(ghost_pos, ghost_direction)
            ghost_direction, ghost_next_direction = self.turning_corner(ghost_pos, ghost_direction, ghost_next_direction)
        if ghost_direction == ghost_next_direction:
            if harmless_ghost_mode:
                ghost_next_direction = self.direction_harmless_ghost_to_pac_man(ghost_pos, ghost_direction)
            else:
                ghost_next_direction = self.direction_ghost_to_pac_man(ghost_pos, ghost_direction)
            ghost_pos = self.collider(ghost_pos, ghost_direction)
        ghost_pos = self.pacman_tunnel(ghost_pos)
        ghost_pos = self.collider(ghost_pos, ghost_direction)
        if start_pos == ghost_pos:
            ghost_pos, ghost_direction = self.new_random_direction_for_ghost(ghost_pos, ghost_direction)
        updated_distance = self.distance_ghost_to_pac_man(ghost_pos)
        return ghost_pos, ghost_direction, ghost_next_direction, updated_distance

    def ghost(self):
        if self.ghost_blue_pos != [self.scale * 12, self.scale * 13]:
            self.ghost_blue_pos, self.ghost_blue_direction, self.ghost_blue_next_direction, self.distance_ghost_blue_to_pac_man = self.ghost_intelligence(
                self.ghost_blue_pos, self.ghost_blue_direction, self.ghost_blue_next_direction, self.distance_ghost_blue_to_pac_man, self.harmless_mode_ghost_blue
            )
            self.update_facing('blue', self.ghost_blue_direction)
        if self.ghost_orange_pos != [self.scale * 12, self.scale * 14.5]:
            self.ghost_orange_pos, self.ghost_orange_direction, self.ghost_orange_next_direction, self.distance_ghost_orange_to_pac_man = self.ghost_intelligence(
                self.ghost_orange_pos, self.ghost_orange_direction, self.ghost_orange_next_direction, self.distance_ghost_orange_to_pac_man, self.harmless_mode_ghost_orange
            )
            self.update_facing('orange', self.ghost_orange_direction)
        if self.ghost_pink_pos != [self.scale * 14, self.scale * 13]:
            self.ghost_pink_pos, self.ghost_pink_direction, self.ghost_pink_next_direction, self.distance_ghost_pink_to_pac_man = self.ghost_intelligence(
                self.ghost_pink_pos, self.ghost_pink_direction, self.ghost_pink_next_direction, self.distance_ghost_pink_to_pac_man, self.harmless_mode_ghost_pink
            )
            self.update_facing('pink', self.ghost_pink_direction)
        if self.ghost_red_pos != [self.scale * 14, self.scale * 14.5]:
            self.ghost_red_pos, self.ghost_red_direction, self.ghost_red_next_direction, self.distance_ghost_red_to_pac_man = self.ghost_intelligence(
                self.ghost_red_pos, self.ghost_red_direction, self.ghost_red_next_direction, self.distance_ghost_red_to_pac_man, self.harmless_mode_ghost_red
            )
            self.update_facing('red', self.ghost_red_direction)

    def moving_ghost_into_the_game(self, color):
        if color == 'blue':
            self.ghost_blue_pos = [self.scale * 13.1, self.scale * 10.6]
            self.ghost_blue_direction = self.random_direction_for_ghost()
            self.ghost_blue_next_direction = self.random_next_direction_for_ghost(self.ghost_blue_direction)
        elif color == 'orange':
            self.ghost_orange_pos = [self.scale * 13.1, self.scale * 10.6]
            self.ghost_orange_direction = self.random_direction_for_ghost()
            self.ghost_orange_next_direction = self.random_next_direction_for_ghost(self.ghost_orange_direction)
        elif color == 'pink':
            self.ghost_pink_pos = [self.scale * 13.1, self.scale * 10.6]
            self.ghost_pink_direction = self.random_direction_for_ghost()
            self.ghost_pink_next_direction = self.random_next_direction_for_ghost(self.ghost_pink_direction)
        elif color == 'red':
            self.ghost_red_pos = [self.scale * 13.1, self.scale * 10.6]
            self.ghost_red_direction = self.random_direction_for_ghost()
            self.ghost_red_next_direction = self.random_next_direction_for_ghost(self.ghost_red_direction)

    def harmless_blink(self):
        remaining = self.harmless_ticks - self.harmless_mode_timer
        return self.harmless_mode and remaining <= 3 and (self.anim_tick // 8) % 2 == 0

    def ghost_manager(self):
        if self.harmless_mode:
            if self.sprite_frame == 60:
                self.harmless_mode_timer += 1
            if self.harmless_mode_timer >= self.harmless_ticks:
                self.harmless_mode = False
                self.harmless_mode_ghost_blue   = False
                self.harmless_mode_ghost_orange = False
                self.harmless_mode_ghost_pink   = False
                self.harmless_mode_ghost_red    = False
                self.harmless_mode_timer = 0

        blink = self.harmless_blink()
        for color, position, scared in (
            ('blue',   self.ghost_blue_pos,   self.harmless_mode_ghost_blue),
            ('orange', self.ghost_orange_pos, self.harmless_mode_ghost_orange),
            ('pink',   self.ghost_pink_pos,   self.harmless_mode_ghost_pink),
            ('red',    self.ghost_red_pos,    self.harmless_mode_ghost_red),
        ):
            if scared and not blink:
                self.ghost_render('harmless', position)
            else:
                self.ghost_render(color, position)

        if self.sprite_frame == 60:
            if self.ghost_blue_pos == [self.scale * 12, self.scale * 13]:
                self.moving_ghost_into_the_game('blue')
            elif self.ghost_orange_pos == [self.scale * 12, self.scale * 14.5]:
                self.moving_ghost_into_the_game('orange')
            elif self.ghost_pink_pos == [self.scale * 14, self.scale * 13]:
                self.moving_ghost_into_the_game('pink')
            elif self.ghost_red_pos == [self.scale * 14, self.scale * 14.5]:
                self.moving_ghost_into_the_game('red')

    def ghost_and_pacman_collider(self):
        if self.distance_ghost_blue_to_pac_man <= (self.scale * 1.1):
            if self.harmless_mode_ghost_blue:
                self.ghost_blue_pos = [self.scale * 12, self.scale * 13]
                self.harmless_mode_ghost_blue = False
                self.distance_ghost_blue_to_pac_man = self.distance_ghost_to_pac_man(self.ghost_blue_pos)
                self.score += 10
                self.play_audio('eatghost')
            else:
                if not self.end_game:
                    self.sprite_frame = 0
                    self.sprite_speed = 1
                    self.lives -= 1
                    self.stop_game_audio()
                    self.play_audio('death', channel='music')
                self.end_game = True
        elif self.distance_ghost_orange_to_pac_man <= (self.scale * 1.1):
            if self.harmless_mode_ghost_orange:
                self.ghost_orange_pos = [self.scale * 12, self.scale * 14.5]
                self.harmless_mode_ghost_orange = False
                self.distance_ghost_orange_to_pac_man = self.distance_ghost_to_pac_man(self.ghost_orange_pos)
                self.score += 10
                self.play_audio('eatghost')
            else:
                if not self.end_game:
                    self.sprite_frame = 0
                    self.sprite_speed = 1
                    self.lives -= 1
                    self.stop_game_audio()
                    self.play_audio('death', channel='music')
                self.end_game = True
        elif self.distance_ghost_pink_to_pac_man <= (self.scale * 1.1):
            if self.harmless_mode_ghost_pink:
                self.ghost_pink_pos = [self.scale * 14, self.scale * 13]
                self.harmless_mode_ghost_pink = False
                self.distance_ghost_pink_to_pac_man = self.distance_ghost_to_pac_man(self.ghost_pink_pos)
                self.score += 10
                self.play_audio('eatghost')
            else:
                if not self.end_game:
                    self.sprite_frame = 0
                    self.sprite_speed = 1
                    self.lives -= 1
                    self.stop_game_audio()
                    self.play_audio('death', channel='music')
                self.end_game = True
        elif self.distance_ghost_red_to_pac_man <= (self.scale * 1.1):
            if self.harmless_mode_ghost_red:
                self.ghost_red_pos = [self.scale * 14, self.scale * 14.5]
                self.harmless_mode_ghost_red = False
                self.distance_ghost_red_to_pac_man = self.distance_ghost_to_pac_man(self.ghost_red_pos)
                self.score += 10
                self.play_audio('eatghost')
            else:
                if not self.end_game:
                    self.sprite_frame = 0
                    self.sprite_speed = 1
                    self.lives -= 1
                    self.stop_game_audio()
                    self.play_audio('death', channel='music')
                self.end_game = True

    def restart(self):
        self.sprite_frame = 0
        self.score = 0
        self.lives = 5
        self.game_won = False
        self.reset_round()
        self.load_level(0)
        self.play_audio('intro', channel='music')

    def restart_ghost_collision(self):
        if self.sprite_frame == 60 and self.end_game and self.lives > -1:
            self.reset_round()

    def colect_all_dots(self):
        if not self.dots and not self.pellets:
            if self.level + 1 >= len(LEVELS):
                self.game_won = True
                self.stop_game_audio()
            else:
                self.stop_game_audio()
                self.play_audio('intermission', channel='music')
                self.reset_round()
                self.load_level(self.level + 1)

    def message_box(self, lines):
        rendered = [self.font.render(text, True, self.white) for text in lines]
        line_height = rendered[0].get_height()
        box_w = max(r.get_width() for r in rendered) + self.scale * 2
        box_h = line_height * len(rendered) + self.scale
        box_x = (self.window.get_width() - box_w) / 2
        box_y = self.maze_offset_y + self.scale * 15 - box_h / 2
        pg.draw.rect(self.window, self.black, (box_x, box_y, box_w, box_h))
        pg.draw.rect(self.window, self.wall_color, (box_x, box_y, box_w, box_h), 3)
        for i, text in enumerate(rendered):
            x = (self.window.get_width() - text.get_width()) / 2
            y = box_y + self.scale / 2 + i * line_height
            self.window.blit(text, (x, y))

    def level_screen(self):
        self.message_box([f'LEVEL {self.level + 1}', 'READY!'])

    def win_screen(self):
        self.message_box(['YOU WIN!', f'Score: {self.score}', 'R: restart'])

    def scoreboard(self):
        if self.score > self.high_score:
            self.high_score = self.score

        p1_label = self.hud_font.render('1UP', True, self.white)
        p1_val = self.hud_font.render(f'{self.score:02d}', True, self.white)
        hi_label = self.hud_font.render('HIGH SCORE', True, self.white)
        hi_val = self.hud_font.render(f'{self.high_score:02d}', True, self.white)
        stage_text = self.hud_font.render(f'STAGE {self.level + 1}/{len(LEVELS)}', True, self.white)

        top_y = max(4, int(self.scale * 0.25))
        val_y = top_y + p1_label.get_height() + 2

        p1_x = int(self.scale * 2.5)
        hi_x = int((self.window.get_width() - hi_label.get_width()) / 2)

        self.window.blit(p1_label, (p1_x, top_y))
        self.window.blit(p1_val, (p1_x + p1_label.get_width() - p1_val.get_width(), val_y))
        self.window.blit(hi_label, (hi_x, top_y))
        self.window.blit(hi_val, (int((self.window.get_width() - hi_val.get_width()) / 2), val_y))

        # Mini Pac-Mans nas vidas (canto inferior esquerdo)
        life_size = self.life_icon.get_width()
        lives_to_draw = max(self.lives, 0)
        life_y = int(self.window.get_height() - life_size - self.scale * 0.5)
        for i in range(lives_to_draw):
            life_x = int(self.scale * 1.2 + i * (life_size + self.scale * 0.35))
            self.window.blit(self.life_icon, (life_x, life_y))

        # Indicador de fase no canto inferior direito
        stage_x = int(self.window.get_width() - stage_text.get_width() - self.scale * 1.2)
        stage_y = int(self.window.get_height() - stage_text.get_height() - self.scale * 0.55)
        self.window.blit(stage_text, (stage_x, stage_y))

        if self.lives == -1:
            game_text = self.font.render('game', True, self.white)
            over_text = self.font.render('over', True, self.white)
            x_game_pos = (self.window.get_width() / 2) - (game_text.get_width() / 2)
            y_game_pos = self.maze_offset_y + self.scale * 12.25
            x_over_pos = (self.window.get_width() / 2) - (over_text.get_width() / 2)
            y_over_pos = self.maze_offset_y + self.scale * 13.75
            self.window.blit(game_text, (x_game_pos, y_game_pos))
            self.window.blit(over_text, (x_over_pos, y_over_pos))


def main():
    enable_dpi_awareness()
    jogo = PacMan()

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                quit()
            if event.type == pg.KEYDOWN:
                jogo.move(pg.key.name(event.key))
                if pg.key.name(event.key) == 'escape':
                    pg.quit()
                    quit()

        jogo.clock.tick(60)
        jogo.clear_window()
        jogo.board()

        if jogo.game_won:
            jogo.scoreboard()
            jogo.win_screen()
        elif jogo.level_banner > 0:
            jogo.level_banner -= 1
            jogo.scoreboard()
            jogo.level_screen()
        else:
            jogo.update_game_audio()
            jogo.animation_step()
            jogo.player()
            jogo.ghost()
            jogo.collect_dots()
            jogo.ghost_manager()
            jogo.ghost_and_pacman_collider()
            jogo.scoreboard()
            jogo.restart_ghost_collision()
            jogo.colect_all_dots()

        pg.display.update()


if __name__ == '__main__':
    main()