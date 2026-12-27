import pygame
import random
import math
import array
import sys

pygame.init()
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    AUDIO_AVAILABLE = True
except pygame.error:
    AUDIO_AVAILABLE = False

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voxel Christmas Cabin Nocturne — Train, Lanterns & Capture")
clock = pygame.time.Clock()

# Palette Voxel Noël Nocturne
NIGHT_SKY = (12, 18, 42)
HILL_FAR = (34, 46, 78)
HILL_NEAR = (54, 72, 108)
SNOW_TOP = (238, 244, 255)
SNOW_SHADOW = (196, 214, 238)
WOOD_DARK = (92, 54, 38)
WOOD_LIGHT = (138, 86, 56)
ROOF_DARK = (68, 42, 42)
WINDOW_WARM = (255, 214, 122)
WINDOW_BRIGHT = (255, 240, 178)
WINDOW_OFF = (42, 56, 84)
PINE_DARK = (26, 72, 56)
PINE_MID = (38, 104, 76)
PINE_LIGHT = (64, 142, 98)
STAR_GOLD = (255, 224, 96)
DOG_FUR = (212, 166, 124)
DOG_DARK = (154, 108, 74)
DOG_COLLAR = (224, 68, 88)
MUG_RED = (214, 66, 84)
COCOA_BROWN = (96, 54, 36)
CREAM_WHITE = (252, 244, 232)
OUTLINE = (16, 18, 28)
TEXT_COLOR = (248, 248, 255)
GRAY = (164, 174, 206)

GARLAND_MODES = [
    [(255, 98, 118), (255, 218, 92), (112, 236, 168), (118, 198, 255)],
    [(255, 178, 214), (214, 186, 255), (168, 242, 224), (255, 228, 164)],
    [(255, 224, 128), (255, 244, 196)],
]

GIFT_COLORS = [
    ((228, 72, 92), (255, 224, 118)),
    ((96, 196, 152), (255, 168, 206)),
    ((136, 168, 255), (255, 242, 188)),
]

font_title = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)
font_zzz = pygame.font.SysFont("Arial", 13, bold=True)


class ChristmasAudioEngine:
    """Synthèse audio légère en Python pur (sans NumPy ni fichiers externes)."""

    def __init__(self, enabled=True):
        self.enabled = enabled and AUDIO_AVAILABLE
        self.sample_rate = 22050
        self.chime_sounds = []
        self.crackle_sounds = []
        self.chime_step = 0
        if self.enabled:
            self._build_sounds()

    def _tone_buffer(self, freq, duration, volume=0.22):
        n_samples = int(self.sample_rate * duration)
        buf = array.array("h")
        for i in range(n_samples):
            t = i / self.sample_rate
            env = math.exp(-t * (4.2 / max(0.05, duration)))
            sample = (
                0.75 * math.sin(2.0 * math.pi * freq * t)
                + 0.25 * math.sin(2.0 * math.pi * freq * 2.0 * t)
            ) * env * volume
            buf.append(max(-32767, min(32767, int(sample * 32767))))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _crackle_buffer(self, duration=0.14, volume=0.28):
        n_samples = int(self.sample_rate * duration)
        buf = array.array("h")
        prev = 0.0
        for i in range(n_samples):
            t = i / self.sample_rate
            env = math.sin(math.pi * (i / max(1, n_samples - 1)))
            pop = 1.0 if random.random() < 0.018 else 0.0
            noise = random.uniform(-1.0, 1.0) * (0.22 + 0.78 * pop)
            prev = 0.72 * prev + 0.28 * noise
            sample = prev * env * volume * (1.0 + 0.35 * math.sin(2.0 * math.pi * 6.0 * t))
            buf.append(max(-32767, min(32767, int(sample * 32767))))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _build_sounds(self):
        notes = [783.99, 659.25, 587.33, 523.25, 587.33, 659.25, 783.99, 987.77]
        self.chime_sounds = [self._tone_buffer(f, 0.52, volume=0.16) for f in notes]
        self.crackle_sounds = [self._crackle_buffer(0.12 + 0.02 * k, volume=0.24) for k in range(4)]

    def play_chime(self):
        if not self.enabled or not self.chime_sounds:
            return
        snd = self.chime_sounds[self.chime_step % len(self.chime_sounds)]
        self.chime_step += 1
        snd.play()

    def play_crackle(self):
        if not self.enabled or not self.crackle_sounds:
            return
        random.choice(self.crackle_sounds).play()


