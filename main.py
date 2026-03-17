import pygame
import sys
import random
import math

WIDTH, HEIGHT = 800, 650
GAME_HEIGHT = 600
FPS = 60


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Pixel Horror: Sleep or Die")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Verdana", 18, bold=True)
        self.hint_font = pygame.font.SysFont("Verdana", 14, bold=True)
        self.world_font = pygame.font.SysFont("Arial", 16, bold=True)

        self.player_pos = pygame.Vector2(100, GAME_HEIGHT // 2)
        self.floor, self.current_loc = 1, 0
        self.pills_collected = 0
        self.is_hidden = False

        # --- ИСПРАВЛЕННЫЕ ПАРАМЕТРЫ СКОРОСТИ ---
        self.walk_speed = 2.4
        self.run_speed = 4.8
        self.stamina = 100.0
        self.energy = 100.0
        self.paranoia = 0.0

        self.light_on = False
        self.enemy_pos = pygame.Vector2(-500, -500)
        self.enemy_speed = 1.4
        self.enemy_stun_timer = 0

        # Предметы
        self.pills = [{"pos": (random.randint(100, 700), random.randint(100, 500)),
                       "floor": random.randint(1, 2), "loc": random.randint(0, 2)} for _ in range(6)]
        self.batteries = [{"pos": (random.randint(50, 750), random.randint(50, 550)),
                           "floor": random.randint(1, 2), "loc": random.randint(0, 2)} for _ in range(4)]

        # Декор (картины и окна)
        self.decor = [{"pos": (random.randint(50, 700), 40), "type": random.choice(["window", "painting"])} for _ in
                      range(6)]

    def draw_pixel_player(self, x, y):
        pygame.draw.rect(self.screen, (0, 80, 0), (x - 12, y - 12, 24, 24))  # Плащ
        pygame.draw.rect(self.screen, (200, 150, 120), (x - 8, y - 18, 16, 12))  # Голова
        pygame.draw.rect(self.screen, (255, 255, 255), (x - 5, y - 14, 3, 3))  # Глаза
        pygame.draw.rect(self.screen, (255, 255, 255), (x + 2, y - 14, 3, 3))

    def draw_scary_enemy(self, x, y):
        pulse = 32 + int(math.sin(pygame.time.get_ticks() * 0.02) * 5)
        pygame.draw.rect(self.screen, (15, 15, 15), (x - pulse // 2, y - pulse // 2, pulse, pulse))
        glow = abs(int(math.sin(pygame.time.get_ticks() * 0.06) * 155))
        pygame.draw.rect(self.screen, (100 + glow, 0, 0), (x - 9, y - 6, 7, 7))
        pygame.draw.rect(self.screen, (100 + glow, 0, 0), (x + 4, y - 6, 7, 7))

    def draw_decor(self):
        # Рисуем декор на стенах
        for item in self.decor:
            dx, dy = item["pos"]
            if item["type"] == "window":
                pygame.draw.rect(self.screen, (30, 45, 90), (dx, dy, 50, 70))
                pygame.draw.rect(self.screen, (60, 80, 140), (dx, dy, 50, 70), 2)
            else:  # Картина
                pygame.draw.rect(self.screen, (40, 20, 10), (dx, dy, 40, 30))
                pygame.draw.rect(self.screen, (80, 50, 20), (dx + 5, dy + 5, 30, 20))

        # Стулья и Тумбочки
        pygame.draw.rect(self.screen, (35, 20, 10), (150, 450, 30, 40))  # Стул
        pygame.draw.rect(self.screen, (35, 20, 10), (150, 440, 30, 10))  # Спинка

    def draw_ui_panel(self):
        pygame.draw.rect(self.screen, (15, 15, 20), (0, GAME_HEIGHT, WIDTH, 50))
        ctrl = "[WASD] Ходьба [SHIFT] Бег [F] Фонарь [E] Действие" if not self.is_hidden else "[Q] ВЫЙТИ"
        self.screen.blit(self.hint_font.render(ctrl, True, (140, 140, 150)), (20, GAME_HEIGHT + 15))

        hint = ""
        if not self.is_hidden:
            if self.current_loc == 2 and self.floor == 2 and self.player_pos.distance_to(
                    pygame.Vector2(620, 310)) < 100:
                hint = "[E] ЛЕЧЬ СПАТЬ" if self.pills_collected == 6 else f"НУЖНО ТАБЛЕТОК: {6 - self.pills_collected}"
            for b in self.batteries:
                if b["loc"] == self.current_loc and b["floor"] == self.floor:
                    if self.player_pos.distance_to(pygame.Vector2(b["pos"])) < 40: hint = "[E] ВЗЯТЬ БАТАРЕЙКУ"
            for p in self.pills:
                if p["loc"] == self.current_loc and p["floor"] == self.floor:
                    if self.player_pos.distance_to(pygame.Vector2(p["pos"])) < 40: hint = "[E] ВЗЯТЬ ТАБЛЕТКУ"

        if hint:
            h_surf = self.hint_font.render(hint, True, (255, 230, 0))
            self.screen.blit(h_surf, (WIDTH - h_surf.get_width() - 20, GAME_HEIGHT + 15))

    def run(self):
        while True:
            self.screen.fill((0, 0, 0))
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_f: self.light_on = not self.light_on
                    if event.key == pygame.K_q:
                        if self.is_hidden:
                            self.is_hidden = False
                        else:
                            cabs = {0: [pygame.Rect(650, 100, 60, 100)], 1: [pygame.Rect(50, 400, 60, 100)],
                                    2: [pygame.Rect(700, 400, 60, 100)]}
                            for c in cabs.get(self.current_loc, []):
                                if pygame.Rect(self.player_pos.x - 15, self.player_pos.y - 15, 30, 30).colliderect(c):
                                    self.is_hidden = True;
                                    self.light_on = False;
                                    break

                    if event.key == pygame.K_e and not self.is_hidden:
                        if self.pills_collected == 6 and self.current_loc == 2 and self.floor == 2:
                            if self.player_pos.distance_to(pygame.Vector2(620, 310)) < 110:
                                self.die("ВЫ УСНУЛИ... ПОБЕДА!", (0, 255, 0))
                        for p in self.pills[:]:
                            if p["loc"] == self.current_loc and p["floor"] == self.floor:
                                if self.player_pos.distance_to(pygame.Vector2(p["pos"])) < 50:
                                    self.pills.remove(p);
                                    self.pills_collected += 1
                        for b in self.batteries[:]:
                            if b["loc"] == self.current_loc and b["floor"] == self.floor:
                                if self.player_pos.distance_to(pygame.Vector2(b["pos"])) < 50:
                                    self.batteries.remove(b);
                                    self.energy = min(100, self.energy + 45)

            # Движение
            if not self.is_hidden:
                keys = pygame.key.get_pressed()
                is_run = keys[pygame.K_LSHIFT] and self.stamina > 5
                speed = self.run_speed if is_run else self.walk_speed
                move = pygame.Vector2(0, 0)
                if keys[pygame.K_a]: move.x = -1
                if keys[pygame.K_d]: move.x = 1
                if keys[pygame.K_w]: move.y = -1
                if keys[pygame.K_s]: move.y = 1
                if move.length() > 0:
                    self.player_pos += move.normalize() * speed
                    self.stamina = max(0, self.stamina - 0.7) if is_run else min(100, self.stamina + 0.3)
                else:
                    self.stamina = min(100, self.stamina + 0.5)

                if self.player_pos.x > WIDTH:
                    self.current_loc += 1; self.player_pos.x = 20; self.stun()
                elif self.player_pos.x < 0:
                    self.current_loc -= 1; self.player_pos.x = WIDTH - 20; self.stun()
                if self.current_loc == 1 and pygame.Rect(WIDTH // 2 - 40, 30, 80, 60).collidepoint(self.player_pos):
                    if keys[pygame.K_w] or keys[pygame.K_s]:
                        self.floor = 2 if self.floor == 1 else 1
                        self.player_pos.y = 500 if self.floor == 1 else 150;
                        self.stun()

            if self.pills_collected >= 3 and not self.is_hidden:
                if self.enemy_stun_timer > 0:
                    self.enemy_stun_timer -= 1
                else:
                    d = self.player_pos - self.enemy_pos
                    self.enemy_pos += d.normalize() * (self.enemy_speed if self.light_on else self.enemy_speed * 0.6)
                    if self.player_pos.distance_to(self.enemy_pos) < 22: self.die("ТЕБЯ НАШЛИ")

            # РИСОВАНИЕ
            for x in range(0, WIDTH, 40):
                for y in range(0, GAME_HEIGHT, 40):
                    c = (20, 20, 25) if (x + y) % 80 == 0 else (15, 15, 20)
                    pygame.draw.rect(self.screen, c, (x, y, 40, 40))
            self.draw_decor()

            if self.current_loc == 1:
                pygame.draw.rect(self.screen, (50, 40, 30), (WIDTH // 2 - 40, 30, 80, 60))
                lbl = self.world_font.render("НА 2 ЭТАЖ" if self.floor == 1 else "НА 1 ЭТАЖ", True, (200, 200, 200))
                self.screen.blit(lbl, (WIDTH // 2 - lbl.get_width() // 2, 100))

            cabs = {0: [pygame.Rect(650, 100, 60, 100)], 1: [pygame.Rect(50, 400, 60, 100)],
                    2: [pygame.Rect(700, 400, 60, 100)]}
            for c in cabs.get(self.current_loc, []):
                pygame.draw.rect(self.screen, (60, 30, 10), c)
                pygame.draw.rect(self.screen, (200, 180, 50), (c.centerx - 2, c.centery, 4, 10))

            if self.current_loc == 2 and self.floor == 2:
                bed_r = pygame.Rect(550, 200, 140, 220)
                pygame.draw.rect(self.screen, (40, 60, 150), bed_r)
                pygame.draw.rect(self.screen, (220, 220, 220), (560, 210, 120, 35))
                if self.pills_collected == 6: pygame.draw.rect(self.screen, (255, 255, 0), bed_r.inflate(10, 10), 3)

            for p in self.pills:
                if p["loc"] == self.current_loc and p["floor"] == self.floor:
                    pygame.draw.circle(self.screen, (150, 150, 255), p["pos"], 7)
            for b in self.batteries:
                if b["loc"] == self.current_loc and b["floor"] == self.floor:
                    pygame.draw.rect(self.screen, (255, 255, 0), (b["pos"][0] - 5, b["pos"][1] - 8, 10, 16))

            if not self.is_hidden: self.draw_pixel_player(int(self.player_pos.x), int(self.player_pos.y))
            if self.pills_collected >= 3: self.draw_scary_enemy(int(self.enemy_pos.x), int(self.enemy_pos.y))

            # СВЕТ
            dark = pygame.Surface((WIDTH, GAME_HEIGHT))
            dark.fill((0, 0, 0))
            if not self.is_hidden:
                rad = 220 if (self.light_on and self.energy > 0) else 45
                if self.light_on and self.energy > 0 and random.random() < (0.1 if self.energy < 20 else 0.01):
                    pass
                else:
                    pygame.draw.circle(dark, (255, 255, 255), (int(self.player_pos.x), int(self.player_pos.y)), rad)
                if self.light_on and self.energy > 0:
                    self.energy -= 0.06;
                    self.paranoia = max(0, self.paranoia - 0.3)
                else:
                    self.paranoia += 0.15
            else:
                self.paranoia += 0.3
            self.screen.blit(dark, (0, 0), special_flags=pygame.BLEND_MULT)

            # UI
            self.draw_ui_panel()
            pygame.draw.rect(self.screen, (255, 255, 0), (20, 20, int(self.energy * 1.5), 10))  # Фонарь
            pygame.draw.rect(self.screen, (0, 150, 255), (20, 35, int(self.stamina * 1.5), 10))  # Стамина
            pygame.draw.rect(self.screen, (150, 0, 200), (20, 50, int(self.paranoia * 1.5), 10))  # Паранойя
            self.screen.blit(self.font.render(f"Таблетки: {self.pills_collected}/6", True, (255, 255, 255)), (20, 65))
            if self.paranoia >= 100: self.die("СЕРДЦЕ ОСТАНОВИЛОСЬ")
            pygame.display.flip()
            self.clock.tick(FPS)

    def stun(self):
        self.enemy_pos = pygame.Vector2(-200, -200); self.enemy_stun_timer = 100

    def die(self, m, color=(255, 0, 0)):
        self.screen.fill((0, 0, 0));
        self.screen.blit(self.font.render(m, True, color), (WIDTH // 2 - 120, GAME_HEIGHT // 2))
        pygame.display.flip();
        pygame.time.wait(3000);
        pygame.quit();
        sys.exit()


if __name__ == "__main__":
    Game().run()