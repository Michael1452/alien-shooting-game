# main.py
import pygame
import sys
import os
import random
import math
from settings import Settings
from units import Player
from game_state import game_state
from upgrade import UPGRADE_ITEMS
from level_generator import generate_waves
import screens
import gamelogic

set = Settings()

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        pygame.mixer.music.set_volume(0.5)

        self.screen = pygame.display.set_mode((set.screen_width, set.screen_height))
        pygame.display.set_caption("星际猎手 - 无限升级")
        self.clock = pygame.time.Clock()

        try:
            self.font_large = pygame.font.SysFont('notosanscjksc', 70)
            self.font_medium = pygame.font.SysFont('notosanscjksc', 50)
            self.font_small = pygame.font.SysFont('notosanscjksc', 36)
        except:
            self.font_large = pygame.font.Font(None, 70)
            self.font_medium = pygame.font.Font(None, 50)
            self.font_small = pygame.font.Font(None, 36)

        # 加载背景
        self.background = None
        if os.path.exists(set.background_image):
            try:
                bg = pygame.image.load(set.background_image).convert()
                self.background = pygame.transform.scale(bg, (set.screen_width, set.screen_height))
                print("✅ 背景图片加载成功")
            except Exception as e:
                print(f"❌ 背景图片加载失败: {e}")
        else:
            print("⚠️ 背景图片不存在")

        # ---- 菜单背景图 ----
        self.menu_bg_image = None
        if hasattr(set, 'menu_background') and os.path.exists(set.menu_background):
            try:
                self.menu_bg_image = pygame.image.load(set.menu_background).convert_alpha()
                print("✅ 菜单背景图加载成功")
            except Exception as e:
                print(f"❌ 菜单背景图加载失败: {e}")
        else:
            if self.background:
                self.menu_bg_image = self.background.copy()
            else:
                print("⚠️ 菜单背景图不存在，使用纯色")

        # 加载飞船图片
        self.ship_images = {}
        for key, path in set.ship_images.items():
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    self.ship_images[key] = img
                    print(f"✅ 加载飞船图片: {path}")
                except Exception as e:
                    print(f"❌ 飞船图片 {path} 加载失败: {e}")
            else:
                print(f"⚠️ 飞船图片 {path} 不存在")

        # 加载音效
        self.sound_explosion = None
        if os.path.exists(set.sound_explosion):
            try:
                self.sound_explosion = pygame.mixer.Sound(set.sound_explosion)
                print("✅ 爆炸音效加载成功")
            except Exception as e:
                print(f"❌ 爆炸音效加载失败: {e}")

        self.sound_shoot = None
        if os.path.exists(set.sound_shoot):
            try:
                self.sound_shoot = pygame.mixer.Sound(set.sound_shoot)
                if hasattr(game_state, 'shoot_volume'):
                    self.sound_shoot.set_volume(game_state.shoot_volume)
                else:
                    self.sound_shoot.set_volume(set.shoot_volume)
                print(f"✅ 射击音效加载成功，音量 {self.sound_shoot.get_volume()}")
            except Exception as e:
                print(f"❌ 射击音效加载失败: {e}")

        self.shoot_sound_counter_main = 0
        self.shoot_sound_counter_side = 0

        self.state = "SPLASH"
        self.splash_timer = 180
        self.has_save = False
        self.current_music_state = None
        self.current_music_path = None
        self.reset_all()

        # ---- 菜单动画状态 ----
        self.menu_angle = 0
        self.menu_scale = set.menu_scale_start
        self.menu_alpha = set.menu_alpha_start
        self.menu_timer = 0

        # 计算每帧增量（基于 60fps）
        self.scale_increment = (set.menu_scale_end - set.menu_scale_start) / (set.menu_animation_duration * 60)
        self.alpha_decrement = (set.menu_alpha_start - set.menu_alpha_end) / (set.menu_animation_duration * 60)

        # 初始化粒子
        self.menu_particles = []
        for _ in range(set.menu_particle_count):
            self.menu_particles.append(self.create_particle())

        # 尝试加载存档
        if os.path.exists(set.save_file):
            if game_state.load():
                self.has_save = True
                if self.sound_shoot:
                    self.sound_shoot.set_volume(game_state.shoot_volume)

        self.play_music("MENU")

    def reset_all(self):
        self.player = None
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.rockets = pygame.sprite.Group()
        self.level = game_state.level if game_state.level > 0 else 1
        self.enemies_killed = 0
        self.level_clear = False
        self.spawn_queue = []
        self.current_wave = 0
        self.wave_timer = 0
        self.wave_delay = set.wave_delay_frames
        self.main_weapon_timer = 0
        self.shoot_sound_counter_main = 0
        self.shoot_sound_counter_side = 0

    def create_particle(self):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1, set.menu_particle_speed)
        return {
            'x': set.screen_width // 2,
            'y': set.screen_height // 2,
            'vx': math.cos(angle) * speed,
            'vy': math.sin(angle) * speed,
            'life': random.uniform(0.5, 1.5),
            'max_life': random.uniform(0.5, 1.5),
            'size': random.randint(2, 5)
        }

    def play_music(self, state):
        music_path = set.music_files.get(state)
        if music_path and self.current_music_path == music_path:
            return
        if music_path and os.path.exists(music_path):
            try:
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.play(-1)
                self.current_music_state = state
                self.current_music_path = music_path
                print(f"🎵 播放音乐: {music_path}")
            except Exception as e:
                print(f"❌ 无法加载音乐 '{music_path}': {e}")
                pygame.mixer.music.stop()
                self.current_music_state = None
                self.current_music_path = None
        else:
            pygame.mixer.music.stop()
            self.current_music_state = None
            self.current_music_path = None
            if music_path:
                print(f"⚠️ 音乐文件不存在: {music_path}")

    def start_or_continue(self):
        if self.has_save and game_state.level > 0:
            self.level = game_state.level
        else:
            game_state.reset()
            game_state.save()
            self.level = 1
            game_state.level = 1
        self.create_player()
        if self.player:
            self.player.apply_upgrades()
            game_state.reset_health()
        self.load_level()
        self.state = "PLAYING"
        self.play_music("PLAYING")

    def create_player(self):
        self.player = Player(self.ship_images)
        self.all_sprites.add(self.player)

    def load_level(self):
        self.all_sprites.empty()
        self.enemies.empty()
        self.player_bullets.empty()
        self.enemy_bullets.empty()
        self.rockets.empty()

        if self.player:
            self.player.rect.midbottom = (set.screen_width//2, set.screen_height - 50)
            self.player.invincible = 60
            self.player.apply_upgrades()
            game_state.reset_health()
            self.all_sprites.add(self.player)

        waves = generate_waves(self.level)
        self.spawn_queue = waves
        self.current_wave = 0
        self.wave_timer = 0
        self.enemies_killed = 0
        self.level_clear = False
        self.main_weapon_timer = 0
        self.shoot_sound_counter_main = 0
        self.shoot_sound_counter_side = 0

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if self.state == "SPLASH":
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    self.state = "MENU"
                    if os.path.exists(set.save_file):
                        if game_state.load():
                            self.has_save = True
                            if self.sound_shoot:
                                self.sound_shoot.set_volume(game_state.shoot_volume)
                    self.play_music("MENU")
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = pygame.mouse.get_pos()
                if self.state == "MENU":
                    if hasattr(self, 'buttons'):
                        for name, rect in self.buttons.items():
                            if rect.collidepoint(pos):
                                if name == "start":
                                    self.start_or_continue()
                                elif name == "levels":
                                    self.state = "LEVEL_SELECT"
                                    self.play_music("LEVEL_SELECT")
                                elif name == "lab":
                                    self.state = "LAB"
                                    self.play_music("LAB")
                                    if self.player is None:
                                        self.create_player()
                                    self.player.rect.midbottom = (set.screen_width//2, set.screen_height - 50)
                                elif name == "settings":
                                    self.state = "SETTINGS"
                                    self.play_music("MENU")

                elif self.state == "LEVEL_SELECT":
                    if hasattr(self, 'buttons'):
                        for name, rect in self.buttons.items():
                            if rect.collidepoint(pos):
                                if name == "back":
                                    self.state = "MENU"
                                    self.play_music("MENU")
                                else:
                                    if isinstance(name, int) and name <= game_state.unlocked_level:
                                        self.level = name
                                        game_state.level = name
                                        game_state.save()
                                        if self.player is None:
                                            self.create_player()
                                        else:
                                            self.player.rect.midbottom = (set.screen_width//2, set.screen_height - 50)
                                            self.player.invincible = 60
                                        self.load_level()
                                        self.state = "PLAYING"
                                        self.play_music("PLAYING")

                elif self.state == "SETTINGS":
                    if hasattr(self, 'buttons'):
                        for name, rect in self.buttons.items():
                            if rect.collidepoint(pos):
                                if name == "delete":
                                    game_state.delete_save()
                                    self.has_save = False
                                    self.reset_all()
                                    self.state = "MENU"
                                    self.play_music("MENU")
                                elif name == "vol_minus":
                                    game_state.shoot_volume = max(0.0, game_state.shoot_volume - 0.1)
                                    game_state.save()
                                    if self.sound_shoot:
                                        self.sound_shoot.set_volume(game_state.shoot_volume)
                                elif name == "vol_plus":
                                    game_state.shoot_volume = min(1.0, game_state.shoot_volume + 0.1)
                                    game_state.save()
                                    if self.sound_shoot:
                                        self.sound_shoot.set_volume(game_state.shoot_volume)
                                elif name == "freq_minus":
                                    game_state.shoot_frequency = max(1, game_state.shoot_frequency - 1)
                                    game_state.save()
                                elif name == "freq_plus":
                                    game_state.shoot_frequency = min(10, game_state.shoot_frequency + 1)
                                    game_state.save()
                                elif name == "back":
                                    self.state = "MENU"
                                    self.play_music("MENU")

                elif self.state == "UPGRADE":
                    if hasattr(self, 'buttons'):
                        for name, rect in self.buttons.items():
                            if rect.collidepoint(pos):
                                if name.startswith("upgrade_"):
                                    idx = int(name.split("_")[1])
                                    self.try_upgrade(idx)
                                elif name == "next_level":
                                    self.next_level()
                                elif name == "quit_to_menu":
                                    self.state = "MENU"
                                    self.reset_all()
                                    self.play_music("MENU")

                elif self.state == "GAMEOVER":
                    if hasattr(self, 'buttons'):
                        for name, rect in self.buttons.items():
                            if rect.collidepoint(pos):
                                if name == "retry":
                                    self.load_level()
                                    self.state = "PLAYING"
                                    self.play_music("PLAYING")
                                elif name == "main_menu":
                                    self.state = "MENU"
                                    self.reset_all()
                                    self.play_music("MENU")

                elif self.state == "LAB":
                    if hasattr(self, 'buttons'):
                        for name, rect in self.buttons.items():
                            if rect.collidepoint(pos):
                                if name.startswith("lab_upgrade_"):
                                    idx = int(name.split("_")[2])
                                    self.try_upgrade(idx)
                                elif name.startswith("lab_equip_"):
                                    equip_key = name.split("_", 2)[2]
                                    self.handle_equip_action(equip_key)
                                elif name == "lab_back":
                                    self.state = "MENU"
                                    self.play_music("MENU")
                                    if self.player:
                                        self.player.apply_upgrades()

            if self.state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_b:
                        if self.player:
                            if self.player.trigger_bomb(self.enemies):
                                for enemy in self.enemies.copy():
                                    if enemy.health <= 0:
                                        enemy.kill()
                                        self.enemies_killed += 1
                                        game_state.score += set.score_per_enemy
                                        game_state.add_coins(1 if not enemy.is_elite else 5)
                                game_state.save()
                                print("💥 炸弹引爆！")
                            else:
                                print("炸弹未解锁或金币不足")

    def handle_equip_action(self, equip_key):
        if equip_key == "rocket":
            if not game_state.rocket_unlocked:
                if game_state.unlock_rocket():
                    print("火箭解锁成功！")
                else:
                    print("金币不足")
            else:
                if game_state.upgrade_rocket():
                    print("火箭升级成功！")
                else:
                    print("金币不足")
        elif equip_key == "side_guns":
            if not game_state.side_guns_unlocked:
                if game_state.unlock_side_guns():
                    print("侧炮解锁成功！")
                else:
                    print("金币不足")
            else:
                if game_state.upgrade_side_guns():
                    print("侧炮升级成功！")
                else:
                    print("金币不足")
        elif equip_key == "shield":
            if not game_state.shield_unlocked:
                if game_state.unlock_shield():
                    print("护盾解锁成功！")
                else:
                    print("金币不足")
            else:
                if game_state.upgrade_shield():
                    print("护盾升级成功！")
                else:
                    print("金币不足")
        elif equip_key == "bomb":
            if not game_state.bomb_unlocked:
                if game_state.unlock_bomb():
                    print("炸弹解锁成功！")
                else:
                    print("金币不足")
            else:
                if game_state.upgrade_bomb():
                    print("炸弹升级成功！")
                else:
                    print("金币不足")
        if self.player:
            self.player.apply_upgrades()

    def try_upgrade(self, index):
        item = UPGRADE_ITEMS[index]
        success = item["method"]()
        if success and self.player:
            self.player.apply_upgrades()

    def next_level(self):
        next_level = self.level + 1
        required_score = game_state.get_score_requirement(next_level)
        if game_state.score < required_score:
            print(f"⚠️ 未解锁第 {next_level} 关，需要总分 ≥ {required_score}，当前总分 {game_state.score}")
            return
        self.level = next_level
        game_state.level = self.level
        coins_earned = set.coins_base + (self.level - 1) * set.coins_per_level
        game_state.add_coins(coins_earned)
        game_state.save()
        self.load_level()
        self.state = "PLAYING"
        self.play_music("PLAYING")

    def update(self):
        # ---- 菜单动画更新 ----
        self.menu_timer += 1
        # 同时放大并淡出
        self.menu_scale += self.scale_increment
        self.menu_alpha -= self.alpha_decrement
        # 如果达到终点，重置
        if self.menu_scale >= set.menu_scale_end or self.menu_alpha <= set.menu_alpha_end:
            self.menu_scale = set.menu_scale_start
            self.menu_alpha = set.menu_alpha_start

        # 旋转
        self.menu_angle += set.menu_rotate_speed

        # 更新粒子
        for p in self.menu_particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1/60
            if p['life'] <= 0 or p['x'] < -50 or p['x'] > set.screen_width+50 or p['y'] < -50 or p['y'] > set.screen_height+50:
                new_p = self.create_particle()
                p.update(new_p)

        # ---- 状态更新 ----
        if self.state == "SPLASH":
            self.splash_timer -= 1
            if self.splash_timer <= 0:
                self.state = "MENU"
                self.has_save = game_state.load()
                self.play_music("MENU")
            return

        if self.state != "PLAYING":
            return

        gamelogic.update_game(self)

    def draw(self):
        if self.state in ("SPLASH", "PLAYING"):
            if self.background:
                self.screen.blit(self.background, (0, 0))
            else:
                self.screen.fill(set.bg_color)

        if self.state == "SPLASH":
            screens.draw_splash(self.screen, self.font_large, self.font_medium, self.font_small)
        elif self.state == "MENU":
            self.buttons = screens.draw_menu(
                self.screen, self.font_large, self.font_medium, self.font_small,
                self.has_save, self.menu_bg_image,
                angle=self.menu_angle, scale=self.menu_scale, alpha=self.menu_alpha,
                particles=self.menu_particles
            )
        elif self.state == "SETTINGS":
            if not self.background:
                self.screen.fill(set.bg_color)
            self.buttons = screens.draw_settings(self.screen, self.font_large, self.font_medium, self.font_small, game_state)
        elif self.state == "LEVEL_SELECT":
            if not self.background:
                self.screen.fill(set.bg_color)
            self.buttons = screens.draw_level_select(self.screen, self.font_medium, self.font_small, game_state, self.level)
        elif self.state == "PLAYING":
            self.all_sprites.draw(self.screen)
            for enemy in self.enemies:
                if enemy.health > 0:
                    bar_width = 30
                    bar_height = 5
                    bar_x = enemy.rect.centerx - bar_width // 2
                    bar_y = enemy.rect.top - 10
                    pygame.draw.rect(self.screen, set.red, (bar_x, bar_y, bar_width, bar_height))
                    health_ratio = enemy.health / enemy.max_health
                    pygame.draw.rect(self.screen, set.green, (bar_x, bar_y, int(bar_width * health_ratio), bar_height))
                    pygame.draw.rect(self.screen, set.white, (bar_x, bar_y, bar_width, bar_height), 1)
            screens.draw_hud(self.screen, self.font_small, self.player, self.level, game_state, self.enemies)
            self.buttons = {}
        elif self.state == "UPGRADE":
            self.buttons = screens.draw_upgrade(self.screen, self.font_large, self.font_medium, self.font_small, game_state, self.level)
        elif self.state == "GAMEOVER":
            self.buttons = screens.draw_game_over(self.screen, self.font_large, self.font_medium, self.font_small, game_state, self.level)
        elif self.state == "LAB":
            if not self.background:
                self.screen.fill(set.bg_color)
            self.buttons = screens.draw_lab(self.screen, self.font_large, self.font_medium, self.font_small, game_state, self.player)

        self.play_music(self.state)
        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(set.fps)

if __name__ == "__main__":
    game = Game()
    game.run()