class HolidayLantern:
    def __init__(self, x, top_y, phase=0.0):
        self.x = int(x)
        self.top_y = int(top_y)
        self.phase = float(phase)
        self.boost = 0

    def get_rect(self):
        return pygame.Rect(self.x - 18, self.top_y + 24, 36, 42)

    def flare(self):
        self.boost = 75

    def update(self):
        self.phase += 0.045
        if self.boost > 0:
            self.boost -= 1

    def draw(self, surface):
        # Poteau en bois
        pygame.draw.rect(surface, OUTLINE, (self.x - 4, self.top_y, 8, 92))
        pygame.draw.rect(surface, WOOD_DARK, (self.x - 2, self.top_y + 2, 4, 88))
        pygame.draw.rect(surface, OUTLINE, (self.x - 2, self.top_y + 12, 24, 6))
        pygame.draw.rect(surface, WOOD_LIGHT, (self.x, self.top_y + 14, 20, 2))

        swing = int(math.sin(self.phase) * 4)
        lx = self.x + 18 + swing
        ly = self.top_y + 20
        pygame.draw.line(surface, OUTLINE, (self.x + 18, self.top_y + 16), (lx, ly + 8), 2)

        glow_r = 34 if self.boost > 0 else 22
        glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*STAR_GOLD, 82 if self.boost > 0 else 44), (glow_r, glow_r), glow_r)
        surface.blit(glow, (lx - glow_r, ly + 16 - glow_r))

        pygame.draw.rect(surface, OUTLINE, (lx - 7, ly + 8, 14, 20))
        pygame.draw.rect(surface, WINDOW_BRIGHT if self.boost > 0 else WINDOW_WARM, (lx - 5, ly + 10, 10, 16))


class ToyTrain:
    def __init__(self, track_y):
        self.track_y = int(track_y)
        self.x = -180.0
        self.speed = 1.65
        self.active = True

    def update(self):
        if not self.active:
            return
        self.x += self.speed
        if self.x > WIDTH + 220:
            self.x = -220.0

    def draw(self, surface):
        # Rail enneigé discret
        pygame.draw.line(surface, (112, 124, 152), (40, self.track_y + 12), (WIDTH - 40, self.track_y + 12), 3)
        if not self.active:
            return

        ix = int(self.x)
        iy = self.track_y

        # Locomotive
        pygame.draw.rect(surface, OUTLINE, (ix, iy - 16, 44, 26))
        pygame.draw.rect(surface, (196, 56, 72), (ix + 2, iy - 14, 40, 22))
        pygame.draw.rect(surface, OUTLINE, (ix + 30, iy - 24, 10, 10))
        pygame.draw.rect(surface, STAR_GOLD, (ix + 32, iy - 22, 6, 6))
        pygame.draw.rect(surface, WINDOW_BRIGHT, (ix + 44, iy - 10, 6, 8))

        # Deux wagons pastel
        wagons = [(-56, (72, 156, 118)), (-112, (118, 146, 218))]
        for offset, col in wagons:
            wx = ix + offset
            pygame.draw.rect(surface, OUTLINE, (wx, iy - 13, 46, 23))
            pygame.draw.rect(surface, col, (wx + 2, iy - 11, 42, 19))
            pygame.draw.rect(surface, SNOW_TOP, (wx + 6, iy - 15, 34, 4))


