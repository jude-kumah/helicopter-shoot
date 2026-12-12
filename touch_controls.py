"""
touch_controls.py - on-screen controls for phones (web / Android)

What this file does:
  * IN GAME: draws a d-pad, FIRE, ICE and PAUSE buttons. They pretend to be
    keyboard keys, so characters.py does not need to change.
  * IN MENUS: draws BACK / arrows / OK buttons that send the matching key press
    to your existing menu code.
  * Tracks several fingers at once (move + shoot together).
  * Asks the browser for fullscreen + landscape on the first tap.
  * Shows a "rotate your phone" bar while the phone is held upright.

Desktop testing: press T to show/hide the buttons and click them with the mouse.
"""
import sys
import pygame
from pygame.locals import *
import constants as c

# Keys that each on-screen game button pretends to press.
# Arrows AND WASD are both listed, so it works whichever your hero uses.
GAME_KEYS = {
    'left': (K_LEFT, K_a),
    'right': (K_RIGHT, K_d),
    'up': (K_UP, K_w),
    'down': (K_DOWN, K_s),
    'fire': (K_LCTRL,),
    'ice': (K_b,),
}
DPAD = ('left', 'right', 'up', 'down')

# Menu buttons -> the key press they send
NAV_KEYS = {
    'n_back': K_ESCAPE,
    'n_left': K_LEFT,
    'n_up': K_UP,
    'n_down': K_DOWN,
    'n_right': K_RIGHT,
    'n_ok': K_RETURN,
}
LABELS = {
    'fire': 'FIRE', 'ice': 'ICE', 'pause': 'II',
    'n_back': 'BACK', 'n_left': '<', 'n_up': 'UP',
    'n_down': 'DOWN', 'n_right': '>', 'n_ok': 'OK',
}


# Button colours: dark fills + white border so they stand out on a white/cloudy sky
DEFAULT_COLOR = (35, 45, 58)
COLORS = {
    'left': (20, 43, 70), 'right': (20, 43, 70), 'up': (20, 43, 70), 'down': (20, 43, 70),
    'fire': (170, 35, 45),
    'ice': (0, 110, 125),
    'n_ok': (0, 110, 125),
}


def _is_touch_device():
    """True on phones/tablets, so the buttons show from the very first frame."""
    if sys.platform == 'android':
        return True
    if sys.platform != 'emscripten':
        return False
    try:
        import platform
        return int(platform.window.navigator.maxTouchPoints) > 0
    except Exception:
        return False


# Runs in the browser itself, so it fires INSIDE the real tap. Browsers only allow
# fullscreen / orientation lock there (asking from Python is "too late" and gets
# "Permission check failed"). Every failure is swallowed, so no alert boxes.
_FULLSCREEN_JS = """
(function () {
  function go() {
    document.removeEventListener('click', go, true);
    document.removeEventListener('touchend', go, true);
    try {
      var el = document.documentElement;
      var p = el.requestFullscreen ? el.requestFullscreen() : null;
      if (p && p.then) {
        p.then(function () { return screen.orientation.lock('landscape'); })
         .catch(function (e) { console.log('fullscreen/landscape skipped:', e); });
      }
    } catch (e) { console.log('fullscreen skipped:', e); }
  }
  document.addEventListener('click', go, true);
  document.addEventListener('touchend', go, true);
})();
"""


def _install_fullscreen_hook():
    if sys.platform != 'emscripten':
        return
    try:
        import platform
        platform.window.eval(_FULLSCREEN_JS)
    except Exception as e:
        print('fullscreen hook not available:', e)


class _MergedKeys:
    """Behaves like pygame.key.get_pressed(), but also reports the on-screen buttons."""

    def __init__(self, real, extra):
        self._real = real
        self._extra = extra

    def __getitem__(self, key):
        return bool(self._real[key]) or key in self._extra


