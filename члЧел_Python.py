import pygame
import math
import random
import sys
import traceback
import array

try:
    pygame.init()
    info = pygame.display.Info()
    WIDTH, HEIGHT = info.current_w, info.current_h
    if WIDTH < 100 or HEIGHT < 100:
        WIDTH, HEIGHT = 800, 600

    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption("2D DOOM - TOTAL OVERHAUL")
    clock = pygame.time.Clock()

    # ============ ЗВУКИ ============
    AUDIO_ENABLED = False
    SND = {}
    last_snd_time = {}

    def make_sound(kind):
        sr = 22050
        if kind == 'shoot':
            n = int(sr * 0.06); buf = array.array('h')
            for i in range(n):
                t = i/n; env = (1-t)**3
                buf.append(int(random.randint(-1,1)*env*9000))
        elif kind == 'hit':
            n = int(sr * 0.10); buf = array.array('h')
            for i in range(n):
                t = i/n; env = (1-t)**1.5
                mod = 0.7+0.3*math.sin(2*math.pi*12*t)
                buf.append(int(random.randint(-1,1)*mod*env*6500))
        elif kind == 'pickup':
            n = int(sr * 0.14); buf = array.array('h')
            for i in range(n):
                t = i/n; env = (1-t)**1.2
                f = 700 + 800*t
                v = math.sin(2*math.pi*f*i/sr)*0.6 + math.sin(4*math.pi*f*i/sr)*0.3
                buf.append(int(v*env*6000))
        elif kind == 'explosion':
            n = int(sr * 0.30); buf = array.array('h')
            last = 0
            for i in range(n):
                t = i/n; env = (1-t)**1.5
                last = (last*3 + random.randint(-1,1))//4
                buf.append(int(last*env*10000))
        elif kind == 'boss_die':
            n = int(sr * 0.50); buf = array.array('h')
            last = 0
            for i in range(n):
                t = i/n; env = (1-t)**1.3
                last = (last*5 + random.randint(-1,1))//6
                v = last + math.sin(2*math.pi*(80+i*0.15)*i/sr)*0.4
                buf.append(int(v*env*9000))
        elif kind == 'ability':
            n = int(sr * 0.20); buf = array.array('h')
            for i in range(n):
                t = i/n; env = (1-t)**1.0
                f = 400 + 1200*math.sin(t*math.pi)
                v = math.sin(2*math.pi*f*i/sr)*0.7 + math.sin(4*math.pi*f*i/sr)*0.3
                buf.append(int(v*env*7000))
        elif kind == 'level_up':
            n = int(sr * 0.35); buf = array.array('h')
            for i in range(n):
                t = i/n; env = (1-t)**0.8
                f = 500 + 1500*t
                v = math.sin(2*math.pi*f*i/sr)*0.5 + math.sin(2*math.pi*f*1.5*i/sr)*0.3
                buf.append(int(v*env*6000))
        elif kind == 'hurt':
            n = int(sr * 0.15); buf = array.array('h')
            for i in range(n):
                t = i/n; env = (1-t)**2
                f = 300 - 150*t
                v = math.sin(2*math.pi*f*i/sr)
                buf.append(int(v*env*7000))
        elif kind == 'build':
            n = int(sr * 0.2); buf = array.array('h')
            for i in range(n):
                t = i/n; env = (1-t)**1.5
                f = 200 + 100*t
                v = math.sin(2*math.pi*f*i/sr) * 0.8
                buf.append(int(v*env*8000))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    try:
        pygame.mixer.quit()
        pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        pygame.mixer.set_num_channels(16)
        for k, v in [('shoot',0.22),('hit',0.28),('pickup',0.40),('explosion',0.35),
                     ('boss_die',0.50),('ability',0.45),('level_up',0.45),('hurt',0.40),('build',0.50)]:
            SND[k] = make_sound(k)
            SND[k].set_volume(v)
        AUDIO_ENABLED = True
    except Exception as ae:
        print("Audio disabled:", ae)

    def play_snd(name, gap=40):
        if not AUDIO_ENABLED or name not in SND: return
        now = pygame.time.get_ticks()
        if now - last_snd_time.get(name, 0) < gap: return
        last_snd_time[name] = now
        try: SND[name].play()
        except: pass

    MUSIC_ENABLED = False
    music_sound = None

    def make_music_loop():
        sr = 22050
        bpm = 120
        beat = 60.0 / bpm
        bars = 4
        total = int(sr * beat * bars * 4)
        buf = array.array('h')
        notes = [220, 174.6, 261.6, 196]
        for i in range(total):
            t = i / sr
            beat_pos = t / beat
            bar_idx = int(beat_pos // 4) % 4
            note_freq = notes[bar_idx]
            v_bass = math.sin(2*math.pi*(note_freq/2)*t) * 0.15
            kick_phase = t % (beat * 2)
            v_kick = math.sin(2*math.pi*(80 - 400*kick_phase)*kick_phase) * 0.4 * (1-kick_phase/0.08) if kick_phase < 0.08 else 0
            hihat_phase = t % (beat/2)
            v_hihat = random.randint(-1,1) * 0.08 * (1 - hihat_phase/0.02) if hihat_phase < 0.02 else 0
            v = (v_bass + v_kick + v_hihat) * 0.7
            buf.append(int(max(-1, min(1, v)) * 20000))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    try:
        music_sound = make_music_loop()
        music_sound.set_volume(0.15)
        MUSIC_ENABLED = True
    except Exception as e:
        print("Music disabled:", e)

    # ============ КОНСТАНТЫ ============
    BLACK=(20,20,20); WHITE=(255,255,255)
    RED=(200,50,50); GREEN=(50,200,50); BLUE=(50,50,255)
    YELLOW=(255,255,0); GRAY=(100,100,100); DARK_GRAY=(50,50,50)
    ORANGE=(255,140,0); CYAN=(50,255,255); MAGENTA=(255,50,255)
    PURPLE=(160,32,240); DARK_RED=(120,20,20)
    WALL_COLOR=(80,80,90); LAVA_COLOR=(180,40,0)
    TEAL=(0,200,180); BROWN=(139,69,19); GOLD=(255,215,0)
    PINK=(255,150,200); LIME=(150,255,50); NAVY=(30,30,80)
    SILVER=(192,192,192); BRONZE=(205,127,50); CRIMSON=(220,20,60)

    if HEIGHT >= 1600: menu_h = 62
    elif HEIGHT >= 1300: menu_h = 56
    elif HEIGHT >= 1000: menu_h = 50
    elif HEIGHT >= 800: menu_h = 44
    elif HEIGHT >= 650: menu_h = 40
    else: menu_h = 36

    menu_gap = max(4, int(menu_h * 0.18))
    menu_w = min(WIDTH - 40, 800)
    menu_x = WIDTH // 2 - menu_w // 2
    title_size = max(36, int(menu_h * 1.1))
    font_size = max(20, int(menu_h * 0.42))
    menu_font_size = max(14, int(menu_h * 0.34))

    font = pygame.font.SysFont("Arial", font_size, bold=True)
    small_font = pygame.font.SysFont("Arial", max(16, font_size - 6), bold=True)
    menu_font = pygame.font.SysFont("Arial", menu_font_size, bold=True)
    tiny_font = pygame.font.SysFont("Arial", max(11, menu_font_size - 3), bold=True)
    big_font = pygame.font.SysFont("Arial", max(32, font_size + 18), bold=True)
    title_font = pygame.font.SysFont("Arial", title_size, bold=True)
    huge_font = pygame.font.SysFont("Arial", max(48, font_size + 32), bold=True)

    overlay_cache = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay_cache.fill((0, 0, 0, 220))
    flash_surf = pygame.Surface((WIDTH, HEIGHT))

    # ЛИМИТЫ (увеличены для Хаоса)
    MAX_PARTICLES = 120
    MAX_LAVAS = 20
    MAX_REG_ENEMIES = 80
    MAX_COINS = 40
    MAX_LOOTBOXES = 6
    MAX_FLOAT_TEXTS = 10
    MAX_BULLETS = 150
    MAX_ENEMY_BULLETS = 100
    MAX_STRUCTURES = 40

    TEXT_CACHE = {}
    def cached_text(text, color, fnt):
        key = (text, color, id(fnt))
        if key not in TEXT_CACHE:
            if len(TEXT_CACHE) > 300: TEXT_CACHE.clear()
            TEXT_CACHE[key] = fnt.render(text, True, color)
        return TEXT_CACHE[key]

    SKILL_TREE = {
        "dmg":       {"name": "+10% УРОН",      "cost": 300, "max": 10, "color": RED},
        "firerate":  {"name": "+8% СКОРОСТР",   "cost": 400, "max": 8,  "color": ORANGE},
        "speed":     {"name": "+6% СКОРОСТЬ",   "cost": 350, "max": 6,  "color": CYAN},
        "hp":        {"name": "+20 МАКС HP",    "cost": 250, "max": 10, "color": GREEN},
        "crit":      {"name": "+5% КРИТ",       "cost": 500, "max": 8,  "color": YELLOW},
        "regen":     {"name": "+0.3 HP/сек",    "cost": 600, "max": 5,  "color": LIME},
        "vamp":      {"name": "+1 HP/убийство", "cost": 800, "max": 5,  "color": MAGENTA},
        "luck":      {"name": "+10% УДАЧА",     "cost": 450, "max": 6,  "color": GOLD},
        "shield":    {"name": "+25 ЩИТ",        "cost": 700, "max": 6,  "color": SILVER},
        "explosive": {"name": "ВЗРЫВНЫЕ ПУЛИ",  "cost": 1200,"max": 1,  "color": CRIMSON},
        "pierce":    {"name": "ПРОБИВАЮЩИЕ",    "cost": 1000,"max": 1,  "color": WHITE},
        "ricochet":  {"name": "РИКОШЕТ",        "cost": 1100,"max": 1,  "color": TEAL},
        "burn":      {"name": "ПОДЖОГ",         "cost": 900, "max": 3,  "color": ORANGE},
        "freeze":    {"name": "ЗАМОРОЗКА",      "cost": 900, "max": 3,  "color": CYAN},
        "magnet":    {"name": "+МАГНИТ",        "cost": 400, "max": 3,  "color": GOLD},
    }

    ACTIVE_ABILITIES = {
        "rocket":    {"name": "РАКЕТА",    "key": "Q", "cd": 360, "color": RED,    },
        "shield":    {"name": "ЩИТ",       "key": "W", "cd": 480, "color": CYAN,   },
        "slow":      {"name": "ЗАМЕДЛЕНИЕ", "key": "E", "cd": 420, "color": PURPLE, },
        "teleport":  {"name": "РЫВОК",     "key": "R", "cd": 240, "color": MAGENTA,},
    }

    stats = {
        "kills": 0, "boss_kills": 0, "max_wave": 1, "rage_uses": 0,
        "best_combo": 0, "waves_since_death": 0, "games_played": 0,
        "pets_bought": set(), "weapons_bought": set(), "modes_played": set(),
    }
    skill_levels = {k: 0 for k in SKILL_TREE}
    active_ability_cds = {k: 0 for k in ACTIVE_ABILITIES}

    last_touch_ms = 0
    last_mouse_ms = 0
    TOUCH_MOUSE_GAP = 200
    pressed_btn_rect = None
    pressed_btn_until = 0
    shop_message = ""
    shop_message_until = 0

    class Joystick:
        def __init__(self, cx, cy, radius, cb, ck):
            self.base_center = pygame.Vector2(cx, cy); self.center = pygame.Vector2(cx, cy)
            self.radius = radius; self.knob_radius = radius * 0.4
            self.pos = pygame.Vector2(cx, cy)
            self.active = False; self.finger_id = None
            self.base_img = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            pygame.draw.circle(self.base_img, (*cb, 80), (radius, radius), radius)
            pygame.draw.circle(self.base_img, cb, (radius, radius), radius, 3)
            self.knob_img = pygame.Surface((int(self.knob_radius*2), int(self.knob_radius*2)), pygame.SRCALPHA)
            pygame.draw.circle(self.knob_img, ck, (int(self.knob_radius), int(self.knob_radius)), int(self.knob_radius))
        def start(self, pos, fid):
            self.active = True; self.finger_id = fid
            self.center = pygame.Vector2(max(self.radius, min(WIDTH-self.radius, pos[0])), max(self.radius, min(HEIGHT-self.radius, pos[1])))
            self.pos = pygame.Vector2(self.center)
        def move(self, pos):
            v = pygame.Vector2(pos) - self.center
            if v.length() > self.radius: v.scale_to_length(self.radius)
            self.pos = self.center + v
        def end(self):
            self.active = False; self.finger_id = None
            self.center = pygame.Vector2(self.base_center); self.pos = pygame.Vector2(self.base_center)
        def get_vector(self):
            if not self.active: return pygame.Vector2(0, 0)
            return (self.pos - self.center) / self.radius
        def draw(self, s):
            if self.active:
                s.blit(self.base_img, (self.center.x-self.radius, self.center.y-self.radius))
                s.blit(self.knob_img, (self.pos.x-self.knob_radius, self.pos.y-self.knob_radius))

    class Button:
        def __init__(self, x, y, w, h, text, color, tc=WHITE, fnt=font):
            self.rect = pygame.Rect(x, y, w, h); self.text = text; self.color = color
            self.text_color = tc; self.font = fnt
        def draw(self, s):
            is_pressed = (pressed_btn_rect is not None and pressed_btn_rect == self.rect and pygame.time.get_ticks() < pressed_btn_until)
            dc = WHITE if is_pressed else self.color
            pygame.draw.rect(s, dc, self.rect, border_radius=12)
            pygame.draw.rect(s, WHITE, self.rect, 3, border_radius=12)
            tc = BLACK if is_pressed else self.text_color
            t = cached_text(self.text, tc, self.font)
            s.blit(t, t.get_rect(center=self.rect.center))
        def is_clicked(self, pos): return self.rect.collidepoint(pos)

    class Wall:
        __slots__ = ('rect', 'color')
        def __init__(self, x, y, w, h, color=WALL_COLOR):
            self.rect = pygame.Rect(x, y, w, h); self.color = color
        def draw(self, s):
            pygame.draw.rect(s, self.color, self.rect)
            pygame.draw.rect(s, DARK_GRAY, self.rect, 2)

    class Lava:
        __slots__ = ('rect', 'damage_timer')
        def __init__(self, x, y, w, h):
            self.rect = pygame.Rect(x, y, w, h); self.damage_timer = 0
        def draw(self, s):
            pygame.draw.rect(s, LAVA_COLOR, self.rect)

    class Coin:
        __slots__ = ('pos', 'life', 'radius')
        def __init__(self, x, y):
            self.pos = pygame.Vector2(x, y); self.life = 800; self.radius = 6
        def update(self, player, magnet_range):
            self.life -= 1
            if self.life <= 0: return False
            d = player.pos - self.pos
            dist = d.length()
            if dist < magnet_range and dist > 0:
                self.pos += d.normalize() * 8
            return True
        def draw(self, s):
            pygame.draw.circle(s, GOLD, (int(self.pos.x), int(self.pos.y)), self.radius)
            pygame.draw.circle(s, ORANGE, (int(self.pos.x), int(self.pos.y)), self.radius, 2)

    class LootBox:
        __slots__ = ('pos', 'life', 'radius', 'rarity')
        def __init__(self, x, y, rarity='common'):
            self.pos = pygame.Vector2(x, y); self.life = 900; self.radius = 16
            self.rarity = rarity
        def update(self):
            self.life -= 1; return self.life > 0
        def draw(self, s):
            pulse = math.sin(pygame.time.get_ticks()/150.0) * 2
            r = int(self.radius + pulse)
            rar_colors = {'common': BROWN, 'rare': BLUE, 'epic': PURPLE, 'legendary': GOLD}
            base = rar_colors.get(self.rarity, BROWN)
            rect = pygame.Rect(self.pos.x-r, self.pos.y-int(r*0.7), r*2, int(r*1.4))
            pygame.draw.rect(s, base, rect, border_radius=4)
            pygame.draw.rect(s, GOLD, rect, 3, border_radius=4)
            pygame.draw.circle(s, GOLD, (int(self.pos.x), int(self.pos.y)), 4)

    class Particle:
        __slots__ = ('pos', 'vel', 'life', 'color', 'radius', 'gravity')
        def __init__(self, x, y, color, gravity=0):
            self.pos = pygame.Vector2(x, y)
            a = random.uniform(0, math.pi*2); sp = random.uniform(2, 6)
            self.vel = pygame.Vector2(math.cos(a), math.sin(a)) * sp
            self.life = random.randint(10, 18); self.color = color
            self.radius = random.uniform(2, 4); self.gravity = gravity
        def update(self):
            self.pos += self.vel
            self.vel *= 0.88
            self.vel.y += self.gravity
            self.life -= 1
            self.radius *= 0.92
            return self.life > 0
        def draw(self, s):
            pygame.draw.circle(s, self.color, (int(self.pos.x), int(self.pos.y)), max(1, int(self.radius)))

    class FloatingText:
        __slots__ = ('pos', 'life', 'vel_y', 'surf', 'rect')
        def __init__(self, x, y, text, color, fnt=None):
            self.pos = pygame.Vector2(x, y); self.life = 30; self.vel_y = -2.5
            self.surf = cached_text(text, color, fnt or small_font)
            self.rect = self.surf.get_rect(center=(x, y))
        def update(self):
            self.pos.y += self.vel_y; self.life -= 1
            self.rect.center = (int(self.pos.x), int(self.pos.y))
            return self.life > 0
        def draw(self, s):
            if self.life > 10: s.blit(self.surf, self.rect)

    PET_DATA = {
        "mouse":   {"name": "Мышка",  "cost": 5000,   "color": GRAY,   "dmg": 0.10, "fire": 0.0,  "speed": 0.0,  "desc": "+10% урон"},
        "cat":     {"name": "Кот",    "cost": 25000,  "color": ORANGE, "dmg": 0.25, "fire": 0.05, "speed": 0.0,  "desc": "+25% урон, +5% скорострел"},
        "dog":     {"name": "Пёс",    "cost": 100000, "color": BROWN,  "dmg": 0.50, "fire": 0.10, "speed": 0.10, "desc": "+50% урон, +10% скорострел/скорость"},
        "dragon":  {"name": "Дракон", "cost": 400000, "color": RED,    "dmg": 1.00, "fire": 0.20, "speed": 0.15, "desc": "+100% урон, +20% скорострел"},
        "phoenix": {"name": "Феникс", "cost": 1000000,"color": YELLOW, "dmg": 2.00, "fire": 0.40, "speed": 0.40, "desc": "СУПЕР ПИТОМЕЦ"},
    }

    class Pet:
        __slots__ = ('type', 'owner', 'angle', 'orbit_speed', 'orbit_radius', 'radius', 'pos', 'color')
        def __init__(self, p_type, owner):
            self.type = p_type; self.owner = owner
            self.angle = random.uniform(0, math.pi*2)
            self.orbit_speed = random.uniform(1.5, 3.0)
            self.orbit_radius = 50; self.radius = 10
            self.pos = pygame.Vector2(0, 0); self.color = PET_DATA[p_type]["color"]
        def update(self):
            self.angle += 0.03 * self.orbit_speed
            self.pos.x = self.owner.pos.x + math.cos(self.angle) * self.orbit_radius
            self.pos.y = self.owner.pos.y + math.sin(self.angle) * self.orbit_radius
        def draw(self, s):
            pygame.draw.circle(s, self.color, (int(self.pos.x), int(self.pos.y)), self.radius)
            pygame.draw.circle(s, WHITE, (int(self.pos.x), int(self.pos.y)), self.radius, 2)

    WEAPON_DATA = {
        "pistol":  {"name": "ПИСТОЛЕТ", "cost": 0,     "dmg": 10,  "delay": 4,  "bullets": 1, "spread": 0,  "color": GREEN,   "explosive": False, "pierce": False, "ricochet": False, "perk": "Базовое"},
        "shotgun": {"name": "ДРОБОВИК", "cost": 2000,  "dmg": 8,   "delay": 16, "bullets": 5, "spread": 25, "color": ORANGE,  "explosive": False, "pierce": False, "ricochet": False, "perk": "5 пуль"},
        "laser":   {"name": "ЛАЗЕР",    "cost": 5000,  "dmg": 20,  "delay": 2,  "bullets": 1, "spread": 0,  "color": CYAN,    "explosive": False, "pierce": False, "ricochet": False, "perk": "Быстро"},
        "rocket":  {"name": "РАКЕТНИЦА","cost": 15000, "dmg": 40,  "delay": 30, "bullets": 1, "spread": 0,  "color": PURPLE,  "explosive": True,  "pierce": False, "ricochet": False, "perk": "AoE"},
        "smg":     {"name": "ПУЛЕМЁТ",  "cost": 8000,  "dmg": 6,   "delay": 1,  "bullets": 1, "spread": 8,  "color": YELLOW,  "explosive": False, "pierce": False, "ricochet": False, "perk": "60/сек"},
        "sniper":  {"name": "СНАЙПЕРКА","cost": 20000, "dmg": 100, "delay": 35, "bullets": 1, "spread": 0,  "color": WHITE,   "explosive": False, "pierce": True,  "ricochet": False, "perk": "Пробивает"},
        "plasma":  {"name": "ПЛАЗМА",   "cost": 30000, "dmg": 30,  "delay": 15, "bullets": 1, "spread": 0,  "color": MAGENTA, "explosive": True,  "pierce": False, "ricochet": False, "perk": "Плазма"},
        "fan":     {"name": "ВЕЕР",     "cost": 12000, "dmg": 8,   "delay": 8,  "bullets": 3, "spread": 20, "color": RED,     "explosive": False, "pierce": False, "ricochet": False, "perk": "3 пули"},
        "ricochet_gun": {"name": "РИКОШЕТ", "cost": 25000, "dmg": 15, "delay": 6, "bullets": 1, "spread": 0, "color": TEAL, "explosive": False, "pierce": False, "ricochet": True, "perk": "Отскок"},
    }
    WEAPON_ORDER = ["pistol", "shotgun", "laser", "rocket", "smg", "sniper", "plasma", "fan", "ricochet_gun"]

    MODES = [
        {"id": "WAVES", "name": "ВОЛНЫ", "color": BLUE},
        {"id": "BERSERK", "name": "БЕРСЕРК", "color": RED},
        {"id": "MATCH", "name": "СПИЧКА", "color": ORANGE},
        {"id": "HORDE", "name": "ОРДА", "color": GREEN},
        {"id": "BOSS_RUSH", "name": "БОСС РАШ", "color": MAGENTA},
        {"id": "HARDCORE", "name": "ХАРДКОР", "color": PURPLE},
        {"id": "BUILD", "name": "СТРОИТЕЛЬСТВО", "color": GOLD},
        {"id": "CHAOS", "name": "ХАОС", "color": CRIMSON},
    ]

    def get_mode_name(mid):
        return next((m["name"] for m in MODES if m["id"] == mid), mid)

    def press_feedback(r):
        global pressed_btn_rect, pressed_btn_until
        pressed_btn_rect = r; pressed_btn_until = pygame.time.get_ticks() + 150

    def show_shop_msg(t, until=2000):
        global shop_message, shop_message_until
        shop_message = t; shop_message_until = pygame.time.get_ticks() + until

    def add_particles(x, y, color, count, gravity=0):
        space = MAX_PARTICLES - len(particles)
        if space <= 0: return
        for _ in range(min(count, space)):
            particles.append(Particle(x, y, color, gravity))

    def add_float_text(x, y, text, color, fnt=None):
        if len(floating_texts) >= MAX_FLOAT_TEXTS: return
        floating_texts.append(FloatingText(x, y, text, color, fnt))

    def score_str():
        return "∞" if player.infinite_score else str(score)

    def try_purchase(cost):
        global score
        if player.infinite_score: return True
        if score < cost: return False
        score -= cost; return True

    def fix_touch(ev_x, ev_y):
        if ev_x > 1.5 or ev_y > 1.5: return ev_x, ev_y
        return ev_x * WIDTH, ev_y * HEIGHT

    # ============ СТРУКТУРЫ ДЛЯ СТРОИТЕЛЬСТВА ============
    class BuildStruct:
        __slots__ = ('type', 'pos', 'rect', 'hp', 'max_hp', 'color', 'radius', 'shoot_cd')
        def __init__(self, x, y, b_type):
            self.type = b_type
            self.pos = pygame.Vector2(x, y)
            if b_type == 'wall':
                self.rect = pygame.Rect(x - 25, y - 25, 50, 50)
                self.hp = 300; self.max_hp = 300; self.color = WALL_COLOR
                self.radius = 25
            else:
                self.rect = pygame.Rect(x - 15, y - 15, 30, 30)
                self.hp = 100; self.max_hp = 100; self.color = CYAN
                self.radius = 15
            self.shoot_cd = 0

        def update(self, player, enemies):
            if self.hp <= 0: return False
            if self.type == 'turret':
                if self.shoot_cd > 0: self.shoot_cd -= 1
                else:
                    # Поиск ближайшего врага
                    target = None
                    min_dist = 300
                    for e in enemies:
                        d = self.pos.distance_to(e.pos)
                        if d < min_dist:
                            min_dist = d; target = e
                    if target is not None:
                        v = target.pos - self.pos
                        if v.length() > 0:
                            bullets.append(Bullet(self.pos.x, self.pos.y, v.x, v.y, 15, CYAN))
                            self.shoot_cd = 20
            return True

        def draw(self, s):
            if self.hp <= 0: return
            if self.type == 'wall':
                pygame.draw.rect(s, self.color, self.rect)
                pygame.draw.rect(s, DARK_GRAY, self.rect, 3)
                # Полоска прочности
                ratio = self.hp / self.max_hp
                if ratio < 1:
                    pygame.draw.rect(s, RED, (self.rect.x, self.rect.y - 6, self.rect.w * ratio, 3))
            else:
                pygame.draw.circle(s, self.color, (int(self.pos.x), int(self.pos.y)), self.radius)
                pygame.draw.circle(s, DARK_GRAY, (int(self.pos.x), int(self.pos.y)), self.radius, 2)
                pygame.draw.circle(s, BLACK, (int(self.pos.x), int(self.pos.y)), 5)
                ratio = self.hp / self.max_hp
                if ratio < 1:
                    pygame.draw.rect(s, RED, (self.pos.x - 15, self.pos.y - 20, 30 * ratio, 3))

    class Player:
        def __init__(self, x, y):
            self.pos = pygame.Vector2(x, y); self.radius = 20
            self.base_speed = 7; self.speed = self.base_speed
            self.shoot_cd = 0; self.weapon_dmg = 10; self.bombs = 5
            self.hp = 100; self.max_hp = 100
            self.shield = 0; self.max_shield = 0
            self.speed_boost_timer = 0; self.triple_shot_timer = 0
            self.unlocked_weapons = ["pistol"]; self.weapon_id = "pistol"
            self.auto_shoot = False
            self.dash_cd = 0; self.dash_timer = 0; self.invulnerable = False
            self.shield_timer = 0
            self.god_mode = True
            self.toggle_speed = False; self.toggle_double = False; self.toggle_triple = False
            self.infinite_score = False; self.game_mode = "WAVES"
            self.angle = 0; self.barrel_angle = 0
            self.pets_owned = set()
            self.pet_dmg_mult = 1.0; self.pet_fire_mult = 1.0; self.pet_speed_mult = 1.0
            self.crit_chance = 0.10
            self.rage = 0.0; self.rage_active_timer = 0
            self.trail = []
            self.walk_timer = 0.0
            self.recoil_timer = 0
            self.pod_angle = 0.0
            self.regen_counter = 0
            self.magnet_range = 60

        def apply_skill_bonuses(self):
            dmg_bonus = skill_levels.get("dmg", 0) * 0.10
            self.weapon_dmg = 10 + int(10 * dmg_bonus)
            self.max_hp = 100 + skill_levels.get("hp", 0) * 20
            self.max_shield = skill_levels.get("shield", 0) * 25
            self.crit_chance = 0.10 + skill_levels.get("crit", 0) * 0.05
            self.magnet_range = 60 + skill_levels.get("magnet", 0) * 40
            if self.hp > self.max_hp: self.hp = self.max_hp

        def get_weapon(self):
            if self.game_mode == "BERSERK": return WEAPON_DATA["laser"]
            if self.weapon_id not in WEAPON_DATA: return WEAPON_DATA["pistol"]
            return WEAPON_DATA[self.weapon_id]

        def cycle_weapon(self):
            if not self.unlocked_weapons: return
            try:
                idx = self.unlocked_weapons.index(self.weapon_id)
                idx = (idx + 1) % len(self.unlocked_weapons)
                self.weapon_id = self.unlocked_weapons[idx]
            except ValueError:
                self.weapon_id = self.unlocked_weapons[0]

        def recalc_pet_buffs(self):
            self.pet_dmg_mult = 1.0; self.pet_fire_mult = 1.0; self.pet_speed_mult = 1.0
            for pid in self.pets_owned:
                d = PET_DATA[pid]
                self.pet_dmg_mult += d["dmg"]; self.pet_fire_mult += d["fire"]; self.pet_speed_mult += d["speed"]

        def get_barrel_geometry(self):
            return (self.radius * 2, self.radius + self.radius * 4)

        def update(self, move_vec, shoot_dir, walls, lavas):
            if self.speed_boost_timer > 0: self.speed_boost_timer -= 1
            if self.triple_shot_timer > 0: self.triple_shot_timer -= 1
            if self.dash_cd > 0: self.dash_cd -= 1
            if self.shield_timer > 0: self.shield_timer -= 1
            self.invulnerable = self.dash_timer > 0 or self.rage_active_timer > 0 or self.shield_timer > 0
            if self.dash_timer > 0: self.dash_timer -= 1
            if self.rage_active_timer > 0: self.rage_active_timer -= 1
            if self.recoil_timer > 0: self.recoil_timer -= 1

            regen_lvl = skill_levels.get("regen", 0)
            if regen_lvl > 0 and self.hp < self.max_hp:
                self.regen_counter += 1
                if self.regen_counter >= 60:
                    self.regen_counter = 0
                    self.hp = min(self.max_hp, self.hp + regen_lvl * 0.3)

            speed_mult = 1.8 if (self.speed_boost_timer > 0 or self.toggle_speed) else 1.0
            if self.dash_timer > 0: speed_mult = 4.0
            if self.rage_active_timer > 0: speed_mult *= 1.5
            spd_lvl = skill_levels.get("speed", 0)
            speed_mult *= (1 + spd_lvl * 0.06)
            self.speed = self.base_speed * speed_mult * self.pet_speed_mult

            self.trail.append((self.pos.x, self.pos.y))
            if len(self.trail) > 6: self.trail.pop(0)

            if move_vec.length() > 0:
                old_x, old_y = self.pos.x, self.pos.y
                self.pos += move_vec * self.speed
                self.walk_timer += 0.35
                p_rect = pygame.Rect(self.pos.x-self.radius, old_y-self.radius, self.radius*2, self.radius*2)
                for w in walls:
                    if w.rect.colliderect(p_rect): self.pos.x = old_x; break
                p_rect = pygame.Rect(self.pos.x-self.radius, self.pos.y-self.radius, self.radius*2, self.radius*2)
                for w in walls:
                    if w.rect.colliderect(p_rect): self.pos.y = old_y; break
                # Столкновение с постройками
                for st in structures:
                    if st.hp > 0 and st.rect.colliderect(p_rect):
                        self.pos.y = old_y; break
            else:
                self.walk_timer *= 0.9

            self.pos.x = max(self.radius, min(WIDTH-self.radius, self.pos.x))
            self.pos.y = max(self.radius, min(HEIGHT-self.radius, self.pos.y))

            target = self.angle
            if shoot_dir.length() > 0.3: target = math.atan2(shoot_dir.y, shoot_dir.x)
            elif move_vec.length() > 0.1: target = math.atan2(move_vec.y, move_vec.x)
            diff = target - self.barrel_angle
            while diff > math.pi: diff -= math.pi * 2
            while diff < -math.pi: diff += math.pi * 2
            self.barrel_angle += diff * 0.3
            self.angle = self.barrel_angle
            self.pod_angle += 0.06

            if not self.god_mode and not self.invulnerable:
                for lv in lavas:
                    if lv.rect.collidepoint(self.pos.x, self.pos.y):
                        lv.damage_timer += 1
                        if lv.damage_timer > 10:
                            damage_player(5)
                            lv.damage_timer = 0
                        break

            if self.shoot_cd > 0: self.shoot_cd -= 1

            if shoot_dir.length() > 0.3 and self.shoot_cd <= 0:
                w = self.get_weapon()
                base_angle = math.atan2(shoot_dir.y, shoot_dir.x)
                nb = w["bullets"]; spread = w["spread"]
                if self.triple_shot_timer > 0 or self.toggle_triple: nb = max(nb, 3); spread = 15
                elif self.toggle_double: nb = max(nb, 2); spread = 10

                dmg_mult = 3.0 if self.rage_active_timer > 0 else 1.0
                base_dmg = int((w["dmg"] + self.weapon_dmg) * self.pet_dmg_mult * dmg_mult)
                b_color = RED if self.rage_active_timer > 0 else w["color"]

                _, bl = self.get_barrel_geometry()
                sx = self.pos.x + math.cos(base_angle) * bl
                sy = self.pos.y + math.sin(base_angle) * bl

                is_explosive = w["explosive"] or (skill_levels.get("explosive", 0) > 0)
                is_pierce = w["pierce"] or (skill_levels.get("pierce", 0) > 0)
                is_ricochet = w["ricochet"] or (skill_levels.get("ricochet", 0) > 0)
                is_burn = skill_levels.get("burn", 0) > 0
                is_freeze = skill_levels.get("freeze", 0) > 0

                if len(bullets) < MAX_BULLETS:
                    if nb > 1:
                        step = spread / (nb-1) if nb > 1 else 0
                        start = base_angle - math.radians(spread/2)
                        for i in range(nb):
                            a = start + math.radians(step * i)
                            bullets.append(Bullet(sx, sy, math.cos(a), math.sin(a), base_dmg, b_color, is_explosive, is_pierce, is_ricochet, is_burn, is_freeze))
                    else:
                        bullets.append(Bullet(sx, sy, math.cos(base_angle), math.sin(base_angle), base_dmg, b_color, is_explosive, is_pierce, is_ricochet, is_burn, is_freeze))

                self.recoil_timer = 5
                play_snd('shoot', 30)

                fire_mult = self.pet_fire_mult * (1 + skill_levels.get("firerate", 0) * 0.08)
                if self.game_mode == "BERSERK": self.shoot_cd = 1
                else: self.shoot_cd = max(1, int(w["delay"] / fire_mult))

        def draw(self, s):
            for i, (tx, ty) in enumerate(self.trail):
                if i >= len(self.trail) - 1: continue
                r = max(1, int(self.radius * (i/len(self.trail)) * 0.7))
                tc = RED if self.rage_active_timer > 0 else DARK_GRAY
                pygame.draw.circle(s, tc, (int(tx), int(ty)), r)

            color = self.get_weapon()["color"]
            if self.triple_shot_timer > 0 or self.toggle_triple: color = MAGENTA
            elif self.toggle_double: color = ORANGE
            if self.invulnerable and self.rage_active_timer <= 0: color = WHITE
            if self.rage_active_timer > 0: color = RED

            bob = math.sin(self.walk_timer) * self.radius * 0.1
            recoil_off = self.recoil_timer / 5.0 * 12
            bx = self.pos.x; by = self.pos.y + bob

            bt, bl = self.get_barrel_geometry()
            bl_vis = bl - recoil_off
            dx = math.cos(self.angle); dy = math.sin(self.angle)
            px = -dy; py = dx
            ht = bt / 2

            dim_c = ((color[0]+60)//2, (color[1]+60)//2, (color[2]+60)//2)
            ssx = bx + dx*bl_vis; ssy = by + dy*bl_vis
            pygame.draw.line(s, dim_c, (ssx, ssy), (ssx + dx*600, ssy + dy*600), 1)

            b1 = (bx + px*ht, by + py*ht); b2 = (bx - px*ht, by - py*ht)
            b3 = (bx + dx*bl_vis - px*ht, by + dy*bl_vis - py*ht)
            b4 = (bx + dx*bl_vis + px*ht, by + dy*bl_vis + py*ht)
            pygame.draw.polygon(s, DARK_GRAY, [b1, b2, b3, b4])
            pygame.draw.polygon(s, color, [b1, b2, b3, b4], 2)

            tip_x = bx + dx*bl_vis; tip_y = by + dy*bl_vis
            pygame.draw.circle(s, BLACK, (int(tip_x), int(tip_y)), int(ht))
            pygame.draw.circle(s, color, (int(tip_x), int(tip_y)), int(ht), 2)

            pod_offset = self.radius * 2 + 4
            pod_radius = self.radius
            pod_inner = int(pod_radius * 0.45)
            pod_pulse = 1 + math.sin(self.pod_angle * 2) * 0.08
            for side in (1, -1):
                pod_x = bx + px * pod_offset * side
                pod_y = by + py * pod_offset * side
                pr = int(pod_radius * pod_pulse)
                pygame.draw.circle(s, DARK_GRAY, (int(pod_x), int(pod_y)), pr)
                pygame.draw.circle(s, color, (int(pod_x), int(pod_y)), pr, 2)
                inner_x = pod_x + math.cos(self.pod_angle) * pod_inner * 0.4
                inner_y = pod_y + math.sin(self.pod_angle) * pod_inner * 0.4
                pygame.draw.circle(s, BLACK, (int(inner_x), int(inner_y)), pod_inner)

            pygame.draw.circle(s, color, (int(bx), int(by)), self.radius)
            pygame.draw.circle(s, DARK_GRAY, (int(bx), int(by)), self.radius // 2)

            if self.shield > 0:
                sh_ratio = self.shield / max(1, self.max_shield)
                pygame.draw.circle(s, SILVER, (int(bx), int(by)), self.radius + 4, max(1, int(4 * sh_ratio)))

            if self.rage_active_timer > 0:
                pulse = math.sin(pygame.time.get_ticks() / 100) * 3
                pygame.draw.circle(s, RED, (int(bx), int(by)), self.radius + 8 + int(pulse), 2)

    class Bullet:
        __slots__ = ('pos', 'vel', 'radius', 'dmg', 'color', 'is_rocket', 'pierce', 'ricochet', 'burn', 'freeze', 'hit_enemies', 'lifetime', 'bounces')
        def __init__(self, x, y, dx, dy, dmg, color, is_rocket=False, pierce=False, ricochet=False, burn=False, freeze=False):
            self.pos = pygame.Vector2(x, y)
            self.vel = pygame.Vector2(dx, dy).normalize() * (10 if is_rocket else 18)
            self.radius = 8 if is_rocket else (5 if dmg < 20 else 4)
            self.dmg = dmg; self.color = color; self.is_rocket = is_rocket
            self.pierce = pierce; self.ricochet = ricochet
            self.burn = burn; self.freeze = freeze
            self.hit_enemies = set() if (pierce or ricochet) else None
            self.lifetime = 200; self.bounces = 0
        def update(self, walls, structures):
            self.pos += self.vel
            self.lifetime -= 1
            if self.lifetime <= 0: return False
            if self.pos.x < 0 or self.pos.x > WIDTH or self.pos.y < 0 or self.pos.y > HEIGHT: return False
            r = pygame.Rect(self.pos.x-self.radius, self.pos.y-self.radius, self.radius*2, self.radius*2)
            for w in walls:
                if w.rect.colliderect(r):
                    if self.is_rocket:
                        create_explosion(self.pos.x, self.pos.y)
                        return False
                    if self.ricochet and self.bounces < 2:
                        if abs(self.pos.x - w.rect.left) < self.radius or abs(self.pos.x - w.rect.right) < self.radius:
                            self.vel.x = -self.vel.x
                        else: self.vel.y = -self.vel.y
                        self.pos += self.vel * 2
                        self.bounces += 1
                        return True
                    return False
            for st in structures:
                if st.hp > 0 and st.rect.colliderect(r):
                    if st.type == 'wall':
                        return False # Пули игрока не бьют стены
            return True
        def draw(self, s):
            pygame.draw.circle(s, self.color, (int(self.pos.x), int(self.pos.y)), self.radius)

    class EnemyBullet:
        __slots__ = ('pos', 'vel', 'radius', 'color')
        def __init__(self, x, y, dx, dy, color=RED):
            self.pos = pygame.Vector2(x, y)
            self.vel = pygame.Vector2(dx, dy).normalize() * 7
            self.radius = 7; self.color = color
        def update(self, walls, structures):
            self.pos += self.vel
            if self.pos.x < 0 or self.pos.x > WIDTH or self.pos.y < 0 or self.pos.y > HEIGHT: return False
            r = pygame.Rect(self.pos.x-self.radius, self.pos.y-self.radius, self.radius*2, self.radius*2)
            for w in walls:
                if w.rect.colliderect(r): return False
            for st in structures:
                if st.hp > 0 and st.rect.colliderect(r):
                    st.hp -= 10
                    return False
            return True
        def draw(self, s):
            pygame.draw.circle(s, self.color, (int(self.pos.x), int(self.pos.y)), self.radius)

    class PowerUp:
        __slots__ = ('pos', 'radius', 'type', 'life')
        def __init__(self, x, y, p_type):
            self.pos = pygame.Vector2(x, y); self.radius = 20; self.type = p_type; self.life = 700
        def update(self):
            self.life -= 1; return self.life > 0
        def draw(self, s):
            pulse = math.sin(pygame.time.get_ticks() / 100.0) * 2
            r = int(self.radius + pulse)
            if self.type == 'speed': c, t = CYAN, "S"
            elif self.type == 'triple': c, t = MAGENTA, "3"
            else: c, t = GREEN, "+"
            pygame.draw.circle(s, c, (int(self.pos.x), int(self.pos.y)), r)
            pygame.draw.circle(s, WHITE, (int(self.pos.x), int(self.pos.y)), r, 2)
            sf = cached_text(t, BLACK, small_font)
            s.blit(sf, sf.get_rect(center=(self.pos.x, self.pos.y)))

    class Enemy:
        __slots__ = ('pos', 'radius', 'speed', 'hp', 'max_hp', 'color', 'score_val',
                     'attack_cd', 'angle', 'walk_timer', 'hit_flash', 'spawn_timer',
                     'burn_timer', 'freeze_timer', 'slow_factor', 'xp_value')
        def __init__(self, x, y):
            self.pos = pygame.Vector2(x, y); self.radius = 15
            self.speed = random.uniform(1.5, 3.5)
            self.hp = 20; self.max_hp = 20
            self.color = RED; self.score_val = 10
            self.attack_cd = 0; self.angle = 0
            self.walk_timer = random.uniform(0, 10)
            self.hit_flash = 0; self.spawn_timer = 15
            self.burn_timer = 0; self.freeze_timer = 0
            self.slow_factor = 1.0; self.xp_value = 5
        def apply_status(self):
            if self.burn_timer > 0:
                self.burn_timer -= 1
                if self.burn_timer % 30 == 0:
                    self.hp -= skill_levels.get("burn", 0) * 3
            if self.freeze_timer > 0:
                self.freeze_timer -= 1
                self.slow_factor = 0.4
            else:
                self.slow_factor = 1.0
        def update(self, player, walls, structures):
            if self.hit_flash > 0: self.hit_flash -= 1
            if self.spawn_timer > 0: self.spawn_timer -= 1
            self.apply_status()
            d = player.pos - self.pos
            if d.length() > 0:
                self.angle = math.atan2(d.y, d.x)
                old_x, old_y = self.pos.x, self.pos.y
                move_speed = self.speed * self.slow_factor
                self.pos += d.normalize() * move_speed
                self.walk_timer += move_speed * 0.15
                
                r = pygame.Rect(self.pos.x-self.radius, old_y-self.radius, self.radius*2, self.radius*2)
                for w in walls:
                    if w.rect.colliderect(r): self.pos.x = old_x; break
                r = pygame.Rect(self.pos.x-self.radius, self.pos.y-self.radius, self.radius*2, self.radius*2)
                for w in walls:
                    if w.rect.colliderect(r): self.pos.y = old_y; break
                
                # Столкновение с постройками
                for st in structures:
                    if st.hp > 0 and st.rect.colliderect(r):
                        st.hp -= 2 * self.slow_factor
                        if random.random() < 0.1: add_particles(self.pos.x, self.pos.y, WHITE, 1)
                        # Отталкивание
                        self.pos = pygame.Vector2(old_x, old_y)
                        break
                        
            if self.attack_cd > 0: self.attack_cd -= 1
            if self.pos.distance_to(player.pos) < self.radius + player.radius:
                if self.attack_cd <= 0:
                    damage_player(10)
                    self.attack_cd = 60
        def get_scale(self):
            return 1.0 if self.spawn_timer <= 0 else 1.0 - self.spawn_timer/15.0
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            if self.burn_timer > 0: color = ORANGE
            elif self.freeze_timer > 0: color = CYAN
            bob = math.sin(self.walk_timer) * r * 0.15
            cx, cy = self.pos.x, self.pos.y + bob
            leg_swing = math.sin(self.walk_timer * 2) * r * 0.35
            pygame.draw.circle(s, color, (int(cx - r*0.4 + leg_swing), int(cy + r*0.85)), max(1, int(r*0.28)))
            pygame.draw.circle(s, color, (int(cx + r*0.4 - leg_swing), int(cy + r*0.85)), max(1, int(r*0.28)))
            bw_ = int(r * (1 + math.sin(self.walk_timer*2)*0.06))
            bh_ = int(r * (1 - math.sin(self.walk_timer*2)*0.06))
            pygame.draw.ellipse(s, color, (cx-bw_, cy-bh_, bw_*2, bh_*2))
            pygame.draw.ellipse(s, DARK_GRAY, (cx-bw_, cy-bh_, bw_*2, bh_*2), 2)
            ex_off = math.cos(self.angle) * r * 0.15
            ey_off = math.sin(self.angle) * r * 0.15
            eye_y = cy - r*0.15
            pygame.draw.circle(s, WHITE, (int(cx - r*0.32), int(eye_y)), max(1, int(r*0.24)))
            pygame.draw.circle(s, WHITE, (int(cx + r*0.32), int(eye_y)), max(1, int(r*0.24)))
            pygame.draw.circle(s, BLACK, (int(cx - r*0.32 + ex_off), int(eye_y + ey_off)), max(1, int(r*0.13)))
            pygame.draw.circle(s, BLACK, (int(cx + r*0.32 + ex_off), int(eye_y + ey_off)), max(1, int(r*0.13)))

    class KamikazeEnemy(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 12; self.speed = 4.5; self.hp = 10; self.max_hp = 10
            self.color = YELLOW; self.score_val = 15
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            pulse = 1 + math.sin(self.walk_timer * 3) * 0.12
            pr = int(r * pulse)
            pygame.draw.circle(s, color, (int(cx), int(cy)), pr)
            pygame.draw.circle(s, DARK_GRAY, (int(cx), int(cy)), pr, 2)
            fx = cx + math.cos(self.angle - math.pi/2) * pr * 0.7
            fy = cy + math.sin(self.angle - math.pi/2) * pr * 0.7
            fex = fx + math.cos(self.angle - math.pi/2) * r * 0.8
            fey = fy + math.sin(self.angle - math.pi/2) * r * 0.8
            pygame.draw.line(s, DARK_GRAY, (fx, fy), (fex, fey), 2)
            spark_r = 3 + abs(math.sin(pygame.time.get_ticks()/80.0)) * 3
            pygame.draw.circle(s, ORANGE, (int(fex), int(fey)), int(spark_r))
            pygame.draw.circle(s, YELLOW, (int(fex), int(fey)), max(1, int(spark_r*0.5)))
            pygame.draw.circle(s, BLACK, (int(cx - r*0.3), int(cy - r*0.15)), max(1, int(r*0.15)))
            pygame.draw.circle(s, BLACK, (int(cx + r*0.3), int(cy - r*0.15)), max(1, int(r*0.15)))

    class ShooterEnemy(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.speed = 1.8; self.hp = 30; self.max_hp = 30
            self.color = ORANGE; self.score_val = 25
            self.shoot_cd = random.randint(30, 90)
        def update(self, player, walls, structures):
            if self.hit_flash > 0: self.hit_flash -= 1
            if self.spawn_timer > 0: self.spawn_timer -= 1
            self.apply_status()
            d = player.pos - self.pos; dist = d.length()
            if dist > 0:
                self.angle = math.atan2(d.y, d.x)
                self.walk_timer += 0.08
            if dist > 250:
                if dist > 0: self.pos += d.normalize() * self.speed * self.slow_factor
            elif dist < 150:
                if dist > 0: self.pos -= d.normalize() * self.speed * self.slow_factor
            if self.shoot_cd > 0: self.shoot_cd -= 1
            else:
                if dist < 400 and len(enemy_bullets) < MAX_ENEMY_BULLETS:
                    enemy_bullets.append(EnemyBullet(self.pos.x, self.pos.y, d.x, d.y))
                    self.shoot_cd = 90
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            if self.freeze_timer > 0: color = CYAN
            elif self.burn_timer > 0: color = ORANGE
            cx, cy = self.pos.x, self.pos.y
            pygame.draw.rect(s, color, (cx-r*0.8, cy-r*0.8, r*1.6, r*1.6), border_radius=int(r*0.3))
            pygame.draw.rect(s, DARK_GRAY, (cx-r*0.8, cy-r*0.8, r*1.6, r*1.6), 2, border_radius=int(r*0.3))
            ex_off = math.cos(self.angle) * r * 0.25
            ey_off = math.sin(self.angle) * r * 0.25
            pygame.draw.circle(s, WHITE, (int(cx), int(cy)), int(r*0.5))
            pygame.draw.circle(s, DARK_GRAY, (int(cx), int(cy)), int(r*0.5), 2)
            pygame.draw.circle(s, RED, (int(cx + ex_off), int(cy + ey_off)), int(r*0.25))
            pygame.draw.circle(s, BLACK, (int(cx + ex_off), int(cy + ey_off)), max(1, int(r*0.1)))
            bx = cx + math.cos(self.angle) * r * 1.1
            by = cy + math.sin(self.angle) * r * 1.1
            pygame.draw.circle(s, DARK_GRAY, (int(bx), int(by)), int(r*0.25))

    class SplitterEnemy(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 18; self.speed = 2.0; self.hp = 40; self.max_hp = 40
            self.color = TEAL; self.score_val = 20
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            if self.freeze_timer > 0: color = CYAN
            elif self.burn_timer > 0: color = ORANGE
            cx, cy = self.pos.x, self.pos.y
            bob = math.sin(self.walk_timer) * r * 0.15
            cy += bob
            points = [(cx, cy-r), (cx+r, cy), (cx, cy+r), (cx-r, cy)]
            pygame.draw.polygon(s, color, points)
            pygame.draw.polygon(s, DARK_GRAY, points, 2)
            inner = [(cx, cy-r*0.5), (cx+r*0.5, cy), (cx, cy+r*0.5), (cx-r*0.5, cy)]
            pygame.draw.polygon(s, WHITE, inner, 1)
            pygame.draw.circle(s, WHITE, (int(cx), int(cy)), int(r*0.25))
            pygame.draw.circle(s, BLACK, (int(cx), int(cy)), max(1, int(r*0.12)))

    class GhostEnemy(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 16; self.speed = 2.5; self.hp = 25; self.max_hp = 25
            self.color = (200, 200, 255); self.score_val = 30
        def update(self, player, walls, structures):
            if self.hit_flash > 0: self.hit_flash -= 1
            if self.spawn_timer > 0: self.spawn_timer -= 1
            self.apply_status()
            d = player.pos - self.pos
            if d.length() > 0:
                self.angle = math.atan2(d.y, d.x)
                self.pos += d.normalize() * self.speed * self.slow_factor
                self.walk_timer += 0.1
            if self.attack_cd > 0: self.attack_cd -= 1
            if self.pos.distance_to(player.pos) < self.radius + player.radius:
                if self.attack_cd <= 0:
                    damage_player(8)
                    self.attack_cd = 70
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            bob = math.sin(self.walk_timer) * r * 0.2
            cy += bob
            pygame.draw.circle(s, color, (int(cx), int(cy)), int(r), 2)
            pygame.draw.circle(s, DARK_GRAY, (int(cx), int(cy)), int(r*0.7), 1)
            for i in range(3):
                wx = cx - r*0.6 + i * r*0.6
                wy = cy + r + math.sin(self.walk_timer*2 + i) * r*0.2
                pygame.draw.circle(s, color, (int(wx), int(wy)), 3)
            pygame.draw.circle(s, BLACK, (int(cx - r*0.3), int(cy - r*0.1)), max(1, int(r*0.13)))
            pygame.draw.circle(s, BLACK, (int(cx + r*0.3), int(cy - r*0.1)), max(1, int(r*0.13)))

    class HealerEnemy(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 14; self.speed = 2.0; self.hp = 60; self.max_hp = 60
            self.color = LIME; self.score_val = 35
            self.heal_cd = 180
        def update(self, player, walls, structures):
            if self.hit_flash > 0: self.hit_flash -= 1
            if self.spawn_timer > 0: self.spawn_timer -= 1
            self.apply_status()
            d = player.pos - self.pos
            if d.length() > 0:
                self.angle = math.atan2(d.y, d.x)
                if d.length() > 300: self.pos += d.normalize() * self.speed * self.slow_factor
                elif d.length() < 200: self.pos -= d.normalize() * self.speed * self.slow_factor
                self.walk_timer += 0.05
            if self.heal_cd > 0: self.heal_cd -= 1
            else:
                self.heal_cd = 180
                healed = 0
                for e in enemies:
                    if e is self: continue
                    if e.pos.distance_to(self.pos) < 150:
                        e.hp = min(e.max_hp, e.hp + 20)
                        healed += 1
                        add_particles(e.pos.x, e.pos.y, LIME, 3)
                if healed > 0: add_particles(self.pos.x, self.pos.y, LIME, 5)
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            bob = math.sin(self.walk_timer) * r * 0.1
            cy += bob
            pygame.draw.circle(s, color, (int(cx), int(cy)), int(r))
            pygame.draw.circle(s, DARK_GRAY, (int(cx), int(cy)), int(r), 2)
            pygame.draw.rect(s, WHITE, (cx - r*0.15, cy - r*0.5, r*0.3, r*1.0))
            pygame.draw.rect(s, WHITE, (cx - r*0.5, cy - r*0.15, r*1.0, r*0.3))

    class BomberEnemy(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 16; self.speed = 1.5; self.hp = 35; self.max_hp = 35
            self.color = CRIMSON; self.score_val = 30
            self.throw_cd = random.randint(60, 120)
        def update(self, player, walls, structures):
            if self.hit_flash > 0: self.hit_flash -= 1
            if self.spawn_timer > 0: self.spawn_timer -= 1
            self.apply_status()
            d = player.pos - self.pos; dist = d.length()
            if dist > 0:
                self.angle = math.atan2(d.y, d.x)
                self.walk_timer += 0.06
            if dist > 250:
                if dist > 0: self.pos += d.normalize() * self.speed * self.slow_factor
            elif dist < 180:
                if dist > 0: self.pos -= d.normalize() * self.speed * self.slow_factor
            if self.throw_cd > 0: self.throw_cd -= 1
            else:
                if dist < 400 and len(enemy_bullets) < MAX_ENEMY_BULLETS:
                    b = EnemyBullet(self.pos.x, self.pos.y, d.x, d.y, color=CRIMSON)
                    b.radius = 10
                    enemy_bullets.append(b)
                    self.throw_cd = 120
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            pygame.draw.circle(s, color, (int(cx), int(cy)), int(r))
            pygame.draw.circle(s, DARK_GRAY, (int(cx), int(cy)), int(r), 2)
            pygame.draw.line(s, BLACK, (cx-r*0.5, cy-r*0.5), (cx+r*0.5, cy+r*0.5), 2)
            pygame.draw.line(s, BLACK, (cx+r*0.5, cy-r*0.5), (cx-r*0.5, cy+r*0.5), 2)

    class TankEnemy(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 22; self.speed = 1.0; self.hp = 120; self.max_hp = 120
            self.color = (100, 50, 50); self.score_val = 50
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            bob = math.sin(self.walk_timer) * r * 0.08
            cy += bob
            pygame.draw.circle(s, color, (int(cx), int(cy)), int(r))
            pygame.draw.circle(s, DARK_GRAY, (int(cx), int(cy)), int(r), 3)
            for i in range(6):
                a = i * math.pi / 3
                ax = cx + math.cos(a) * r * 0.7
                ay = cy + math.sin(a) * r * 0.7
                pygame.draw.rect(s, DARK_GRAY, (ax-3, ay-3, 6, 6))
            pygame.draw.circle(s, RED, (int(cx), int(cy)), int(r*0.3))

    class MiniBoss(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 28; self.speed = 1.8; self.hp = 250; self.max_hp = 250
            self.color = MAGENTA; self.score_val = 200
            self.shoot_cd = 90
        def update(self, player, walls, structures):
            super().update(player, walls, structures)
            if self.shoot_cd > 0: self.shoot_cd -= 1
            else:
                if len(enemy_bullets) < MAX_ENEMY_BULLETS:
                    d = player.pos - self.pos; base = math.atan2(d.y, d.x)
                    for a in [-15, 0, 15, 30]:
                        ang = base + math.radians(a)
                        enemy_bullets.append(EnemyBullet(self.pos.x, self.pos.y, math.cos(ang), math.sin(ang), color=MAGENTA))
                self.shoot_cd = 100
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            bob = math.sin(self.walk_timer) * r * 0.1
            cy += bob
            for i in range(6):
                a = i * math.pi / 3 + self.walk_timer * 0.3
                sx = cx + math.cos(a) * r; sy = cy + math.sin(a) * r
                ex = cx + math.cos(a) * r * 1.25; ey = cy + math.sin(a) * r * 1.25
                pygame.draw.polygon(s, color, [(sx + math.cos(a+0.2)*r*0.15, sy + math.sin(a+0.2)*r*0.15), (ex, ey), (sx + math.cos(a-0.2)*r*0.15, sy + math.sin(a-0.2)*r*0.15)])
            pygame.draw.circle(s, color, (int(cx), int(cy)), int(r))
            pygame.draw.circle(s, WHITE, (int(cx), int(cy)), int(r), 2)
            pygame.draw.circle(s, BLACK, (int(cx - r*0.3), int(cy - r*0.1)), max(1, int(r*0.12)))
            pygame.draw.circle(s, BLACK, (int(cx + r*0.3), int(cy - r*0.1)), max(1, int(r*0.12)))
            bw, bh = 60, 6
            hp = max(0, self.hp / self.max_hp)
            pygame.draw.rect(s, DARK_GRAY, (cx - bw/2, cy - r - 12, bw, bh))
            pygame.draw.rect(s, MAGENTA, (cx - bw/2, cy - r - 12, bw * hp, bh))

    class Boss(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 40; self.speed = 1.5; self.hp = 500; self.max_hp = 500
            self.color = BLUE; self.score_val = 100
            self.shoot_cd = 120
        def update(self, player, walls, structures):
            super().update(player, walls, structures)
            if self.shoot_cd > 0: self.shoot_cd -= 1
            else:
                if len(enemy_bullets) < MAX_ENEMY_BULLETS:
                    d = player.pos - self.pos; base = math.atan2(d.y, d.x)
                    for a in [-20, 0, 20]:
                        ang = base + math.radians(a)
                        enemy_bullets.append(EnemyBullet(self.pos.x, self.pos.y, math.cos(ang), math.sin(ang)))
                self.shoot_cd = 120
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            bob = math.sin(self.walk_timer) * r * 0.08
            cy += bob
            for side in (-1, 1):
                hx = cx + side * r * 0.6; hy = cy - r * 0.7
                pygame.draw.polygon(s, color, [(hx-r*0.15, hy+r*0.4), (hx + side*r*0.2, hy-r*0.4), (hx+r*0.15, hy+r*0.4)])
            pygame.draw.circle(s, color, (int(cx), int(cy)), int(r))
            pygame.draw.circle(s, WHITE, (int(cx), int(cy)), int(r), 2)
            ey = cy - r*0.2
            pygame.draw.circle(s, WHITE, (int(cx - r*0.35), int(ey)), int(r*0.22))
            pygame.draw.circle(s, WHITE, (int(cx + r*0.35), int(ey)), int(r*0.22))
            exo = math.cos(self.angle) * r * 0.1; eyo = math.sin(self.angle) * r * 0.1
            pygame.draw.circle(s, BLACK, (int(cx - r*0.35 + exo), int(ey + eyo)), int(r*0.11))
            pygame.draw.circle(s, BLACK, (int(cx + r*0.35 + exo), int(ey + eyo)), int(r*0.11))
            pygame.draw.line(s, BLACK, (cx - r*0.55, cy - r*0.5), (cx - r*0.15, cy - r*0.4), 3)
            pygame.draw.line(s, BLACK, (cx + r*0.55, cy - r*0.5), (cx + r*0.15, cy - r*0.4), 3)
            bw, bh = 80, 8
            hp = max(0, self.hp / self.max_hp)
            pygame.draw.rect(s, DARK_GRAY, (self.pos.x - bw/2, self.pos.y - self.radius - 15, bw, bh))
            pygame.draw.rect(s, GREEN, (self.pos.x - bw/2, self.pos.y - self.radius - 15, bw * hp, bh))

    class PoisonBoss(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 35; self.speed = 2.0; self.hp = 600; self.max_hp = 600
            self.color = GREEN; self.score_val = 150
            self.lava_cd = 0
        def update(self, player, walls, structures):
            super().update(player, walls, structures)
            self.lava_cd += 1
            if self.lava_cd >= 30 and len(lavas) < MAX_LAVAS:
                lavas.append(Lava(self.pos.x - 20, self.pos.y - 20, 40, 40))
                self.lava_cd = 0
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            pts = []
            for i in range(12):
                a = i * math.pi * 2 / 12 + self.walk_timer * 0.1
                wob = r * (1 + math.sin(a * 3 + pygame.time.get_ticks()/200.0) * 0.1)
                pts.append((cx + math.cos(a)*wob, cy + math.sin(a)*wob))
            pygame.draw.polygon(s, color, pts)
            pygame.draw.polygon(s, WHITE, pts, 2)
            pygame.draw.circle(s, WHITE, (int(cx - r*0.3), int(cy - r*0.1)), int(r*0.22))
            pygame.draw.circle(s, WHITE, (int(cx + r*0.3), int(cy - r*0.1)), int(r*0.22))
            pygame.draw.circle(s, RED, (int(cx - r*0.3), int(cy - r*0.1)), int(r*0.11))
            pygame.draw.circle(s, RED, (int(cx + r*0.3), int(cy - r*0.1)), int(r*0.11))
            bw, bh = 80, 8
            hp = max(0, self.hp / self.max_hp)
            pygame.draw.rect(s, DARK_GRAY, (self.pos.x - bw/2, self.pos.y - self.radius - 15, bw, bh))
            pygame.draw.rect(s, GREEN, (self.pos.x - bw/2, self.pos.y - self.radius - 15, bw * hp, bh))

    class BerserkerBoss(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 30; self.speed = 4.0; self.hp = 400; self.max_hp = 400
            self.color = (255, 50, 50); self.score_val = 120
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            bob = math.sin(self.walk_timer * 1.5) * r * 0.1
            cy += bob
            for i in range(8):
                a = i * math.pi * 2 / 8
                sx = cx + math.cos(a) * r; sy = cy + math.sin(a) * r
                ex = cx + math.cos(a) * r * 1.4; ey = cy + math.sin(a) * r * 1.4
                pygame.draw.polygon(s, color, [(sx + math.cos(a+0.3)*r*0.2, sy + math.sin(a+0.3)*r*0.2), (ex, ey), (sx + math.cos(a-0.3)*r*0.2, sy + math.sin(a-0.3)*r*0.2)])
            pygame.draw.circle(s, color, (int(cx), int(cy)), int(r))
            pygame.draw.circle(s, YELLOW, (int(cx), int(cy)), int(r), 3)
            pygame.draw.line(s, BLACK, (cx - r*0.45, cy - r*0.15), (cx - r*0.1, cy - r*0.05), 3)
            pygame.draw.line(s, BLACK, (cx + r*0.45, cy - r*0.15), (cx + r*0.1, cy - r*0.05), 3)
            bw, bh = 80, 8
            hp = max(0, self.hp / self.max_hp)
            pygame.draw.rect(s, DARK_GRAY, (self.pos.x - bw/2, self.pos.y - self.radius - 15, bw, bh))
            pygame.draw.rect(s, RED, (self.pos.x - bw/2, self.pos.y - self.radius - 15, bw * hp, bh))

    class ShieldBoss(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 38; self.speed = 1.5
            self.hp = 500; self.max_hp = 500
            self.shield = 500; self.max_shield = 500
            self.shield_regen_cd = 0
            self.color = PURPLE; self.score_val = 200
            self.shoot_cd = 90
        def update(self, player, walls, structures):
            super().update(player, walls, structures)
            if self.shield_regen_cd > 0: self.shield_regen_cd -= 1
            elif self.shield < self.max_shield:
                self.shield = min(self.max_shield, self.shield + 2)
            if self.shoot_cd > 0: self.shoot_cd -= 1
            else:
                if len(enemy_bullets) < MAX_ENEMY_BULLETS:
                    for i in range(6):
                        ang = math.radians(i * 60)
                        enemy_bullets.append(EnemyBullet(self.pos.x, self.pos.y, math.cos(ang), math.sin(ang), color=PURPLE))
                self.shoot_cd = 90
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            if self.shield > 0:
                shr = self.shield / self.max_shield
                sr = r * 1.3 * scale
                pts = []
                for i in range(6):
                    a = i * math.pi / 3 + self.walk_timer * 0.1
                    pts.append((cx + math.cos(a)*sr, cy + math.sin(a)*sr))
                pygame.draw.polygon(s, (200, 100, 255), pts, max(1, int(4*shr)))
            pygame.draw.rect(s, color, (cx-r*0.85, cy-r*0.85, r*1.7, r*1.7), border_radius=int(r*0.3))
            pygame.draw.rect(s, WHITE, (cx-r*0.85, cy-r*0.85, r*1.7, r*1.7), 2, border_radius=int(r*0.3))
            exo = math.cos(self.angle) * r * 0.2; eyo = math.sin(self.angle) * r * 0.2
            pygame.draw.circle(s, WHITE, (int(cx), int(cy)), int(r*0.5))
            pygame.draw.circle(s, PURPLE, (int(cx + exo), int(cy + eyo)), int(r*0.28))
            pygame.draw.circle(s, BLACK, (int(cx + exo), int(cy + eyo)), int(r*0.12))
            bw, bh = 80, 8
            hp = max(0, self.hp / self.max_hp); sh = max(0, self.shield / self.max_shield)
            pygame.draw.rect(s, DARK_GRAY, (self.pos.x - bw/2, self.pos.y - self.radius - 25, bw, bh))
            pygame.draw.rect(s, (200, 100, 255), (self.pos.x - bw/2, self.pos.y - self.radius - 25, bw * sh, bh))
            pygame.draw.rect(s, DARK_GRAY, (self.pos.x - bw/2, self.pos.y - self.radius - 15, bw, bh))
            pygame.draw.rect(s, RED, (self.pos.x - bw/2, self.pos.y - self.radius - 15, bw * hp, bh))

    class MegaBoss(Enemy):
        def __init__(self, x, y):
            super().__init__(x, y)
            self.radius = 70; self.speed = 0.7; self.hp = 3000; self.max_hp = 3000
            self.color = WHITE; self.score_val = 500
            self.shoot_cd = 180
        def update(self, player, walls, structures):
            super().update(player, walls, structures)
            if self.shoot_cd > 0: self.shoot_cd -= 1
            else:
                if len(enemy_bullets) < MAX_ENEMY_BULLETS:
                    for i in range(8):
                        ang = math.radians(i * 45)
                        enemy_bullets.append(EnemyBullet(self.pos.x, self.pos.y, math.cos(ang), math.sin(ang)))
                self.shoot_cd = 180
        def draw(self, s):
            scale = self.get_scale()
            if scale < 0.1: return
            r = self.radius * scale
            color = WHITE if self.hit_flash > 0 else self.color
            cx, cy = self.pos.x, self.pos.y
            bob = math.sin(self.walk_timer * 0.5) * r * 0.05
            cy += bob
            for i in range(12):
                a = i * math.pi * 2 / 12 + self.walk_timer * 0.2
                sx = cx + math.cos(a) * r; sy = cy + math.sin(a) * r
                ex = cx + math.cos(a) * r * 1.3; ey = cy + math.sin(a) * r * 1.3
                pygame.draw.polygon(s, color, [(sx + math.cos(a+0.25)*r*0.15, sy + math.sin(a+0.25)*r*0.15), (ex, ey), (sx + math.cos(a-0.25)*r*0.15, sy + math.sin(a-0.25)*r*0.15)])
            pygame.draw.circle(s, color, (int(cx), int(cy)), int(r))
            pygame.draw.circle(s, RED, (int(cx), int(cy)), int(r), 4)
            pygame.draw.circle(s, DARK_GRAY, (int(cx), int(cy)), int(r*0.6))
            pygame.draw.circle(s, RED, (int(cx), int(cy)), int(r*0.4))
            for offset in (-r*0.3, 0, r*0.3):
                pygame.draw.circle(s, WHITE, (int(cx + offset), int(cy)), int(r*0.15))
                pygame.draw.circle(s, RED, (int(cx + offset), int(cy)), int(r*0.08))
            bw, bh = 160, 12
            hp = max(0, self.hp / self.max_hp)
            pygame.draw.rect(s, DARK_GRAY, (self.pos.x - bw/2, self.pos.y - self.radius - 20, bw, bh))
            pygame.draw.rect(s, YELLOW, (self.pos.x - bw/2, self.pos.y - self.radius - 20, bw * hp, bh))

    class Explosion:
        __slots__ = ('pos', 'radius', 'alpha')
        def __init__(self, x, y):
            self.pos = pygame.Vector2(x, y); self.radius = 10; self.alpha = 255
        def update(self):
            self.radius += 25; self.alpha -= 30
            return self.alpha > 0
        def draw(self, s):
            if self.alpha > 0:
                pygame.draw.circle(s, (255, 100, 0), (int(self.pos.x), int(self.pos.y)), self.radius, max(1, self.alpha // 30))

    def create_explosion(x, y):
        explosions.append(Explosion(x, y))
        trigger_shake(8, 5)
        add_particles(x, y, ORANGE, 3)
        play_snd('explosion', 80)

    def is_wall_safe(wx, wy, ww, wh):
        if wx < 20 or wy < 20 or wx + ww > WIDTH - 20 or wy + wh > HEIGHT - 20: return False
        wr = pygame.Rect(wx, wy, ww, wh)
        safe_r = player.radius + 80
        pr = pygame.Rect(player.pos.x - safe_r, player.pos.y - safe_r, safe_r*2, safe_r*2)
        return not wr.colliderect(pr)

    def spawn_safe_wall():
        for _ in range(40):
            ww = random.randint(80, 150); wh = random.randint(80, 150)
            wx = random.randint(50, WIDTH-ww-50); wy = random.randint(50, HEIGHT-wh-50)
            if is_wall_safe(wx, wy, ww, wh):
                walls.append(Wall(wx, wy, ww, wh)); return True
        return False

    def push_player_out_of_walls():
        for w in walls:
            if w.rect.collidepoint(player.pos.x, player.pos.y):
                dl = player.pos.x - w.rect.left; dr = w.rect.right - player.pos.x
                dt = player.pos.y - w.rect.top; db = w.rect.bottom - player.pos.y
                md = min(dl, dr, dt, db)
                if md == dl: player.pos.x = w.rect.left - player.radius - 5
                elif md == dr: player.pos.x = w.rect.right + player.radius + 5
                elif md == dt: player.pos.y = w.rect.top - player.radius - 5
                else: player.pos.y = w.rect.bottom + player.radius + 5

    def damage_enemy(e, dmg, is_crit=False):
        e.hit_flash = 4
        if isinstance(e, ShieldBoss) and e.shield > 0:
            e.shield -= dmg
            e.shield_regen_cd = 180
            if e.shield < 0:
                e.hp += e.shield; e.shield = 0
        else:
            e.hp -= dmg

    def damage_player(dmg):
        if player.god_mode or player.invulnerable: return
        if player.shield > 0:
            absorbed = min(player.shield, dmg)
            player.shield -= absorbed
            dmg -= absorbed
        if dmg > 0:
            player.hp -= dmg
            trigger_flash(RED)
            play_snd('hurt', 200)

    def open_loot_box(box):
        global score
        luck = skill_levels.get("luck", 0) * 0.10
        roll = random.random()
        if box.rarity == 'legendary':
            player.weapon_dmg += 5; player.bombs += 3; bonus_text = "ЛЕГЕНДА: +5 УРОН, +3 БОМБЫ"
        elif box.rarity == 'epic':
            player.max_hp += 25; player.hp = player.max_hp; bonus_text = "ЭПИК: +25 МАКС HP"
        elif roll < 0.30 + luck:
            player.weapon_dmg += 3; bonus_text = "+3 УРОН"
        elif roll < 0.55 + luck:
            player.bombs += 2; bonus_text = "+2 БОМБЫ"
        elif roll < 0.80 + luck:
            player.hp = min(player.max_hp, player.hp + 50); bonus_text = "+50 HP"
        else:
            score += 500; bonus_text = "+500 ОЧЕК"
        add_float_text(box.pos.x, box.pos.y - 20, bonus_text, GOLD)
        add_particles(box.pos.x, box.pos.y, GOLD, 5)
        trigger_flash(WHITE)
        play_snd('pickup', 100)

    def trigger_shake(duration, intensity):
        global shake_time, shake_intensity
        shake_time = duration; shake_intensity = intensity

    def trigger_flash(color):
        global flash_timer
        flash_timer = 3

    def use_ability(ability_id):
        if active_ability_cds.get(ability_id, 0) > 0: return
        ab = ACTIVE_ABILITIES[ability_id]
        active_ability_cds[ability_id] = ab["cd"]
        play_snd('ability', 200)

        if ability_id == "rocket":
            create_explosion(player.pos.x, player.pos.y)
            for e in enemies[:]:
                if e.pos.distance_to(player.pos) < 200:
                    damage_enemy(e, 200)
                    if e.hp <= 0: kill_enemy(e)
        elif ability_id == "shield":
            player.shield_timer = 180
            add_float_text(player.pos.x, player.pos.y - 30, "ЩИТ!", CYAN, font)
        elif ability_id == "slow":
            for e in enemies: e.freeze_timer = max(e.freeze_timer, 240)
            add_float_text(player.pos.x, player.pos.y - 30, "ЗАМЕДЛЕНИЕ!", PURPLE, font)
        elif ability_id == "teleport":
            player.dash_timer = 15
            add_float_text(player.pos.x, player.pos.y - 30, "РЫВОК!", MAGENTA, font)

    player = Player(WIDTH // 2, HEIGHT // 2)
    player.apply_skill_bonuses()
    bullets, enemy_bullets, enemies, explosions, powerups = [], [], [], [], []
    particles, floating_texts, walls, lavas, pets, coins = [], [], [], [], [], []
    lootboxes, structures = [], []
    score = 0; combo = 0; combo_timer = 0
    shake_time = 0; shake_intensity = 0; flash_timer = 0
    game_state = "PLAYING"; match_timer = 0

    for _ in range(3): spawn_safe_wall()

    spawn_timer, boss_timer, megaboss_timer, powerup_spawn_timer = 0, 0, 0, 300
    miniboss_timer = 0
    current_wave = 1; enemies_per_wave = 25; spawned_in_wave = 0
    wave_cleared = False; wave_clear_timer = 0
    bosses_to_spawn = 0; mega_bosses_to_spawn = 0; minibosses_to_spawn = 0
    boss_spawn_timer = 0; mega_boss_spawn_timer = 0; miniboss_spawn_timer = 0

    joy_move = Joystick(170, HEIGHT - 280, 120, GRAY, WHITE)
    joy_shoot = Joystick(WIDTH - 170, HEIGHT - 280, 120, RED, YELLOW)

    bomb_btn = Button(WIDTH - 250, HEIGHT - 480, 100, 100, "", ORANGE, BLACK, big_font)
    bomb_text_cache = big_font.render("B", True, WHITE)
    menu_btn = Button(WIDTH - 170, 30, 140, 65, "МЕНЮ", BLUE, WHITE, menu_font)
    dash_btn = Button(120, HEIGHT - 480, 100, 100, "DASH", CYAN, BLACK, small_font)
    auto_btn = Button(120, HEIGHT - 370, 100, 60, "АВТО", DARK_GRAY, WHITE, small_font)
    weap_btn = Button(WIDTH - 400, HEIGHT - 460, 130, 60, "ПИСТОЛЕТ", DARK_GRAY, WHITE, small_font)
    rage_btn = Button(WIDTH//2 - 80, HEIGHT - 160, 160, 70, "ЯРОСТЬ", RED, WHITE, menu_font)

    # Кнопки строительства (появятся в режиме BUILD)
    build_wall_btn = Button(WIDTH - 250, HEIGHT - 600, 100, 60, "СТЕНА", GRAY, WHITE, small_font)
    build_turret_btn = Button(WIDTH - 250, HEIGHT - 530, 100, 60, "ТУРЕЛЬ", CYAN, BLACK, small_font)

    ab_btns = {}
    ab_y_start = HEIGHT - 520
    ab_size = 70
    for i, (aid, ab) in enumerate(ACTIVE_ABILITIES.items()):
        bx = 60 + (i % 2) * (ab_size + 10)
        by = ab_y_start + (i // 2) * (ab_size + 10)
        ab_btns[aid] = Button(bx, by, ab_size, ab_size, ab["key"], ab["color"], WHITE, font)

    menu_title_y = max(20, int(menu_h * 0.3))
    menu_score_y = menu_title_y + title_size + max(12, int(menu_h * 0.25))
    menu_start_y = menu_score_y + font_size + max(12, int(menu_h * 0.25))
    half_w = (menu_w - menu_gap) // 2

    btn_toggle_god = Button(menu_x, menu_start_y, half_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_toggle_speed = Button(menu_x + half_w + menu_gap, menu_start_y, half_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_toggle_double = Button(menu_x, menu_start_y + menu_h + menu_gap, half_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_toggle_triple = Button(menu_x + half_w + menu_gap, menu_start_y + menu_h + menu_gap, half_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_toggle_infinite = Button(menu_x, menu_start_y + 2*(menu_h + menu_gap), menu_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_open_modes = Button(menu_x, menu_start_y + 3*(menu_h + menu_gap), menu_w, menu_h, "", CYAN, WHITE, menu_font)

    shop_y = menu_start_y + 4*(menu_h + menu_gap) + menu_gap
    btn_upg_weapon = Button(menu_x, shop_y, half_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_upg_firerate = Button(menu_x + half_w + menu_gap, shop_y, half_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_buy_bomb = Button(menu_x, shop_y + menu_h + menu_gap, half_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_heal = Button(menu_x + half_w + menu_gap, shop_y + menu_h + menu_gap, half_w, menu_h, "", DARK_GRAY, WHITE, menu_font)

    big_y = shop_y + 2*(menu_h + menu_gap) + menu_gap
    big_h = int(menu_h * 1.15)
    shop_btn_w = (menu_w - menu_gap * 2) // 3
    btn_pets_shop_open = Button(menu_x, big_y, shop_btn_w, big_h, "ПИТОМЦЫ", MAGENTA, WHITE, menu_font)
    btn_weapon_shop_open = Button(menu_x + shop_btn_w + menu_gap, big_y, shop_btn_w, big_h, "ОРУЖИЕ", CYAN, WHITE, menu_font)
    btn_skills_shop_open = Button(menu_x + 2*(shop_btn_w + menu_gap), big_y, shop_btn_w, big_h, "НАВЫКИ", YELLOW, WHITE, menu_font)
    btn_resume = Button(menu_x, big_y + big_h + menu_gap, menu_w, big_h, "ПРОДОЛЖИТЬ", GREEN, WHITE, menu_font)

    pet_shop_title_y = menu_title_y
    pet_shop_start_y = menu_start_y
    btn_pet_mouse = Button(menu_x, pet_shop_start_y, menu_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_pet_cat = Button(menu_x, pet_shop_start_y + menu_h + menu_gap, menu_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_pet_dog = Button(menu_x, pet_shop_start_y + 2*(menu_h + menu_gap), menu_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_pet_dragon = Button(menu_x, pet_shop_start_y + 3*(menu_h + menu_gap), menu_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_pet_phoenix = Button(menu_x, pet_shop_start_y + 4*(menu_h + menu_gap), menu_w, menu_h, "", DARK_GRAY, WHITE, menu_font)
    btn_pet_back = Button(menu_x, pet_shop_start_y + 5*(menu_h + menu_gap) + menu_gap, menu_w, int(menu_h*1.15), "НАЗАД", GREEN, WHITE, menu_font)

    modes_btn_w = (menu_w - menu_gap) // 2
    modes_btn_h = int(menu_h * 1.15)
    btn_modes = {}
    for i, mode in enumerate(MODES):
        row = i // 2; col = i % 2
        bx = menu_x + col * (modes_btn_w + menu_gap)
        by = menu_start_y + row * (modes_btn_h + menu_gap)
        btn_modes[mode["id"]] = Button(bx, by, modes_btn_w, modes_btn_h, mode["name"], mode["color"], WHITE, menu_font)
    modes_back_row = (len(MODES) + 1) // 2
    btn_modes_back = Button(menu_x, menu_start_y + modes_back_row * (modes_btn_h + menu_gap) + menu_gap, menu_w, int(modes_btn_h * 0.9), "НАЗАД", GREEN, WHITE, menu_font)

    weapon_shop_title_y = menu_title_y
    weapon_shop_start_y = menu_start_y
    weapon_btn_w = (menu_w - menu_gap) // 2
    weapon_btn_h = int(menu_h * 1.35)
    btn_weapons = {}
    for i, wid in enumerate(WEAPON_ORDER):
        row = i // 2; col = i % 2
        bx = menu_x + col * (weapon_btn_w + menu_gap)
        by = weapon_shop_start_y + row * (weapon_btn_h + menu_gap)
        btn_weapons[wid] = Button(bx, by, weapon_btn_w, weapon_btn_h, "", DARK_GRAY, WHITE, menu_font)
    weapon_back_row = (len(WEAPON_ORDER) + 1) // 2
    btn_weapon_back = Button(menu_x, weapon_shop_start_y + weapon_back_row * (weapon_btn_h + menu_gap) + menu_gap, menu_w, int(menu_h * 1.1), "НАЗАД", GREEN, WHITE, menu_font)

    skills_shop_title_y = menu_title_y
    skills_shop_start_y = menu_start_y
    skill_btn_w = (menu_w - menu_gap * 2) // 3
    skill_btn_h = int(menu_h * 1.1)
    btn_skills = {}
    skill_keys = list(SKILL_TREE.keys())
    for i, sk in enumerate(skill_keys):
        row = i // 3; col = i % 3
        bx = menu_x + col * (skill_btn_w + menu_gap)
        by = skills_shop_start_y + row * (skill_btn_h + menu_gap)
        btn_skills[sk] = Button(bx, by, skill_btn_w, skill_btn_h, "", DARK_GRAY, WHITE, tiny_font)
    skills_back_row = (len(skill_keys) + 2) // 3
    btn_skills_back = Button(menu_x, skills_shop_start_y + skills_back_row * (skill_btn_h + menu_gap) + menu_gap, menu_w, int(menu_h * 1.0), "НАЗАД", GREEN, WHITE, menu_font)

    def update_pet_shop_buttons():
        for pid, btn in [("mouse", btn_pet_mouse), ("cat", btn_pet_cat), ("dog", btn_pet_dog), ("dragon", btn_pet_dragon), ("phoenix", btn_pet_phoenix)]:
            d = PET_DATA[pid]
            if pid in player.pets_owned:
                btn.text = f"{d['name']}: КУПЛЕНО ✓"; btn.color = GREEN
            else:
                btn.text = f"{d['name']} ({d['cost']}) — {d['desc']}"
                btn.color = DARK_GRAY if (player.infinite_score or score >= d["cost"]) else DARK_RED

    def buy_pet(pid):
        d = PET_DATA[pid]
        if pid in player.pets_owned: return
        if not try_purchase(d["cost"]): return
        player.pets_owned.add(pid); player.recalc_pet_buffs()
        stats["pets_bought"].add(pid)
        pets.append(Pet(pid, player))
        play_snd('pickup', 100)

    def update_menu_buttons():
        if player.game_mode == "HARDCORE":
            btn_toggle_god.text = "∞ HP: ЗАБЛОКИРОВАНО"; btn_toggle_god.color = DARK_RED
        else:
            btn_toggle_god.text = f"БЕССМЕРТИЕ: {'ВКЛ' if player.god_mode else 'ВЫКЛ'}"
            btn_toggle_god.color = GREEN if player.god_mode else DARK_RED
        btn_toggle_speed.text = f"СКОРОСТЬ X2: {'ВКЛ' if player.toggle_speed else 'ВЫКЛ'}"
        btn_toggle_speed.color = CYAN if player.toggle_speed else DARK_RED
        btn_toggle_double.text = f"ДВОЙНОЙ: {'ВКЛ' if player.toggle_double else 'ВЫКЛ'}"
        btn_toggle_double.color = ORANGE if player.toggle_double else DARK_RED
        btn_toggle_triple.text = f"ТРОЙНОЙ: {'ВКЛ' if player.toggle_triple else 'ВЫКЛ'}"
        btn_toggle_triple.color = MAGENTA if player.toggle_triple else DARK_RED
        btn_toggle_infinite.text = f"∞ ОЧКИ: {'ВКЛ' if player.infinite_score else 'ВЫКЛ'}"
        btn_toggle_infinite.color = GOLD if player.infinite_score else DARK_RED
        btn_open_modes.text = f"РЕЖИМ: {get_mode_name(player.game_mode)}"
        btn_open_modes.color = next((m["color"] for m in MODES if m["id"] == player.game_mode), CYAN)
        btn_upg_weapon.text = f"УРОН +{player.weapon_dmg} (500)"
        btn_upg_firerate.text = f"СКОРОСТРЕЛ (700)"
        btn_buy_bomb.text = f"БОМБА x{player.bombs} (300)"
        btn_heal.text = f"АПТЕЧКА (200)"
        btn_pets_shop_open.text = f"ПИТОМЦЫ ({len(player.pets_owned)}/5)"
        btn_weapon_shop_open.text = f"ОРУЖИЕ ({len(player.unlocked_weapons)}/{len(WEAPON_ORDER)})"
        btn_skills_shop_open.text = f"НАВЫКИ ({sum(skill_levels.values())})"

    def update_skill_buttons():
        for sk, btn in btn_skills.items():
            info = SKILL_TREE[sk]
            lvl = skill_levels.get(sk, 0)
            if lvl >= info["max"]:
                btn.text = f"{info['name']} MAX"; btn.color = GREEN
            elif player.infinite_score or score >= info["cost"]:
                btn.text = f"{info['name']} [{lvl}/{info['max']}] {info['cost']}"; btn.color = info["color"]
            else:
                btn.text = f"{info['name']} [{lvl}/{info['max']}] {info['cost']}"; btn.color = DARK_RED

    def set_game_mode(mid):
        global current_wave, spawned_in_wave, wave_cleared, wave_clear_timer
        global bosses_to_spawn, mega_bosses_to_spawn, minibosses_to_spawn, enemies_per_wave, match_timer
        global boss_timer, megaboss_timer, spawn_timer, powerup_spawn_timer, miniboss_timer
        global boss_spawn_timer, mega_boss_spawn_timer, miniboss_spawn_timer
        player.game_mode = mid
        stats["modes_played"].add(mid)
        current_wave = 1; enemies_per_wave = 25; spawned_in_wave = 0
        wave_cleared = False; wave_clear_timer = 0
        bosses_to_spawn = 0; mega_bosses_to_spawn = 0; minibosses_to_spawn = 0
        match_timer = 0
        boss_timer = 0; megaboss_timer = 0; spawn_timer = 0; powerup_spawn_timer = 0; miniboss_timer = 0
        boss_spawn_timer = 0; mega_boss_spawn_timer = 0; miniboss_spawn_timer = 0
        enemies.clear(); enemy_bullets.clear(); powerups.clear(); lootboxes.clear(); structures.clear()
        
        if mid == "HARDCORE": player.god_mode = False
        if mid == "BOSS_RUSH": enemies_per_wave = 0; bosses_to_spawn = 1
        elif mid == "HARDCORE": enemies_per_wave = 50; bosses_to_spawn = 3
        elif mid == "CHAOS":
            player.auto_shoot = True
            player.toggle_double = True
            player.toggle_triple = True
            player.toggle_speed = True
            enemies_per_wave = 99999
            
        add_float_text(WIDTH//2, HEIGHT//2, get_mode_name(mid), WHITE, big_font)

    def activate_rage():
        if player.rage >= 100 and player.rage_active_timer <= 0:
            player.rage_active_timer = 480; player.rage = 0
            stats["rage_uses"] += 1
            trigger_shake(15, 10); trigger_flash(WHITE)
            add_particles(player.pos.x, player.pos.y, RED, 15)
            add_float_text(player.pos.x, player.pos.y - 40, "ЯРОСТЬ!", RED, big_font)
            play_snd('boss_die', 100)

    def kill_enemy(e):
        global score, combo, combo_timer
        if e in enemies: enemies.remove(e)
        stats["kills"] += 1
        combo += 1; combo_timer = 120
        if combo > stats["best_combo"]: stats["best_combo"] = combo
        pts = e.score_val * (1 + combo // 5)
        score += pts
        rage_gain = 20 if isinstance(e, (Boss, MegaBoss, PoisonBoss, BerserkerBoss, ShieldBoss, MiniBoss)) else 5
        player.rage = min(100.0, player.rage + rage_gain)
        vamp = skill_levels.get("vamp", 0)
        if vamp > 0: player.hp = min(player.max_hp, player.hp + vamp)
        is_boss = isinstance(e, (Boss, MegaBoss, PoisonBoss, BerserkerBoss, ShieldBoss))
        if is_boss: stats["boss_kills"] += 1
        if is_boss or random.random() < 0.3:
            luck_bonus = skill_levels.get("luck", 0) * 0.1
            if len(coins) < MAX_COINS:
                coins.append(Coin(e.pos.x, e.pos.y))
                if is_boss: coins.append(Coin(e.pos.x + 15, e.pos.y + 15))
        if is_boss and len(lootboxes) < MAX_LOOTBOXES:
            luck = skill_levels.get("luck", 0) * 0.05
            roll = random.random() - luck
            if roll < 0.10: rarity = 'legendary'
            elif roll < 0.30: rarity = 'epic'
            elif roll < 0.55: rarity = 'rare'
            else: rarity = 'common'
            lootboxes.append(LootBox(e.pos.x, e.pos.y, rarity))
        if isinstance(e, SplitterEnemy):
            enemies.append(Enemy(e.pos.x - 20, e.pos.y))
            enemies.append(Enemy(e.pos.x + 20, e.pos.y))
        add_particles(e.pos.x, e.pos.y, e.color, 1)
        add_float_text(e.pos.x, e.pos.y, f"+{pts}", YELLOW)
        if is_boss:
            trigger_shake(10, 5)
            play_snd('boss_die', 150)

    def handle_click(x, y, button=1):
        global game_state, score, current_wave, spawned_in_wave, wave_cleared
        global bosses_to_spawn, mega_bosses_to_spawn, minibosses_to_spawn, enemies_per_wave, combo
        if game_state == "PLAYING":
            if rage_btn.rect.collidepoint((x, y)) and player.rage >= 100 and player.rage_active_timer <= 0:
                press_feedback(rage_btn.rect); activate_rage(); return
            for aid, btn in ab_btns.items():
                if btn.is_clicked((x, y)):
                    press_feedback(btn.rect); use_ability(aid); return
            
            # Кнопки строительства
            if player.game_mode == "BUILD":
                if build_wall_btn.is_clicked((x, y)):
                    press_feedback(build_wall_btn.rect)
                    if len(structures) < MAX_STRUCTURES:
                        bx = player.pos.x + math.cos(player.angle) * 50
                        by = player.pos.y + math.sin(player.angle) * 50
                        structures.append(BuildStruct(bx, by, 'wall'))
                        play_snd('build', 100)
                    return
                elif build_turret_btn.is_clicked((x, y)):
                    press_feedback(build_turret_btn.rect)
                    if len(structures) < MAX_STRUCTURES:
                        bx = player.pos.x + math.cos(player.angle) * 50
                        by = player.pos.y + math.sin(player.angle) * 50
                        structures.append(BuildStruct(bx, by, 'turret'))
                        play_snd('build', 100)
                    return

            if bomb_btn.is_clicked((x, y)):
                press_feedback(bomb_btn.rect)
                if player.bombs > 0:
                    player.bombs -= 1
                    create_explosion(player.pos.x, player.pos.y)
                    for e in enemies[:]:
                        if isinstance(e, (Boss, MegaBoss, PoisonBoss, BerserkerBoss, ShieldBoss, MiniBoss)):
                            damage_enemy(e, 1000)
                            if e.hp <= 0: kill_enemy(e)
                        else: kill_enemy(e)
            elif auto_btn.is_clicked((x, y)): press_feedback(auto_btn.rect); player.auto_shoot = not player.auto_shoot
            elif weap_btn.is_clicked((x, y)) and player.game_mode != "BERSERK":
                press_feedback(weap_btn.rect); player.cycle_weapon()
            elif dash_btn.is_clicked((x, y)) and player.dash_cd <= 0:
                press_feedback(dash_btn.rect); player.dash_timer = 10; player.dash_cd = 120
            elif menu_btn.is_clicked((x, y)):
                press_feedback(menu_btn.rect)
                game_state = "MENU"; joy_move.end(); joy_shoot.end(); update_menu_buttons()
        elif game_state == "MENU":
            if btn_resume.is_clicked((x, y)): press_feedback(btn_resume.rect); game_state = "PLAYING"
            elif btn_toggle_god.is_clicked((x, y)) and player.game_mode != "HARDCORE":
                press_feedback(btn_toggle_god.rect); player.god_mode = not player.god_mode
            elif btn_toggle_speed.is_clicked((x, y)): press_feedback(btn_toggle_speed.rect); player.toggle_speed = not player.toggle_speed
            elif btn_toggle_double.is_clicked((x, y)): press_feedback(btn_toggle_double.rect); player.toggle_double = not player.toggle_double
            elif btn_toggle_triple.is_clicked((x, y)): press_feedback(btn_toggle_triple.rect); player.toggle_triple = not player.toggle_triple
            elif btn_toggle_infinite.is_clicked((x, y)): press_feedback(btn_toggle_infinite.rect); player.infinite_score = not player.infinite_score
            elif btn_open_modes.is_clicked((x, y)): press_feedback(btn_open_modes.rect); game_state = "MODE_SELECT"
            elif btn_pets_shop_open.is_clicked((x, y)):
                press_feedback(btn_pets_shop_open.rect); game_state = "PET_SHOP"; update_pet_shop_buttons()
            elif btn_weapon_shop_open.is_clicked((x, y)):
                press_feedback(btn_weapon_shop_open.rect); game_state = "WEAPON_SHOP"
            elif btn_skills_shop_open.is_clicked((x, y)):
                press_feedback(btn_skills_shop_open.rect); game_state = "SKILLS_SHOP"; update_skill_buttons()
            elif btn_upg_weapon.is_clicked((x, y)) and try_purchase(500):
                press_feedback(btn_upg_weapon.rect); player.weapon_dmg += 5
            elif btn_upg_firerate.is_clicked((x, y)) and try_purchase(700):
                press_feedback(btn_upg_firerate.rect)
                for wid in WEAPON_DATA: WEAPON_DATA[wid]["delay"] = max(1, WEAPON_DATA[wid]["delay"] - 1)
            elif btn_buy_bomb.is_clicked((x, y)) and try_purchase(300):
                press_feedback(btn_buy_bomb.rect); player.bombs += 1
            elif btn_heal.is_clicked((x, y)) and try_purchase(200):
                press_feedback(btn_heal.rect); player.hp = player.max_hp
            update_menu_buttons()
        elif game_state == "MODE_SELECT":
            for mode in MODES:
                if btn_modes[mode["id"]].is_clicked((x, y)):
                    press_feedback(btn_modes[mode["id"]].rect)
                    set_game_mode(mode["id"]); update_menu_buttons(); break
            else:
                if btn_modes_back.is_clicked((x, y)):
                    press_feedback(btn_modes_back.rect); game_state = "MENU"; update_menu_buttons()
        elif game_state == "WEAPON_SHOP":
            if btn_weapon_back.is_clicked((x, y)):
                press_feedback(btn_weapon_back.rect); game_state = "MENU"; update_menu_buttons()
            else:
                for wid in WEAPON_ORDER:
                    btn = btn_weapons[wid]
                    if btn.is_clicked((x, y)):
                        press_feedback(btn.rect)
                        data = WEAPON_DATA[wid]
                        if wid in player.unlocked_weapons:
                            player.weapon_id = wid; show_shop_msg(f"ВЗЯТО: {data['name']}", 1500)
                        elif try_purchase(data["cost"]):
                            player.unlocked_weapons.append(wid); player.weapon_id = wid
                            stats["weapons_bought"].add(wid)
                            show_shop_msg(f"КУПЛЕНО: {data['name']}!", 1500)
                            play_snd('pickup', 100)
                        else:
                            show_shop_msg(f"НУЖНО {data['cost']}", 1500)
                        break
        elif game_state == "SKILLS_SHOP":
            if btn_skills_back.is_clicked((x, y)):
                press_feedback(btn_skills_back.rect); game_state = "MENU"; update_menu_buttons()
            else:
                for sk, btn in btn_skills.items():
                    if btn.is_clicked((x, y)):
                        press_feedback(btn.rect)
                        info = SKILL_TREE[sk]
                        lvl = skill_levels.get(sk, 0)
                        if lvl >= info["max"]:
                            show_shop_msg("МАКС УРОВЕНЬ", 1000); break
                        if try_purchase(info["cost"]):
                            skill_levels[sk] = lvl + 1
                            player.apply_skill_bonuses()
                            show_shop_msg(f"{info['name']} -> {lvl+1}", 1200)
                            play_snd('level_up', 150)
                        else:
                            show_shop_msg(f"НУЖНО {info['cost']}", 1000)
                        update_skill_buttons()
                        break
        elif game_state == "PET_SHOP":
            if btn_pet_back.is_clicked((x, y)): press_feedback(btn_pet_back.rect); game_state = "MENU"; update_menu_buttons()
            elif btn_pet_mouse.is_clicked((x, y)): press_feedback(btn_pet_mouse.rect); buy_pet("mouse")
            elif btn_pet_cat.is_clicked((x, y)): press_feedback(btn_pet_cat.rect); buy_pet("cat")
            elif btn_pet_dog.is_clicked((x, y)): press_feedback(btn_pet_dog.rect); buy_pet("dog")
            elif btn_pet_dragon.is_clicked((x, y)): press_feedback(btn_pet_dragon.rect); buy_pet("dragon")
            elif btn_pet_phoenix.is_clicked((x, y)): press_feedback(btn_pet_phoenix.rect); buy_pet("phoenix")
            update_pet_shop_buttons()
        elif game_state == "GAME_OVER":
            game_state = "PLAYING"; player.hp = player.max_hp
            player.pos = pygame.Vector2(WIDTH//2, HEIGHT//2)
            player.shield = player.max_shield
            enemies.clear(); bullets.clear(); powerups.clear(); enemy_bullets.clear()
            particles.clear(); floating_texts.clear(); lavas.clear(); coins.clear(); lootboxes.clear(); structures.clear()
            combo = 0; player.rage = 0.0; player.rage_active_timer = 0
            player.trail.clear()
            for w in walls: w.color = WALL_COLOR
            stats["games_played"] += 1
            stats["waves_since_death"] = 0

    def draw_weapon_button(surface, btn, wid):
        data = WEAPON_DATA[wid]
        is_unlocked = wid in player.unlocked_weapons
        is_equipped = player.weapon_id == wid
        can_afford = player.infinite_score or score >= data["cost"]
        is_pressed = (pressed_btn_rect is not None and pressed_btn_rect == btn.rect and pygame.time.get_ticks() < pressed_btn_until)
        if is_pressed: bg = WHITE; tc = BLACK
        elif is_equipped: bg = YELLOW; tc = BLACK
        elif is_unlocked: bg = GREEN; tc = BLACK
        elif can_afford: bg = DARK_GRAY; tc = WHITE
        else: bg = DARK_RED; tc = WHITE
        pygame.draw.rect(surface, bg, btn.rect, border_radius=12)
        pygame.draw.rect(surface, WHITE, btn.rect, 3, border_radius=12)
        if is_equipped: line1 = f"{data['name']} ★"
        elif is_unlocked: line1 = f"{data['name']} ✓"
        else: line1 = f"{data['name']} ({data['cost']})"
        l1 = cached_text(line1, tc, menu_font)
        surface.blit(l1, l1.get_rect(center=(btn.rect.centerx, btn.rect.top + int(btn.rect.height*0.32))))
        l2 = cached_text(data["perk"], tc, tiny_font)
        surface.blit(l2, l2.get_rect(center=(btn.rect.centerx, btn.rect.bottom - int(btn.rect.height*0.28))))

    update_menu_buttons()
    update_skill_buttons()
    update_pet_shop_buttons()

   ''          handle_click(x, y, 1)
                    if was_playing and game_state == "PLAYING":
                        over_ui = (bomb_btn.is_clicked((x,y)) or weap_btn.is_clicked((x,y)) or
                                   dash_btn.is_clicked((x,y)) or auto_btn.is_clicked((x,y)) or
                                   menu_btn.is_clicked((x,y)) or rage_btn.rect.collidepoint((x,y)) or⁷
                                   any(b.is_clicked((x,y)) for b in ab_btns.values()) or
                                   (player.game_mode == "BUILD" and (build_wall_btn.is_clicked((x,y)) or build_turret_btn.is_clicked((x,y)))))
                        if not over_ui:
                            if x < WIDTH//2:
                                if not joy_move.active: joy_move.start((x,y), event.finger_id)
                            else:
                                if not joy_shoot.active: joy_shoot.start((x,y), event.finger_id)
            elif event.type == pygame.FINGERMOTION:
                x, y = fix_touch(event.x, event.y)
                if game_state == "PLAYING":
                    if joy_move.active and joy_move.finger_id == event.finger_id: joy_move.move((x,y))
                    elif joy_shoot.active and joy_shoot.finger_id == event.finger_id: joy_shoot.move((x,y))
            elif event.type == pygame.FINGERUP:
                if joy_move.finger_id == event.finger_id: joy_move.end()
                if joy_shoot.finger_id == event.finger_id: joy_shoot.end()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                now = pygame.time.get_ticks()
                if now - last_touch_ms < TOUCH_MOUSE_GAP: continue
                last_mouse_ms = now
                x, y = event.pos
                was_playing = (game_state == "PLAYING")
                handle_click(x, y, event.button)
                if was_playing and game_state == "PLAYING" and event.button == 1:
                    over_ui = (bomb_btn.is_clicked((x,y)) or weap_btn.is_clicked((x,y)) or
                               dash_btn.is_clicked((x,y)) or auto_btn.is_clicked((x,y)) or
                               menu_btn.is_clicked((x,y)) or rage_btn.rect.collidepoint((x,y)) or
                               any(b.is_clicked((x,y)) for b in ab_btns.values()) or
                               (player.game_mode == "BUILD" and (build_wall_btn.is_clicked((x,y)) or build_turret_btn.is_clicked((x,y)))))
                    if not over_ui:
                        if not joy_move.active: joy_move.start((x,y), 0)
            elif event.type == pygame.MOUSEMOTION:
                x, y = event.pos
                if game_state == "PLAYING":
                    if joy_move.active and joy_move.finger_id == 0 and pygame.mouse.get_pressed()[0]: joy_move.move((x,y))
                    elif joy_shoot.active and joy_shoot.finger_id == 1 and pygame.mouse.get_pressed()[2]: joy_shoot.move((x,y))
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1: joy_move.end()
                elif event.button == 3: joy_shoot.end()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q: use_ability("rocket")
                elif event.key == pygame.K_w: use_ability("shield")
                elif event.key == pygame.K_e: use_ability("slow")
                elif event.key == pygame.K_r: use_ability("teleport")

        for aid in active_ability_cds:
            if active_ability_cds[aid] > 0:
                active_ability_cds[aid] -= 1

        if game_state == "PLAYING":
            if player.hp <= 0:
                game_state = "GAME_OVER"; joy_move.end(); joy_shoot.end(); continue
            if combo_timer > 0: combo_timer -= 1
            else: combo = 0
            
            move_vec = joy_move.get_vector()
            shoot_vec = joy_shoot.get_vector()
            if player.auto_shoot and shoot_vec.length() < 0.3:
                nearest = None; nearest_dist = 700
                for e in enemies:
                    d = e.pos.distance_to(player.pos)
                    if d < nearest_dist: nearest_dist = d; nearest = e
                if nearest is not None:
                    v = nearest.pos - player.pos
                    if v.length() > 0.1: shoot_vec = v.normalize()
                elif move_vec.length() > 0.1: shoot_vec = move_vec.normalize()

            player.update(move_vec, shoot_vec, walls, lavas)
            for p in pets: p.update()
            for st in structures[:]:
                if not st.update(player, enemies):
                    structures.remove(st)

            # СПАВН
            if player.game_mode == "BUILD":
                spawn_timer += 1
                if spawn_timer > 30 and len(enemies) < MAX_REG_ENEMIES:
                    side = random.randint(0, 3); ex, ey = 0, 0
                    if side == 0: ex, ey = random.randint(0, WIDTH), -30
                    elif side == 1: ex, ey = random.randint(0, WIDTH), HEIGHT + 30
                    elif side == 2: ex, ey = -30, random.randint(0, HEIGHT)
                    else: ex, ey = WIDTH + 30, random.randint(0, HEIGHT)
                    enemies.append(Enemy(ex, ey))
                    spawn_timer = 0
            elif player.game_mode == "CHAOS":
                spawn_timer += 1
                if spawn_timer > 5 and len(enemies) < MAX_REG_ENEMIES:
                    for _ in range(5):
                        if len(enemies) >= MAX_REG_ENEMIES: break
                        side = random.randint(0, 3); ex, ey = 0, 0
                        if side == 0: ex, ey = random.randint(0, WIDTH), -30
                        elif side == 1: ex, ey = random.randint(0, WIDTH), HEIGHT + 30
                        elif side == 2: ex, ey = -30, random.randint(0, HEIGHT)
                        else: ex, ey = WIDTH + 30, random.randint(0, HEIGHT)
                        r = random.random()
                        if r < 0.2: enemies.append(KamikazeEnemy(ex, ey))
                        elif r < 0.4: enemies.append(ShooterEnemy(ex, ey))
                        elif r < 0.5: enemies.append(GhostEnemy(ex, ey))
                        else: enemies.append(Enemy(ex, ey))
                    spawn_timer = 0
                boss_timer += 1
                if boss_timer > 180 and len(enemies) < 50:
                    b = random.choice(["blue","green","red","purple"])
                    if b == "blue": enemies.append(Boss(random.randint(50, WIDTH-50), -50))
                    elif b == "green": enemies.append(PoisonBoss(random.randint(50, WIDTH-50), -50))
                    elif b == "purple": enemies.append(ShieldBoss(random.randint(50, WIDTH-50), -50))
                    else: enemies.append(BerserkerBoss(random.randint(50, WIDTH-50), -50))
                    boss_timer = 0
                megaboss_timer += 1
                if megaboss_timer > 600 and len(enemies) < 60:
                    enemies.append(MegaBoss(WIDTH/2, HEIGHT + 100)); megaboss_timer = 0
            elif player.game_mode == "MATCH":
                match_timer += 1
                spawn_timer += 1
                if spawn_timer > 25 and len(enemies) < 15:
                    side = random.randint(0, 3); ex, ey = 0, 0
                    if side == 0: ex, ey = random.randint(0, WIDTH), -30
                    elif side == 1: ex, ey = random.randint(0, WIDTH), HEIGHT + 30
                    elif side == 2: ex, ey = -30, random.randint(0, HEIGHT)
                    else: ex, ey = WIDTH + 30, random.randint(0, HEIGHT)
                    r = random.random()
                    if r < 0.15: enemies.append(KamikazeEnemy(ex, ey))
                    elif r < 0.30: enemies.append(ShooterEnemy(ex, ey))
                    elif r < 0.40: enemies.append(SplitterEnemy(ex, ey))
                    elif r < 0.45: enemies.append(GhostEnemy(ex, ey))
                    elif r < 0.50: enemies.append(HealerEnemy(ex, ey))
                    elif r < 0.55: enemies.append(BomberEnemy(ex, ey))
                    else: enemies.append(Enemy(ex, ey))
                    spawn_timer = 0
                boss_timer += 1
                if boss_timer > 240 and len(enemies) < 40:
                    b = random.choice(["blue","green","red","purple"])
                    sx = random.randint(80, WIDTH - 80)
                    if b == "blue": enemies.append(Boss(sx, -50))
                    elif b == "green": enemies.append(PoisonBoss(sx, -50))
                    elif b == "purple": enemies.append(ShieldBoss(sx, -50))
                    else: enemies.append(BerserkerBoss(sx, -50))
                    boss_timer = 0; trigger_shake(15, 6)
                megaboss_timer += 1
                if megaboss_timer > 720 and len(enemies) < 45:
                    enemies.append(MegaBoss(WIDTH/2, HEIGHT + 100)); megaboss_timer = 0; trigger_shake(40, 12)
                powerup_spawn_timer += 1
                if powerup_spawn_timer > 25:
                    for _ in range(5):
                        if len(powerups) >= 30: break
                        for _try in range(5):
                            px = random.randint(80, WIDTH - 80); py = random.randint(80, HEIGHT - 80)
                            if math.hypot(px - player.pos.x, py - player.pos.y) > 80:
                                powerups.append(PowerUp(px, py, random.choice(['speed','triple','heal']))); break
                    powerup_spawn_timer = 0
            elif player.game_mode == "BERSERK":
                boss_timer += 1
                if boss_timer > 45 and len(enemies) < 25:
                    b = random.choice(["blue","green","red","red","purple"])
                    if b == "blue": enemies.append(Boss(random.randint(100, WIDTH-100), -50))
                    elif b == "green": enemies.append(PoisonBoss(random.randint(100, WIDTH-100), -50))
                    elif b == "purple": enemies.append(ShieldBoss(random.randint(100, WIDTH-100), -50))
                    else: enemies.append(BerserkerBoss(random.randint(100, WIDTH-100), -50))
                    boss_timer = 0; trigger_shake(20, 6)
                megaboss_timer += 1
                if megaboss_timer > 180 and len(enemies) < 30:
                    enemies.append(MegaBoss(random.randint(150, WIDTH-150), HEIGHT + 100))
                    megaboss_timer = 0; trigger_shake(40, 12)
                powerup_spawn_timer += 1
                if powerup_spawn_timer > 240:
                    if len(powerups) < 4:
                        for _ in range(10):
                            px = random.randint(100, WIDTH - 100); py = random.randint(100, HEIGHT - 100)
                            if math.hypot(px - player.pos.x, py - player.pos.y) > 200:
                                powerups.append(PowerUp(px, py, random.choice(['speed','triple','heal']))); break
                    powerup_spawn_timer = 0
            elif player.game_mode == "HORDE":
                match_timer += 1; spawn_timer += 1
                if spawn_timer > 10 and len(enemies) < MAX_REG_ENEMIES:
                    for _ in range(3):
                        if len(enemies) >= MAX_REG_ENEMIES: break
                        side = random.randint(0, 3); ex, ey = 0, 0
                        if side == 0: ex, ey = random.randint(0, WIDTH), -30
                        elif side == 1: ex, ey = random.randint(0, WIDTH), HEIGHT + 30
                        elif side == 2: ex, ey = -30, random.randint(0, HEIGHT)
                        else: ex, ey = WIDTH + 30, random.randint(0, HEIGHT)
                        r = random.random()
                        if r < 0.20: enemies.append(KamikazeEnemy(ex, ey))
                        elif r < 0.40: enemies.append(ShooterEnemy(ex, ey))
                        elif r < 0.50: enemies.append(SplitterEnemy(ex, ey))
                        elif r < 0.55: enemies.append(GhostEnemy(ex, ey))
                        elif r < 0.60: enemies.append(BomberEnemy(ex, ey))
                        else: enemies.append(Enemy(ex, ey))
                    spawn_timer = 0
                powerup_spawn_timer += 1
                if powerup_spawn_timer > 240:
                    if len(powerups) < 4:
                        for _ in range(10):
                            px = random.randint(100, WIDTH - 100); py = random.randint(100, HEIGHT - 100)
                            if math.hypot(px - player.pos.x, py - player.pos.y) > 200:
                                powerups.append(PowerUp(px, py, random.choice(['speed','triple','heal']))); break
                    powerup_spawn_timer = 0
            else:
                if not wave_cleared:
                    if minibosses_to_spawn > 0:
                        miniboss_spawn_timer += 1
                        if miniboss_spawn_timer > 40:
                            enemies.append(MiniBoss(random.randint(80, WIDTH-80), -50))
                            minibosses_to_spawn -= 1; miniboss_spawn_timer = 0; trigger_shake(20, 8)
                    if bosses_to_spawn > 0:
                        boss_spawn_timer += 1
                        if boss_spawn_timer > 20:
                            b = random.choice(["blue","green","red","purple"])
                            sx = random.randint(80, WIDTH - 80)
                            if b == "blue": enemies.append(Boss(sx, -50))
                            elif b == "green": enemies.append(PoisonBoss(sx, -50))
                            elif b == "purple": enemies.append(ShieldBoss(sx, -50))
                            else: enemies.append(BerserkerBoss(sx, -50))
                            bosses_to_spawn -= 1; boss_spawn_timer = 0; trigger_shake(15, 6)
                    if mega_bosses_to_spawn > 0:
                        mega_boss_spawn_timer += 1
                        if mega_boss_spawn_timer > 60:
                            enemies.append(MegaBoss(WIDTH/2, HEIGHT + 100))
                            mega_bosses_to_spawn -= 1; mega_boss_spawn_timer = 0; trigger_shake(40, 12)
                    if player.game_mode != "BOSS_RUSH":
                        if spawned_in_wave < enemies_per_wave and len(enemies) < MAX_REG_ENEMIES:
                            spawn_timer += 1
                            if spawn_timer > 12:
                                for _ in range(2):
                                    if spawned_in_wave >= enemies_per_wave or len(enemies) >= MAX_REG_ENEMIES: break
                                    side = random.randint(0, 3); ex, ey = 0, 0
                                    if side == 0: ex, ey = random.randint(0, WIDTH), -30
                                    elif side == 1: ex, ey = random.randint(0, WIDTH), HEIGHT + 30
                                    elif side == 2: ex, ey = -30, random.randint(0, HEIGHT)
                                    else: ex, ey = WIDTH + 30, random.randint(0, HEIGHT)
                                    r = random.random()
                                    if r < 0.15: enemies.append(KamikazeEnemy(ex, ey))
                                    elif r < 0.30: enemies.append(ShooterEnemy(ex, ey))
                                    elif r < 0.38: enemies.append(SplitterEnemy(ex, ey))
                                    elif r < 0.44: enemies.append(GhostEnemy(ex, ey))
                                    elif r < 0.50: enemies.append(HealerEnemy(ex, ey))
                                    elif r < 0.56: enemies.append(BomberEnemy(ex, ey))
                                    elif r < 0.60: enemies.append(TankEnemy(ex, ey))
                                    else: enemies.append(Enemy(ex, ey))
                                    spawned_in_wave += 1
                                spawn_timer = 0
                    if (spawned_in_wave >= enemies_per_wave and bosses_to_spawn == 0
                        and mega_bosses_to_spawn == 0 and minibosses_to_spawn == 0 and len(enemies) == 0):
                        wave_cleared = True; wave_clear_timer = 180
                        bonus = current_wave * (200 if player.game_mode == "BOSS_RUSH" else 150 if player.game_mode == "HARDCORE" else 100)
                        score += bonus
                        player.hp = min(player.max_hp, player.hp + 20)
                        add_float_text(WIDTH//2, HEIGHT//2, f"ВОЛНА {current_wave} ПРОЙДЕНА!", YELLOW)
                        stats["waves_since_death"] += 1
                else:
                    wave_clear_timer -= 1
                    if wave_clear_timer <= 0:
                        current_wave += 1
                        if current_wave > stats["max_wave"]: stats["max_wave"] = current_wave
                        wave_cleared = False
                        boss_spawn_timer = 0; mega_boss_spawn_timer = 0; miniboss_spawn_timer = 0
                        if player.game_mode == "BOSS_RUSH":
                            enemies_per_wave = 0
                            bosses_to_spawn = current_wave
                            mega_bosses_to_spawn = 1 if current_wave % 5 == 0 else 0
                            minibosses_to_spawn = 0
                        elif player.game_mode == "HARDCORE":
                            enemies_per_wave = 25 + current_wave * 16
                            bosses_to_spawn = min(current_wave * 3, 30)
                            mega_bosses_to_spawn = 1 if current_wave % 3 == 0 else 0
                            minibosses_to_spawn = current_wave // 2
                        else:
                            enemies_per_wave = 25 + current_wave * 8
                            bosses_to_spawn = min(current_wave * 2, 25)
                            mega_bosses_to_spawn = 1 if current_wave % 5 == 0 else 0
                            minibosses_to_spawn = current_wave // 3
                        spawned_in_wave = 0
                        spawn_safe_wall(); push_player_out_of_walls()
                        if current_wave % 3 == 0:
                            nc = random.choice([(80,80,90),(120,50,50),(50,120,50),(50,50,120)])
                            for w in walls: w.color = nc
                powerup_spawn_timer += 1
                if powerup_spawn_timer > 240:
                    if len(powerups) < 4:
                        for _ in range(10):
                            px = random.randint(100, WIDTH - 100); py = random.randint(100, HEIGHT - 100)
                            if math.hypot(px - player.pos.x, py - player.pos.y) > 200:
                                powerups.append(PowerUp(px, py, random.choice(['speed','triple','heal']))); break
                    powerup_spawn_timer = 0

            for p in powerups[:]:
                if not p.update(): powerups.remove(p)
                elif p.pos.distance_to(player.pos) < p.radius + player.radius:
                    if p.type == 'speed': player.speed_boost_timer = 300
                    elif p.type == 'triple': player.triple_shot_timer = 300
                    elif p.type == 'heal': player.hp = min(player.max_hp, player.hp + 50)
                    powerups.remove(p)
                    add_float_text(player.pos.x, player.pos.y, "БУСТ!", CYAN)
                    play_snd('pickup', 100)

            for c in coins[:]:
                if not c.update(player, player.magnet_range): coins.remove(c)
                elif c.pos.distance_to(player.pos) < c.radius + player.radius + 20:
                    score += 5; coins.remove(c); play_snd('pickup', 50)

            for lb in lootboxes[:]:
                if not lb.update(): lootboxes.remove(lb)
                elif lb.pos.distance_to(player.pos) < lb.radius + player.radius + 10:
                    open_loot_box(lb); lootboxes.remove(lb)

            for b in bullets[:]:
                if not b.update(walls, structures): bullets.remove(b)
                else:
                    if b.is_rocket:
                        for e in enemies[:]:
                            if b.pos.distance_to(e.pos) < b.radius + e.radius + 40:
                                create_explosion(b.pos.x, b.pos.y)
                                for hit_e in enemies[:]:
                                    if hit_e.pos.distance_to(b.pos) < 120:
                                        damage_enemy(hit_e, b.dmg)
                                        if hit_e.hp <= 0: kill_enemy(hit_e)
                                if b in bullets: bullets.remove(b); break

            for eb in enemy_bullets[:]:
                if not eb.update(walls, structures): enemy_bullets.remove(eb)
                elif eb.pos.distance_to(player.pos) < eb.radius + player.radius:
                    damage_player(15)
                    trigger_shake(6, 4)
                    enemy_bullets.remove(eb)

            for e in enemies[:]:
                e.update(player, walls, structures)
                for b in bullets[:]:
                    if b.is_rocket: continue
                    if b.pos.distance_to(e.pos) < b.radius + e.radius:
                        if b.hit_enemies is not None and e in b.hit_enemies: continue
                        is_crit = random.random() < player.crit_chance
                        final_dmg = int(b.dmg * (3 if is_crit else 1))
                        damage_enemy(e, final_dmg)
                        if b.burn: e.burn_timer = max(e.burn_timer, 180)
                        if b.freeze: e.freeze_timer = max(e.freeze_timer, 120)
                        play_snd('hit', 30)
                        if b.pierce or b.ricochet:
                            if b.hit_enemies is not None: b.hit_enemies.add(e)
                        else: bullets.remove(b)
                        add_particles(b.pos.x, b.pos.y, b.color, 1)
                        if is_crit: add_float_text(e.pos.x, e.pos.y - 20, f"КРИТ {final_dmg}", YELLOW, font)
                        if e.hp <= 0: kill_enemy(e)
                        if not (b.pierce or b.ricochet): break

            for pt in particles[:]:
                if not pt.update(): particles.remove(pt)
            for txt in floating_texts[:]:
                if not txt.update(): floating_texts.remove(txt)
            for exp in explosions[:]:
                if not exp.update(): explosions.remove(exp)
            if shake_time > 0: shake_time -= 1
            if flash_timer > 0: flash_timer -= 1

        # РЕНДЕР
        bg_color = (20,20,20)
        if player.game_mode == "MATCH": bg_color = (30,20,0)
        elif player.game_mode == "HORDE": bg_color = (0,25,0)
        elif player.game_mode == "HARDCORE": bg_color = (35,0,0)
        elif player.game_mode == "BOSS_RUSH": bg_color = (30,0,30)
        elif player.game_mode == "BUILD": bg_color = (30,25,15)
        elif player.game_mode == "CHAOS": bg_color = (40,0,0)
        elif player.game_mode == "WAVES" and current_wave % 5 == 0: bg_color = (30,0,30)
        if player.rage_active_timer > 0: bg_color = (40,0,0)
        screen.fill(bg_color)

        cam_x = random.randint(-shake_intensity, shake_intensity) if shake_time > 0 else 0
        cam_y = random.randint(-shake_intensity, shake_intensity) if shake_time > 0 else 0

        for lv in lavas:
            lv.rect.x += cam_x; lv.rect.y += cam_y
            lv.draw(screen); lv.rect.x -= cam_x; lv.rect.y -= cam_y
        for w in walls:
            w.rect.x += cam_x; w.rect.y += cam_y
            w.draw(screen); w.rect.x -= cam_x; w.rect.y -= cam_y
        for st in structures:
            st.pos.x += cam_x; st.pos.y += cam_y; st.rect.x += cam_x; st.rect.y += cam_y
            st.draw(screen)
            st.pos.x -= cam_x; st.pos.y -= cam_y; st.rect.x -= cam_x; st.rect.y -= cam_y
        for c in coins:
            c.pos.x += cam_x; c.pos.y += cam_y
            c.draw(screen); c.pos.x -= cam_x; c.pos.y -= cam_y
        for lb in lootboxes:
            lb.pos.x += cam_x; lb.pos.y += cam_y
            lb.draw(screen); lb.pos.x -= cam_x; lb.pos.y -= cam_y
        for exp in explosions:
            exp.pos.x += cam_x; exp.pos.y += cam_y
            exp.draw(screen); exp.pos.x -= cam_x; exp.pos.y -= cam_y
        for p in powerups:
            p.pos.x += cam_x; p.pos.y += cam_y
            p.draw(screen); p.pos.x -= cam_x; p.pos.y -= cam_y
        for e in enemies:
            e.pos.x += cam_x; e.pos.y += cam_y
            e.draw(screen); e.pos.x -= cam_x; e.pos.y -= cam_y
        for b in bullets:
            b.pos.x += cam_x; b.pos.y += cam_y
            b.draw(screen); b.pos.x -= cam_x; b.pos.y -= cam_y
        for eb in enemy_bullets:
            eb.pos.x += cam_x; eb.pos.y += cam_y
            eb.draw(screen); eb.pos.x -= cam_x; eb.pos.y -= cam_y
        for pt in particles:
            pt.pos.x += cam_x; pt.pos.y += cam_y
            pt.draw(screen); pt.pos.x -= cam_x; pt.pos.y -= cam_y

        if game_state != "GAME_OVER":
            old_x = player.pos.x; old_y = player.pos.y
            player.pos.x += cam_x; player.pos.y += cam_y
            player.draw(screen)
            for p in pets:
                op = p.pos.copy()
                p.pos.x += cam_x; p.pos.y += cam_y
                p.draw(screen); p.pos = op
            player.pos.x = old_x; player.pos.y = old_y

        for txt in floating_texts:
            txt.pos.x += cam_x; txt.pos.y += cam_y
            txt.update(); txt.draw(screen)
            txt.pos.x -= cam_x; txt.pos.y -= cam_y

        for e in enemies:
            if isinstance(e, (Boss, MegaBoss, PoisonBoss, BerserkerBoss, ShieldBoss, MiniBoss)):
                if e.pos.x < 0 or e.pos.x > WIDTH or e.pos.y < 0 or e.pos.y > HEIGHT:
                    dx = e.pos.x - WIDTH//2; dy = e.pos.y - HEIGHT//2
                    if abs(dx) > abs(dy):
                        ex = WIDTH - 30 if dx > 0 else 30
                        ey = HEIGHT//2 + dy * ((WIDTH//2 - 30) / abs(dx)) if dx != 0 else HEIGHT//2
                    else:
                        ey = HEIGHT - 30 if dy > 0 else 30
                        ex = WIDTH//2 + dx * ((HEIGHT//2 - 30) / abs(dy)) if dy != 0 else WIDTH//2
                    ex = max(30, min(WIDTH - 30, ex)); ey = max(30, min(HEIGHT - 30, ey))
                    angle = math.atan2(dy, dx)
                    p1 = (ex + math.cos(angle) * 15, ey + math.sin(angle) * 15)
                    p2 = (ex + math.cos(angle + 2.4) * 12, ey + math.sin(angle + 2.4) * 12)
                    p3 = (ex + math.cos(angle - 2.4) * 12, ey + math.sin(angle - 2.4) * 12)
                    pygame.draw.polygon(screen, e.color, [p1, p2, p3])

        if flash_timer > 0:
            flash_surf.fill(RED if player.hp <= 50 else WHITE)
            flash_surf.set_alpha(70)
            screen.blit(flash_surf, (0, 0))

        if player.rage_active_timer > 0:
            pygame.draw.rect(screen, RED, (0, 0, WIDTH, HEIGHT), 8)
            rt = cached_text(f"ЯРОСТЬ: {player.rage_active_timer//60+1}с", RED, big_font)
            screen.blit(rt, (WIDTH//2 - rt.get_width()//2, 100))

        if game_state == "PLAYING":
            minimap_size = 100
            mmx = WIDTH - minimap_size - 20; mmy = 150
            pygame.draw.rect(screen, DARK_GRAY, (mmx, mmy, minimap_size, minimap_size), 2)
            sx = minimap_size / WIDTH; sy = minimap_size / HEIGHT
            pygame.draw.circle(screen, GREEN, (int(mmx + player.pos.x * sx), int(mmy + player.pos.y * sy)), 3)
            for e in enemies:
                ex = mmx + e.pos.x * sx; ey = mmy + e.pos.y * sy
                if isinstance(e, (Boss, MegaBoss, PoisonBoss, BerserkerBoss, ShieldBoss, MiniBoss)):
                    pygame.draw.circle(screen, WHITE, (int(ex), int(ey)), 4)
                else:
                    pygame.draw.circle(screen, e.color, (int(ex), int(ey)), 2)
            for lb in lootboxes:
                lx = mmx + lb.pos.x * sx; ly = mmy + lb.pos.y * sy
                pygame.draw.circle(screen, GOLD, (int(lx), int(ly)), 3)

            joy_move.draw(screen); joy_shoot.draw(screen)
            bomb_btn.draw(screen)
            screen.blit(bomb_text_cache, bomb_text_cache.get_rect(center=(WIDTH - 200, HEIGHT - 430)))
            dash_btn.draw(screen); auto_btn.draw(screen)
            weap_btn.draw(screen); menu_btn.draw(screen)

            for aid, btn in ab_btns.items():
                ab = ACTIVE_ABILITIES[aid]
                if active_ability_cds[aid] > 0:
                    btn.color = DARK_GRAY
                    btn.text = str(active_ability_cds[aid] // 60 + 1)
                else:
                    btn.color = ab["color"]
                    btn.text = ab["key"]
                btn.draw(screen)

            if player.rage >= 100 and player.rage_active_timer <= 0:
                pulse = abs(math.sin(pygame.time.get_ticks() / 150)) * 30 + 225
                rage_btn.color = (min(255, int(pulse)), 30, 30)
                rage_btn.draw(screen)

            if player.game_mode == "BUILD":
                build_wall_btn.draw(screen)
                build_turret_btn.draw(screen)

            hp_color = GREEN if player.god_mode or player.hp > 50 else RED
            score_text = cached_text(f"SCORE: {score_str()}", YELLOW, font)
            hp_text = cached_text(f"HP: {'∞' if player.god_mode else player.hp}", hp_color, font)
            screen.blit(score_text, (20, 10))
            screen.blit(hp_text, (20, 55))
            if player.shield > 0:
                sh_text = cached_text(f"ЩИТ: {int(player.shield)}", SILVER, font)
                screen.blit(sh_text, (20, 95))

            rage_rect = pygame.Rect(20, 130, 200, 20)
            pygame.draw.rect(screen, DARK_GRAY, rage_rect)
            rage_ratio = player.rage / 100.0
            if player.rage >= 100 and player.rage_active_timer <= 0:
                pulse = abs(math.sin(pygame.time.get_ticks() / 150)) * 30 + 225
                pygame.draw.rect(screen, (min(255, int(pulse)), 30, 30), rage_rect)
            else:
                pygame.draw.rect(screen, RED, (20, 130, int(200 * rage_ratio), 20))
            pygame.draw.rect(screen, WHITE, rage_rect, 2)

            if combo > 1:
                cc = YELLOW if combo < 10 else ORANGE
                ct = cached_text(f"COMBO x{1 + combo // 5} ({combo})", cc, font)
                screen.blit(ct, (WIDTH//2 - ct.get_width()//2, 20))
                pygame.draw.rect(screen, cc, (WIDTH//2 - 100, 60, 200 * (combo_timer/120), 10))

            if player.game_mode == "MATCH":
                secs = match_timer // 60
                wt = cached_text(f"СПИЧКА: {secs//60:02d}:{secs%60:02d}", ORANGE, font)
            elif player.game_mode == "HORDE":
                secs = match_timer // 60
                wt = cached_text(f"ОРДА: {secs//60:02d}:{secs%60:02d}", GREEN, font)
            elif player.game_mode == "BERSERK": wt = cached_text("БЕРСЕРК", RED, font)
            elif player.game_mode == "BOSS_RUSH": wt = cached_text(f"БОСС РАШ: {current_wave}", MAGENTA, font)
            elif player.game_mode == "HARDCORE": wt = cached_text(f"ХАРДКОР: {current_wave}", PURPLE, font)
            elif player.game_mode == "BUILD": wt = cached_text("СТРОИТЕЛЬСТВО", GOLD, font)
            elif player.game_mode == "CHAOS": wt = cached_text("ХАОС", CRIMSON, font)
            else: wt = cached_text(f"ВОЛНА {current_wave}", WHITE, font)
            screen.blit(wt, (WIDTH - 220, mmy + minimap_size + 10))

            if player.game_mode in ("WAVES","BOSS_RUSH","HARDCORE") and not wave_cleared:
                remaining = (enemies_per_wave - spawned_in_wave) + len(enemies)
                elt = cached_text(f"Осталось: {remaining}", RED, small_font)
                screen.blit(elt, (WIDTH - 180, mmy + minimap_size + 50))

            pygame.draw.line(screen, (40,40,40), (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 2)

        elif game_state == "MENU":
            screen.blit(overlay_cache, (0, 0))
            title = cached_text("МЕНЮ", YELLOW, title_font)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, menu_title_y))
            info = cached_text(f"Очки: {score_str()}", GOLD if player.infinite_score else WHITE, font)
            screen.blit(info, (WIDTH//2 - info.get_width()//2, menu_score_y))
            btn_toggle_god.draw(screen); btn_toggle_speed.draw(screen)
            btn_toggle_double.draw(screen); btn_toggle_triple.draw(screen)
            btn_toggle_infinite.draw(screen); btn_open_modes.draw(screen)
            btn_upg_weapon.draw(screen); btn_upg_firerate.draw(screen)
            btn_buy_bomb.draw(screen); btn_heal.draw(screen)
            btn_pets_shop_open.draw(screen); btn_weapon_shop_open.draw(screen)
            btn_skills_shop_open.draw(screen); btn_resume.draw(screen)

        elif game_state == "MODE_SELECT":
            screen.blit(overlay_cache, (0, 0))
            title = cached_text("ВЫБОР РЕЖИМА", CYAN, title_font)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, menu_title_y))
            for mode in MODES:
                btn = btn_modes[mode["id"]]
                btn.draw(screen)
                if player.game_mode == mode["id"]:
                    pygame.draw.rect(screen, YELLOW, btn.rect, 5, border_radius=12)
                    ck = cached_text("✓", YELLOW, font)
                    screen.blit(ck, (btn.rect.right - 30, btn.rect.top + 8))
            btn_modes_back.draw(screen)

        elif game_state == "WEAPON_SHOP":
            screen.blit(overlay_cache, (0, 0))
            title = cached_text("ОРУЖИЕ", CYAN, title_font)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, weapon_shop_title_y))
            info = cached_text(f"Очки: {score_str()}", GOLD if player.infinite_score else WHITE, font)
            screen.blit(info, (WIDTH//2 - info.get_width()//2, menu_score_y))
            for wid in WEAPON_ORDER: draw_weapon_button(screen, btn_weapons[wid], wid)
            btn_weapon_back.draw(screen)
            if shop_message and pygame.time.get_ticks() < shop_message_until:
                msg = cached_text(shop_message, YELLOW, small_font)
                screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT - 80))

        elif game_state == "SKILLS_SHOP":
            screen.blit(overlay_cache, (0, 0))
            title = cached_text("НАВЫКИ", YELLOW, title_font)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, skills_shop_title_y))
            info = cached_text(f"Очки: {score_str()}", GOLD if player.infinite_score else WHITE, font)
            screen.blit(info, (WIDTH//2 - info.get_width()//2, menu_score_y))
            for sk, btn in btn_skills.items():
                btn.draw(screen)
            btn_skills_back.draw(screen)
            if shop_message and pygame.time.get_ticks() < shop_message_until:
                msg = cached_text(shop_message, YELLOW, small_font)
                screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT - 80))

        elif game_state == "PET_SHOP":
            screen.blit(overlay_cache, (0, 0))
            title = cached_text("ПИТОМЦЫ", MAGENTA, title_font)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, pet_shop_title_y))
            info = cached_text(f"Очки: {score_str()}", GOLD if player.infinite_score else WHITE, font)
            screen.blit(info, (WIDTH//2 - info.get_width()//2, menu_score_y))
            btn_pet_mouse.draw(screen); btn_pet_cat.draw(screen)
            btn_pet_dog.draw(screen); btn_pet_dragon.draw(screen)
            btn_pet_phoenix.draw(screen); btn_pet_back.draw(screen)

        elif game_state == "GAME_OVER":
            ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            ov.fill((50, 0, 0, 200))
            screen.blit(ov, (0, 0))
            go = cached_text("ВЫ ПОГИБЛИ", RED, title_font)
            sc = cached_text(f"Счет: {score_str()}", WHITE, font)
            mode_line = cached_text(f"Режим: {get_mode_name(player.game_mode)}", YELLOW, font)
            if player.game_mode in ("MATCH","HORDE"):
                secs = match_timer // 60
                wi = cached_text(f"Время: {secs//60:02d}:{secs%60:02d}", ORANGE, font)
            elif player.game_mode == "BERSERK":
                wi = cached_text(f"Убито: {combo}", RED, font)
            else:
                wi = cached_text(f"Волна: {current_wave}", YELLOW, font)
            rt = cached_text("Коснитесь для рестарта", GRAY, font)
            screen.blit(go, (WIDTH//2 - go.get_width()//2, HEIGHT//2 - 200))
            screen.blit(sc, (WIDTH//2 - sc.get_width()//2, HEIGHT//2 - 100))
            screen.blit(mode_line, (WIDTH//2 - mode_line.get_width()//2, HEIGHT//2 - 50))
            screen.blit(wi, (WIDTH//2 - wi.get_width()//2, HEIGHT//2))
            screen.blit(rt, (WIDTH//2 - rt.get_width()//2, HEIGHT//2 + 80))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

except Exception as e:
    err = traceback.format_exc()
    print(err)
    try:
        screen.fill((100, 0, 0))
        ef = pygame.font.SysFont("Courier", 14)
        for i, line in enumerate(err.split('\n')[:40]):
            s = ef.render(line, True, (255, 255, 255))
            screen.blit(s, (10, 10 + i*20))
        pygame.display.flip()
        import time; time.sleep(15)
    except: pass
    pygame.quit()
    sys.exit()