class CocoaSteam:
    def __init__(self, x, y):
        self.x = float(x + random.randint(-3, 3))
        self.y = float(y)
        self.vx = random.uniform(-0.18, 0.22)
        self.vy = random.uniform(-0.75, -0.4)
        self.size = random.choice([4, 5, 6])
        self.life = 46
        self.max_life = 46

    def update(self):
        self.x += self.vx + math.sin(self.life * 0.2) * 0.12
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(155, int((self.life / self.max_life) * 155)))
        sz = self.size
        s = pygame.Surface((sz + 2, sz + 2), pygame.SRCALPHA)
        pygame.draw.rect(s, (242, 246, 255, alpha), (1, 1, sz, sz))
        surface.blit(s, (int(self.x) - sz // 2, int(self.y) - sz // 2))


class HotCocoaMug:
    def __init__(self, x, base_y):
        self.x = int(x)
        self.base_y = int(base_y)
        self.boost = 0

    def get_rect(self):
        return pygame.Rect(self.x - 16, self.base_y - 34, 34, 36)

    def warm_up(self):
        self.boost = 60

    def update(self):
        if self.boost > 0:
            self.boost -= 1

    def draw(self, surface):
        x, y = self.x, self.base_y
        shadow = pygame.Surface((32, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (130, 154, 192, 95), (0, 0, 32, 8))
        surface.blit(shadow, (x - 16, y - 3))

        stump = pygame.Rect(x - 13, y - 14, 26, 14)
        pygame.draw.rect(surface, OUTLINE, stump.inflate(4, 4))
        pygame.draw.rect(surface, WOOD_DARK, stump)
        pygame.draw.rect(surface, WOOD_LIGHT, (stump.left + 2, stump.top + 2, stump.width - 4, 4))

        pygame.draw.rect(surface, OUTLINE, (x + 6, y - 24, 7, 9))
        pygame.draw.rect(surface, MUG_RED, (x + 7, y - 23, 5, 7))
        pygame.draw.rect(surface, SNOW_TOP, (x + 8, y - 21, 3, 3))

        mug = pygame.Rect(x - 7, y - 26, 14, 13)
        pygame.draw.rect(surface, OUTLINE, mug.inflate(2, 2))
        pygame.draw.rect(surface, MUG_RED, mug)
        pygame.draw.rect(surface, COCOA_BROWN, (x - 6, y - 26, 12, 3))
        pygame.draw.rect(surface, CREAM_WHITE, (x - 3, y - 27, 4, 3))
        pygame.draw.rect(surface, CREAM_WHITE, (x + 2, y - 26, 3, 2))


class SleepingPuppy:
    def __init__(self, x, base_y):
        self.x = int(x)
        self.base_y = int(base_y)
        self.wag_timer = 0
        self.breath_phase = 0.0
        self.zzz_phase = 0.0

    def get_rect(self):
        return pygame.Rect(self.x - 24, self.base_y - 26, 48, 28)

    def pet(self):
        self.wag_timer = 110

    def update(self):
        self.breath_phase += 0.055
        self.zzz_phase += 0.025
        if self.wag_timer > 0:
            self.wag_timer -= 1

    def draw(self, surface):
        breath = int(math.sin(self.breath_phase) * 1.5)
        x, y = self.x, self.base_y

        shadow = pygame.Surface((52, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (130, 154, 192, 95), (0, 0, 52, 12))
        surface.blit(shadow, (x - 26, y - 4))

        wag = int(math.sin(self.breath_phase * 5.0) * 6) if self.wag_timer > 0 else 0
        pygame.draw.rect(surface, OUTLINE, (x - 25, y - 18 + wag, 10, 8))
        pygame.draw.rect(surface, DOG_DARK, (x - 23, y - 16 + wag, 6, 4))

        body = pygame.Rect(x - 18, y - 18 + breath, 32, 16 - breath // 2)
        pygame.draw.rect(surface, OUTLINE, body.inflate(4, 4))
        pygame.draw.rect(surface, DOG_FUR, body)

        pygame.draw.rect(surface, DOG_COLLAR, (x + 2, y - 17 + breath, 6, 13))
        pygame.draw.rect(surface, STAR_GOLD, (x + 5, y - 6 + breath, 4, 4))

        head = pygame.Rect(x + 6, y - 24 + breath, 18, 15)
        pygame.draw.rect(surface, OUTLINE, head.inflate(4, 4))
        pygame.draw.rect(surface, DOG_FUR, head)
        pygame.draw.rect(surface, DOG_DARK, (x + 6, y - 22 + breath, 6, 11))
        pygame.draw.line(surface, OUTLINE, (x + 15, y - 16 + breath), (x + 21, y - 16 + breath), 2)

        if self.wag_timer == 0:
            for k in range(3):
                t = (self.zzz_phase + k * 0.45) % 1.0
                zx = int(x + 22 + t * 14 + math.sin(t * 6.0) * 2)
                zy = int(y - 28 - t * 26)
                alpha = int(210 * (1.0 - t))
                txt = font_zzz.render("z", True, (238, 244, 255))
                txt.set_alpha(alpha)
                surface.blit(txt, (zx, zy))


class ShootingStar:
    def __init__(self):
        self.x = float(random.randint(120, WIDTH - 180))
        self.y = float(random.randint(40, 120))
        self.vx = random.uniform(6.5, 9.5)
        self.vy = random.uniform(1.8, 3.2)
        self.life = 28

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / 28) * 255)))
        s = pygame.Surface((64, 20), pygame.SRCALPHA)
        pygame.draw.line(s, (240, 248, 255, alpha), (4, 16), (60, 4), 3)
        surface.blit(s, (int(self.x) - 56, int(self.y) - 8))


class CampfireSpark:
    def __init__(self, x, y):
        self.x = float(x + random.randint(-8, 8))
        self.y = float(y)
        self.vx = random.uniform(-0.45, 0.45)
        self.vy = random.uniform(-1.9, -0.9)
        self.life = random.randint(28, 48)
        self.max_life = self.life
        self.color = random.choice([(255, 188, 72), (255, 118, 64), (255, 236, 152)])

    def update(self):
        self.x += self.vx + math.sin(self.life * 0.25) * 0.22
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.rect(s, (*self.color, alpha), (2, 2, 4, 4))
        surface.blit(s, (int(self.x) - 4, int(self.y) - 4))


class SnowFlake:
    def __init__(self, storm=False):
        self.reset(random_y=True, storm=storm)

    def reset(self, random_y=False, storm=False):
        self.x = float(random.randint(-20, WIDTH + 20))
        self.y = float(random.randint(-40, HEIGHT) if random_y else random.randint(-40, -5))
        self.size = random.choice([2, 3, 4, 5])
        base_vy = 0.7 + self.size * 0.25
        self.vy = base_vy * (2.2 if storm else 1.0)
        self.vx = random.uniform(-0.8, 0.2) * (2.4 if storm else 1.0)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self, storm=False):
        self.phase += 0.04
        mult = 2.0 if storm else 1.0
        self.x += self.vx * mult + math.sin(self.phase) * 0.28
        self.y += self.vy * (1.7 if storm else 1.0)
        if self.y > HEIGHT + 10 or self.x < -30 or self.x > WIDTH + 30:
            self.reset(random_y=False, storm=storm)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        pygame.draw.rect(surface, SNOW_TOP, (ix, iy, self.size, self.size))