class TouchControls:
    def __init__(self):
        self.fingers = {}          # finger id -> (x, y) in game pixels
        self.pressed = set()       # buttons held right now
        self.just_pressed = set()  # buttons that went down this frame
        self.layout = {}           # button name -> pygame.Rect
        self.virtual_keys = set()  # keys the game should think are held
        self.touch_seen = _is_touch_device()
        self._cache = {}           # pre-drawn button pictures (drawing them fresh every frame is slow)
        self.force_show = False    # T key toggles this (desktop testing)
        self._last_tap = -1000
        self._portrait = False
        self._frame = 0
        _install_fullscreen_hook()

    # ------------------------------------------------------------ helpers
    @property
    def enabled(self):
        return self.touch_seen or self.force_show

    def _size(self):
        return pygame.display.get_surface().get_size()

    def post_key(self, key):
        """Send a fake key press to the normal event loop."""
        pygame.event.post(pygame.event.Event(KEYDOWN, key=key, mod=0, unicode='', scancode=0))

    # ------------------------------------------------------------ events
    def handle_event(self, event):
        """Call this for EVERY event in the main loop."""
        w, h = self._size()
        if event.type in (FINGERDOWN, FINGERMOTION):
            self.fingers[event.finger_id] = (event.x * w, event.y * h)
            self.touch_seen = True
        elif event.type == FINGERUP:
            self.fingers.pop(event.finger_id, None)
        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            self.fingers['mouse'] = event.pos
            if getattr(event, 'touch', False):
                self.touch_seen = True
        elif event.type == MOUSEMOTION and 'mouse' in self.fingers:
            self.fingers['mouse'] = event.pos
        elif event.type == MOUSEBUTTONUP and event.button == 1:
            self.fingers.pop('mouse', None)
        elif event.type == KEYDOWN and event.key == K_t:
            self.force_show = not self.force_show

    def get_tap(self, event):
        """Returns (x, y) if this event is a tap/click, else None.
        A phone can send both a finger event and a mouse event for one tap,
        so taps closer than 250 ms are counted once."""
        pos = None
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
        elif event.type == FINGERDOWN:
            w, h = self._size()
            pos = (int(event.x * w), int(event.y * h))
        if pos is None:
            return None
        now = pygame.time.get_ticks()
        if now - self._last_tap < 250:
            return None
        self._last_tap = now
        return pos

    def is_on_button(self, pos):
        """True if a tap landed on an on-screen button (so the screen should ignore it)."""
        if not self.enabled:
            return False
        return any(rect.collidepoint(pos) for rect in self.layout.values())

    # ------------------------------------------------------------ layout
    def _nav_names(self, state):
        # Menu items and levels are tapped directly now; BACK is for leaving
        # settings, resuming from pause, and returning to the main menu.
        if state in (c.MAIN_MENU, c.PAUSED, c.LEVEL_SELECT, c.GAME_OVER):
            return ['n_back']
        return []

    def _build_layout(self, state):
        w, h = self._size()
        layout = {}
        if state == c.IN_GAME:
            s, g = 60, 6                 # button size, gap around the centre
            half = s // 2
            cx, cy = 118, h - 104
            layout['left'] = pygame.Rect(cx - half - g - s, cy - half, s, s)
            layout['right'] = pygame.Rect(cx + half + g, cy - half, s, s)
            layout['up'] = pygame.Rect(cx - half, cy - half - g - s, s, s)
            layout['down'] = pygame.Rect(cx - half, cy + half + g, s, s)
            layout['fire'] = pygame.Rect(w - 130, h - 130, 100, 100)
            layout['ice'] = pygame.Rect(w - 235, h - 100, 80, 80)
            layout['pause'] = pygame.Rect(w - 60, 10, 50, 50)
        else:
            names = self._nav_names(state)
            bw, bh, gap = 72, 56, 8
            x = w - 12 - len(names) * (bw + gap) + gap
            for name in names:
                layout[name] = pygame.Rect(x, h - bh - 12, bw, bh)
                x += bw + gap
        return layout

    # ------------------------------------------------------------ per frame
    def update(self, state):
        """Call once per frame, after the event loop."""
        now = pygame.time.get_ticks()
        self._frame += 1

        if self._frame % 30 == 0:
            self._portrait = self._check_portrait()

        self.layout = self._build_layout(state)

        held = set()
        if self.enabled:
            for name, rect in self.layout.items():
                # d-pad buttons get a bigger hit area so diagonals work
                hit = rect.inflate(24, 24) if name in DPAD else rect
                if any(hit.collidepoint(p) for p in self.fingers.values()):
                    held.add(name)

        self.just_pressed = held - self.pressed
        self.pressed = held

        # Menu buttons act like a key press
        for name in self.just_pressed:
            if name in NAV_KEYS:
                self.post_key(NAV_KEYS[name])

        # Game buttons act like held keys (read through pygame.key.get_pressed)
        keys = set()
        if state == c.IN_GAME:
            for name in held:
                keys.update(GAME_KEYS.get(name, ()))
        self.virtual_keys = keys

    # ------------------------------------------------------------ landscape
    def request_landscape(self):
        """Kept so main.py still works. Fullscreen is now requested by the
        browser-side hook installed in __init__ (see _FULLSCREEN_JS)."""
        return

    def _check_portrait(self):
        if sys.platform != 'emscripten':
            return False
        try:
            import platform
            return platform.window.innerHeight > platform.window.innerWidth
        except Exception:
            return False

    # ------------------------------------------------------------ drawing
    def _button_surface(self, name, size, down, font):
        """Each button picture is drawn ONCE and reused every frame."""
        key = (name, size, down)
        surf = self._cache.get(key)
        if surf is not None:
            return surf

        base = COLORS.get(name, DEFAULT_COLOR)
        fill = tuple(min(255, int(ch * 1.6) + 40) for ch in base) if down else base
        surf = pygame.Surface(size, pygame.SRCALPHA)
        box = surf.get_rect()
        pygame.draw.rect(surf, (*fill, 235 if down else 205), box, border_radius=14)
        pygame.draw.rect(surf, (255, 255, 255, 255), box, 2, border_radius=14)

        if name in DPAD:
            cx, cy = box.center
            r = box.width // 4
            points = {
                'left': [(cx + r, cy - r), (cx + r, cy + r), (cx - r, cy)],
                'right': [(cx - r, cy - r), (cx - r, cy + r), (cx + r, cy)],
                'up': [(cx - r, cy + r), (cx + r, cy + r), (cx, cy - r)],
                'down': [(cx - r, cy - r), (cx + r, cy - r), (cx, cy + r)],
            }[name]
            pygame.draw.polygon(surf, (255, 255, 255), points)
        else:
            label = font.render(LABELS[name], True, (255, 255, 255))
            surf.blit(label, label.get_rect(center=box.center))

        self._cache[key] = surf
        return surf

    def draw(self, screen, state, font):
        """Call last in the frame, just before pygame.display.update()."""
        if self._portrait:
            w = screen.get_width()
            bar = pygame.Surface((w, 34), pygame.SRCALPHA)
            bar.fill((0, 0, 0, 190))
            screen.blit(bar, (0, 0))
            text = font.render('Rotate your phone sideways for the best view', True, (255, 255, 0))
            screen.blit(text, text.get_rect(center=(w // 2, 17)))

        if not self.enabled:
            return

        for name, rect in self.layout.items():
            screen.blit(self._button_surface(name, rect.size, name in self.pressed, font), rect.topleft)


# ---------------------------------------------------------------- key patch
_real_get_pressed = pygame.key.get_pressed


def install_key_patch(touch):
    """After this, pygame.key.get_pressed() also reports the on-screen buttons."""
    def get_pressed():
        return _MergedKeys(_real_get_pressed(), touch.virtual_keys)
    pygame.key.get_pressed = get_pressed