class SmokePuff:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(0.15, 0.45)
        self.vy = random.uniform(-0.85, -0.45)
        self.size = random.choice([8, 10, 12])
        self.life = 80
        self.max_life = 80

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.size += 0.06
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(140, int((self.life / self.max_life) * 140)))
        sz = int(self.size)
        s = pygame.Surface((sz, sz), pygame.SRCALPHA)
        pygame.draw.rect(s, (226, 232, 246, alpha), (0, 0, sz, sz))
        surface.blit(s, (int(self.x) - sz // 2, int(self.y) - sz // 2))


class GiftBox:
    def __init__(self, x, target_y):
        self.x = float(x)
        self.y = float(random.randint(120, 220))
        self.target_y = float(target_y)
        self.vy = 2.6
        self.box_col, self.ribbon_col = random.choice(GIFT_COLORS)
        self.size = random.choice([18, 22, 26])
        self.landed = False

    def update(self):
        if not self.landed:
            self.y += self.vy
            if self.y >= self.target_y:
                self.y = self.target_y
                self.landed = True

    def draw(self, surface):
        sz = self.size
        ix, iy = int(self.x - sz // 2), int(self.y - sz)
        pygame.draw.rect(surface, OUTLINE, (ix - 2, iy - 2, sz + 4, sz + 4))
        pygame.draw.rect(surface, self.box_col, (ix, iy, sz, sz))
        pygame.draw.rect(surface, self.ribbon_col, (ix + sz // 2 - 2, iy, 4, sz))
        pygame.draw.rect(surface, self.ribbon_col, (ix, iy + sz // 2 - 2, sz, 4))
        pygame.draw.rect(surface, self.ribbon_col, (ix + sz // 2 - 5, iy - 5, 4, 5))
        pygame.draw.rect(surface, self.ribbon_col, (ix + sz // 2 + 1, iy - 5, 4, 5))


class SantaSleigh:
    def __init__(self):
        self.active = False
        self.x = -160.0
        self.y = 105.0
        self.speed = 3.4

    def launch(self, audio=None):
        self.active = True
        self.x = -160.0
        self.y = random.uniform(78, 138)
        if audio:
            audio.play_chime()

    def update(self):
        if not self.active:
            return
        self.x += self.speed
        self.y += math.sin(self.x * 0.03) * 0.35
        if self.x > WIDTH + 180:
            self.active = False

    def draw(self, surface):
        if not self.active:
            return
        ix, iy = int(self.x), int(self.y)
        pygame.draw.rect(surface, OUTLINE, (ix - 24, iy - 12, 42, 18))
        pygame.draw.rect(surface, (206, 56, 72), (ix - 22, iy - 10, 38, 14))
        pygame.draw.line(surface, STAR_GOLD, (ix - 28, iy + 8), (ix + 22, iy + 8), 3)
        rx, ry = ix + 52, iy - 6
        pygame.draw.line(surface, STAR_GOLD, (ix + 18, iy - 2), (rx - 10, ry + 4), 2)
        pygame.draw.rect(surface, OUTLINE, (rx - 12, ry - 4, 24, 14))
        pygame.draw.rect(surface, WOOD_LIGHT, (rx - 10, ry - 2, 20, 10))
        pygame.draw.rect(surface, OUTLINE, (rx + 8, ry - 12, 10, 10))
        pygame.draw.rect(surface, WOOD_LIGHT, (rx + 10, ry - 10, 6, 6))
        pygame.draw.rect(surface, (255, 76, 86), (rx + 15, ry - 8, 4, 4))


def draw_aurora(surface, ticks):
    aurora = pygame.Surface((WIDTH, 220), pygame.SRCALPHA)
    bands = [
        (110, 26, (116, 238, 198, 34)),
        (134, 22, (168, 152, 255, 28)),
        (92, 18, (132, 214, 255, 24)),
    ]
    for base_y, thick, col in bands:
        for x in range(0, WIDTH, 16):
            wave = int(math.sin(x * 0.012 + ticks * 0.0012 + base_y) * 22)
            pygame.draw.rect(aurora, col, (x, base_y + wave, 18, thick))
    surface.blit(aurora, (0, 16))


def draw_campfire(surface, x, y, boost, ticks):
    flicker = int(math.sin(ticks * 0.02) * 3)
    halo_r = 46 if boost > 0 else 32
    halo = pygame.Surface((halo_r * 2, halo_r * 2), pygame.SRCALPHA)
    pygame.draw.circle(halo, (255, 174, 82, 62 if boost > 0 else 38), (halo_r, halo_r), halo_r)
    surface.blit(halo, (x - halo_r, y - 14 - halo_r))

    pygame.draw.rect(surface, OUTLINE, (x - 18, y - 6, 36, 9))
    pygame.draw.rect(surface, WOOD_DARK, (x - 16, y - 4, 32, 5))
    flame_h = (22 if boost > 0 else 15) + flicker
    pygame.draw.rect(surface, OUTLINE, (x - 9, y - 6 - flame_h, 18, flame_h))
    pygame.draw.rect(surface, (255, 122, 64), (x - 7, y - 5 - flame_h, 14, flame_h - 2))
    pygame.draw.rect(surface, (255, 226, 112), (x - 4, y - 4 - flame_h // 2, 8, flame_h // 2))


def draw_cabin(surface, x, base_y, windows_on, warm_boost, palette, ticks):
    pygame.draw.rect(surface, OUTLINE, (x + 62, base_y - 182, 28, 64))
    pygame.draw.rect(surface, (112, 74, 68), (x + 65, base_y - 179, 22, 60))
    pygame.draw.rect(surface, SNOW_TOP, (x + 60, base_y - 186, 32, 8))

    pygame.draw.rect(surface, OUTLINE, (x - 110, base_y - 110, 220, 110))
    pygame.draw.rect(surface, WOOD_DARK, (x - 106, base_y - 106, 212, 104))
    for ly in range(base_y - 98, base_y - 6, 16):
        pygame.draw.line(surface, WOOD_LIGHT, (x - 104, ly), (x + 104, ly), 6)

    pygame.draw.rect(surface, OUTLINE, (x - 18, base_y - 62, 36, 62))
    pygame.draw.rect(surface, (118, 68, 48), (x - 14, base_y - 58, 28, 56))
    pygame.draw.rect(surface, STAR_GOLD, (x + 6, base_y - 30, 5, 5))

    win_col = (WINDOW_BRIGHT if warm_boost > 0 else WINDOW_WARM) if windows_on else WINDOW_OFF

    for wx in (x - 84, x + 42):
        if windows_on:
            halo = pygame.Surface((74, 74), pygame.SRCALPHA)
            pygame.draw.circle(halo, (*win_col, 72 if warm_boost > 0 else 44), (37, 37), 34)
            surface.blit(halo, (wx - 15, base_y - 84))
        pygame.draw.rect(surface, OUTLINE, (wx - 3, base_y - 68, 46, 40))
        pygame.draw.rect(surface, win_col, (wx, base_y - 65, 40, 34))
        pygame.draw.line(surface, WOOD_DARK, (wx + 20, base_y - 65), (wx + 20, base_y - 31), 3)
        pygame.draw.line(surface, WOOD_DARK, (wx, base_y - 48), (wx + 40, base_y - 48), 3)

    roof_pts = [(x - 134, base_y - 104), (x, base_y - 190), (x + 134, base_y - 104)]
    pygame.draw.polygon(surface, ROOF_DARK, roof_pts)
    pygame.draw.polygon(surface, OUTLINE, roof_pts, 3)
    snow_pts = [
        (x - 138, base_y - 104),
        (x, base_y - 194),
        (x + 138, base_y - 104),
        (x + 120, base_y - 96),
        (x, base_y - 174),
        (x - 120, base_y - 96),
    ]
    pygame.draw.polygon(surface, SNOW_TOP, snow_pts)

    for i in range(13):
        gx = x - 108 + i * 18
        gy = base_y - 98 + int(math.sin(i * 0.8 + ticks * 0.004) * 3)
        col = palette[(i + ticks // 260) % len(palette)]
        pygame.draw.rect(surface, OUTLINE, (gx - 4, gy - 4, 8, 8))
        pygame.draw.rect(surface, col, (gx - 3, gy - 3, 6, 6))


def draw_christmas_tree(surface, x, base_y, palette, twinkle_boost, ticks):
    pygame.draw.rect(surface, OUTLINE, (x - 16, base_y - 34, 32, 34))
    pygame.draw.rect(surface, WOOD_DARK, (x - 12, base_y - 32, 24, 30))

    tiers = [
        (base_y - 34, 136, 46, PINE_DARK),
        (base_y - 78, 108, 44, PINE_MID),
        (base_y - 120, 80, 42, PINE_LIGHT),
        (base_y - 158, 52, 36, PINE_MID),
    ]
    for ty, tw, th, col in tiers:
        rect = pygame.Rect(x - tw // 2, ty - th, tw, th)
        pygame.draw.rect(surface, OUTLINE, rect.inflate(4, 4))
        pygame.draw.rect(surface, col, rect)
        pygame.draw.rect(surface, SNOW_TOP, (rect.left + 4, rect.top, rect.width - 8, 6))

    ornaments = [
        (-42, -52), (0, -48), (40, -54),
        (-30, -92), (16, -98), (34, -88),
        (-18, -132), (20, -136), (0, -168),
    ]
    speed = 120 if twinkle_boost > 0 else 280
    for idx, (ox, oy) in enumerate(ornaments):
        col = palette[(idx + ticks // speed) % len(palette)]
        gx, gy = x + ox, base_y + oy
        glow_r = 13 if twinkle_boost > 0 else 9
        glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*col, 85 if twinkle_boost > 0 else 50), (glow_r, glow_r), glow_r)
        surface.blit(glow, (gx - glow_r, gy - glow_r))
        pygame.draw.rect(surface, OUTLINE, (gx - 5, gy - 5, 10, 10))
        pygame.draw.rect(surface, col, (gx - 4, gy - 4, 8, 8))

    sy = base_y - 208
    star_glow = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.circle(star_glow, (*STAR_GOLD, 95), (24, 24), 22)
    surface.blit(star_glow, (x - 24, sy - 24))
    pygame.draw.rect(surface, OUTLINE, (x - 10, sy - 10, 20, 20))
    pygame.draw.rect(surface, STAR_GOLD, (x - 8, sy - 8, 16, 16))


def draw_snowman(surface, x, base_y):
    for r, oy in [(22, -20), (16, -50), (12, -74)]:
        rect = pygame.Rect(x - r, base_y + oy - r // 2, r * 2, r * 2)
        pygame.draw.rect(surface, OUTLINE, rect.inflate(4, 4))
        pygame.draw.rect(surface, SNOW_TOP, rect)
    pygame.draw.rect(surface, (222, 68, 88), (x - 14, base_y - 62, 28, 7))
    pygame.draw.rect(surface, (255, 138, 56), (x + 2, base_y - 74, 10, 4))
    pygame.draw.rect(surface, OUTLINE, (x - 6, base_y - 78, 3, 3))
    pygame.draw.rect(surface, OUTLINE, (x + 3, base_y - 78, 3, 3))


audio = ChristmasAudioEngine(enabled=True)
puppy = SleepingPuppy(418, 558)
cocoa_mug = HotCocoaMug(502, 556)
lanterns = [HolidayLantern(168, 442, 0.0), HolidayLantern(812, 446, 2.2)]
train = ToyTrain(604)

storm_mode = False
aurora_on = True
windows_on = True
garland_idx = 0
warm_boost = 0
twinkle_boost = 0
fire_boost = 0
capture_toast = 0
snowflakes = [SnowFlake() for _ in range(95)]
smoke_puffs = []
cocoa_steam = []
sparks = []
shooting_stars = []
gifts = [GiftBox(665, 540), GiftBox(735, 546)]
sleigh = SantaSleigh()
smoke_timer = 0
steam_timer = 0
spark_timer = 0
crackle_timer = 140
sleigh_timer = 180
star_timer = 240

cabin_rect = pygame.Rect(210, 320, 240, 190)
tree_rect = pygame.Rect(615, 310, 150, 230)
fire_rect = pygame.Rect(442, 518, 48, 46)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            clicked_lantern = next((lt for lt in lanterns if lt.get_rect().collidepoint(mx, my)), None)
            if clicked_lantern:
                clicked_lantern.flare()
                audio.play_chime()
            elif cocoa_mug.get_rect().collidepoint(mx, my):
                cocoa_mug.warm_up()
                audio.play_chime()
                for _ in range(6):
                    cocoa_steam.append(CocoaSteam(cocoa_mug.x, cocoa_mug.base_y - 28))
            elif puppy.get_rect().collidepoint(mx, my):
                puppy.pet()
                audio.play_chime()
            elif fire_rect.collidepoint(mx, my):
                fire_boost = 80
                audio.play_crackle()
                for _ in range(10):
                    sparks.append(CampfireSpark(466, 542))
            elif cabin_rect.collidepoint(mx, my):
                windows_on = True
                warm_boost = 75
                audio.play_chime()
            elif tree_rect.collidepoint(mx, my):
                twinkle_boost = 95
                audio.play_chime()
            elif my < 220:
                sleigh.launch(audio)
            else:
                gifts.append(GiftBox(mx, max(515, min(610, my))))
                audio.play_chime()
                if len(gifts) > 14:
                    gifts.pop(0)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_k:
                pygame.image.save(screen, "christmas_cabin_capture.png")
                capture_toast = 120
                audio.play_chime()
            elif event.key == pygame.K_p:
                train.active = not train.active
            elif event.key == pygame.K_v:
                for lt in lanterns:
                    lt.flare()
                audio.play_chime()
            elif event.key == pygame.K_h:
                cocoa_mug.warm_up()
                audio.play_chime()
                for _ in range(6):
                    cocoa_steam.append(CocoaSteam(cocoa_mug.x, cocoa_mug.base_y - 28))
            elif event.key == pygame.K_d:
                puppy.pet()
                audio.play_chime()
            elif event.key == pygame.K_m:
                audio.enabled = not audio.enabled
            elif event.key == pygame.K_c:
                audio.play_chime()
            elif event.key == pygame.K_w:
                windows_on = not windows_on
                if windows_on:
                    warm_boost = 45
                    audio.play_chime()
            elif event.key == pygame.K_b:
                aurora_on = not aurora_on
            elif event.key == pygame.K_f:
                fire_boost = 80
                audio.play_crackle()
                for _ in range(12):
                    sparks.append(CampfireSpark(466, 542))
            elif event.key == pygame.K_o:
                shooting_stars.append(ShootingStar())
            elif event.key == pygame.K_s:
                storm_mode = not storm_mode
            elif event.key == pygame.K_l:
                garland_idx = (garland_idx + 1) % len(GARLAND_MODES)
                audio.play_chime()
            elif event.key == pygame.K_g:
                gifts.append(GiftBox(random.randint(610, 790), random.randint(528, 565)))
                audio.play_chime()
                if len(gifts) > 14:
                    gifts.pop(0)
            elif event.key == pygame.K_t:
                sleigh.launch(audio)
            elif event.key == pygame.K_r:
                storm_mode = False
                aurora_on = True
                windows_on = True
                train.active = True
                garland_idx = 0
                puppy.wag_timer = 0
                cocoa_mug.boost = 0
                gifts = [GiftBox(665, 540), GiftBox(735, 546)]
                smoke_puffs.clear()
                cocoa_steam.clear()
                sparks.clear()
                shooting_stars.clear()
                sleigh.active = False

    if warm_boost > 0:
        warm_boost -= 1
    if twinkle_boost > 0:
        twinkle_boost -= 1
    if fire_boost > 0:
        fire_boost -= 1
    if capture_toast > 0:
        capture_toast -= 1

    smoke_timer += 1
    if smoke_timer >= 20:
        smoke_timer = 0
        smoke_puffs.append(SmokePuff(330 + 76, 316))

    steam_timer += 1
    if steam_timer >= (10 if cocoa_mug.boost > 0 else 24):
        steam_timer = 0
        cocoa_steam.append(CocoaSteam(cocoa_mug.x, cocoa_mug.base_y - 28))

    spark_timer += 1
    if spark_timer >= 10:
        spark_timer = 0
        sparks.append(CampfireSpark(466, 542))

    crackle_timer -= 1
    if crackle_timer <= 0:
        crackle_timer = random.randint(150, 290) if fire_boost == 0 else random.randint(65, 120)
        audio.play_crackle()

    sleigh_timer -= 1
    if sleigh_timer <= 0 and not sleigh.active:
        sleigh.launch(audio)
        sleigh_timer = random.randint(360, 560)

    star_timer -= 1
    if star_timer <= 0:
        star_timer = random.randint(260, 460)
        shooting_stars.append(ShootingStar())

    puppy.update()
    cocoa_mug.update()
    for lt in lanterns:
        lt.update()
    train.update()
    sleigh.update()
    for sf in snowflakes:
        sf.update(storm=storm_mode)
    for sp in smoke_puffs[:]:
        sp.update()
        if sp.life <= 0:
            smoke_puffs.remove(sp)
    for cs in cocoa_steam[:]:
        cs.update()
        if cs.life <= 0:
            cocoa_steam.remove(cs)
    for ck in sparks[:]:
        ck.update()
        if ck.life <= 0:
            sparks.remove(ck)
    for ss in shooting_stars[:]:
        ss.update()
        if ss.life <= 0:
            shooting_stars.remove(ss)
    for g in gifts:
        g.update()

    ticks = pygame.time.get_ticks()
    palette = GARLAND_MODES[garland_idx]

    screen.fill(NIGHT_SKY)
    if aurora_on:
        draw_aurora(screen, ticks)

    for i in range(36):
        sx = (i * 97 + 41) % (WIDTH - 40) + 20
        sy = (i * 53 + 23) % 210 + 18
        if math.sin(ticks * 0.003 + i) > -0.3:
            pygame.draw.rect(screen, (242, 246, 255), (sx, sy, 3, 3))

    for ss in shooting_stars:
        ss.draw(screen)

    pygame.draw.rect(screen, OUTLINE, (760, 56, 66, 66))
    pygame.draw.rect(screen, (252, 244, 212), (764, 60, 58, 58))

    sleigh.draw(screen)

    for i in range(14):
        mx = i * 74
        mh = 85 + int(math.sin(i * 0.9) * 26)
        pygame.draw.rect(screen, HILL_FAR, (mx, 390 - mh, 78, mh + 60))
    for i in range(16):
        mx = i * 64
        mh = 52 + int(math.cos(i * 0.8) * 18)
        pygame.draw.rect(screen, HILL_NEAR, (mx, 445 - mh, 68, mh + 60))

    pygame.draw.rect(screen, SNOW_SHADOW, (0, 465, WIDTH, HEIGHT - 465))
    pygame.draw.rect(screen, SNOW_TOP, (0, 455, WIDTH, 26))

    for sp in smoke_puffs:
        sp.draw(screen)

    draw_cabin(screen, 330, 505, windows_on, warm_boost, palette, ticks)
    draw_christmas_tree(screen, 690, 535, palette, twinkle_boost, ticks)
    for lt in lanterns:
        lt.draw(screen)
    draw_snowman(screen, 536, 532)
    draw_campfire(screen, 466, 548, fire_boost, ticks)
    puppy.draw(screen)
    cocoa_mug.draw(screen)
    train.draw(screen)

    for cs in cocoa_steam:
        cs.draw(screen)

    for ck in sparks:
        ck.draw(screen)

    for g in gifts:
        g.draw(screen)

    for sf in snowflakes:
        sf.draw(screen)

    title = font_title.render("VOXEL CHRISTMAS CABIN NOCTURNE — TRAIN & LANTERNES", True, TEXT_COLOR)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 14))

    puppy_state = "FRÉTILLE" if puppy.wag_timer > 0 else "DORT"
    stats = font_small.render(
        f"Train : {'ON' if train.active else 'OFF'} | Chiot : {puppy_state} | Audio : {'ON' if audio.enabled else 'OFF'}",
        True,
        STAR_GOLD,
    )
    screen.blit(stats, (40, 44))

    inst = font_small.render("P : Train | V : Lanternes | K : PNG | H : Chocolat | D : Caresser | W : Fenêtres | G : Cadeau", True, GRAY)
    screen.blit(inst, (WIDTH - inst.get_width() - 40, 44))

    if capture_toast > 0:
        toast = font_small.render("Capture enregistrée : christmas_cabin_capture.png", True, STAR_GOLD)
        screen.blit(toast, (WIDTH // 2 - toast.get_width() // 2, 74))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()