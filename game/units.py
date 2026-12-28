# units.py
import pygame
import math
from settings import Settings
from game_state import game_state

set = Settings()

class Player(pygame.sprite.Sprite):
    def __init__(self, image_dict=None):
        super().__init__()
        self.image_dict = image_dict or {}
        self.default_image = self.image_dict.get("none") if self.image_dict else None
        if self.default_image:
            self.image = self.default_image
            self.rect = self.image.get_rect()
        else:
            self.image = pygame.Surface((40, 50))
            self.image.fill(set.blue)
            self.rect = self.image.get_rect()
        self.rect.midbottom = (set.screen_width//2, set.screen_height - 50)

        self.speed = game_state.speed
        self.attack_speed = game_state.attack_speed
        self.bullet_damage = game_state.bullet_damage
        self.bullet_size = game_state.bullet_size
        self.bullet_speed = game_state.bullet_speed

        self.shoot_timer = 0
        self.invincible = 0
        self.rocket_cooldown = 0
        self.rocket_interval = set.rocket_interval
        self.side_guns_cooldown = 0
        self.side_guns_interval = set.side_guns_interval

        self.update_ship_image()

    def update_ship_image(self):
        if not self.image_dict:
            return
        has_rocket = game_state.rocket_unlocked
        has_sidegun = game_state.side_guns_unlocked
        if has_rocket and has_sidegun:
            key = "both"
        elif has_rocket:
            key = "rocket"
        elif has_sidegun:
            key = "sidegun"
        else:
            key = "none"
        new_image = self.image_dict.get(key)
        if new_image:
            self.image = new_image
            old_center = self.rect.center
            self.rect = self.image.get_rect()
            self.rect.center = old_center

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += self.speed
        self.rect.clamp_ip(pygame.Rect(0, 0, set.screen_width, set.screen_height))

        if self.shoot_timer > 0:
            self.shoot_timer -= 1
        if self.invincible > 0:
            self.invincible -= 1
        if self.rocket_cooldown > 0:
            self.rocket_cooldown -= 1
        if self.side_guns_cooldown > 0:
            self.side_guns_cooldown -= 1

    def shoot(self):
        if self.shoot_timer == 0:
            self.shoot_timer = self.attack_speed
            width = self.bullet_size
            height = 15
            return Bullet(self.rect.midtop, self.bullet_speed, self.bullet_damage, width, height, is_player=True)
        return None

    def shoot_rocket(self, enemies_group):
        if not game_state.rocket_unlocked:
            return None
        if self.rocket_cooldown > 0:
            return None
        if not enemies_group:
            return None
        nearest = None
        min_dist = float('inf')
        for enemy in enemies_group:
            dx = enemy.rect.centerx - self.rect.centerx
            dy = enemy.rect.centery - self.rect.centery
            dist = math.hypot(dx, dy)
            if dist < min_dist:
                min_dist = dist
                nearest = enemy
        if nearest is None:
            return None
        self.rocket_cooldown = self.rocket_interval
        damage = set.rocket_base_damage + game_state.rocket_level * set.rocket_damage_increment
        return Rocket(self.rect.center, set.rocket_speed, damage, target=nearest)

    def shoot_side_guns(self):
        if not game_state.side_guns_unlocked:
            return None
        if self.side_guns_cooldown > 0:
            return None
        self.side_guns_cooldown = max(20, self.side_guns_interval - game_state.side_guns_level * set.side_guns_interval_decrement)
        damage = set.side_guns_base_damage + game_state.side_guns_level * set.side_guns_damage_increment
        bullets = []
        for offset in (-15, 15):
            pos = (self.rect.centerx + offset, self.rect.top)
            bullet = Bullet(pos, set.side_guns_speed, damage, 8, 20, is_player=True)
            bullets.append(bullet)
        return bullets

    def trigger_bomb(self, enemies_group):
        if not game_state.bomb_unlocked:
            return False
        if not game_state.use_bomb():
            return False
        damage = set.bomb_base_damage + game_state.bomb_level * set.bomb_damage_increment
        for enemy in enemies_group:
            enemy.health -= damage
        return True

    def apply_upgrades(self):
        self.speed = game_state.speed
        self.attack_speed = game_state.attack_speed
        self.bullet_damage = game_state.bullet_damage
        self.bullet_size = game_state.bullet_size
        self.bullet_speed = game_state.bullet_speed
        self.update_ship_image()

    def get_shield_damage_reduction(self):
        if game_state.shield_unlocked:
            return min(game_state.shield_level * set.shield_avoid_chance_per_level, 0.8)
        return 0


class Rocket(pygame.sprite.Sprite):
    def __init__(self, pos, speed, damage, target=None):
        super().__init__()
        self.pos = pygame.Vector2(pos)
        self.speed = speed
        self.damage = damage
        self.target = target
        self.image = pygame.Surface((12, 12))
        self.image.fill(set.gold)
        self.rect = self.image.get_rect(center=pos)
        self.velocity = pygame.Vector2(0, -1)

    def update(self):
        if self.target and self.target.alive():
            target_vec = pygame.Vector2(self.target.rect.center) - self.pos
            if target_vec.length() > 0:
                target_vec.normalize_ip()
                self.velocity = self.velocity.lerp(target_vec, 0.1).normalize()
        self.pos += self.velocity * self.speed
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        if (self.rect.bottom < 0 or self.rect.top > set.screen_height or
            self.rect.right < 0 or self.rect.left > set.screen_width):
            self.kill()


class Alien(pygame.sprite.Sprite):
    def __init__(self, x, y, health, speed, is_elite=False):
        super().__init__()
        self.health = health
        self.max_health = health
        self.speed = speed
        self.is_elite = is_elite
        size = 40 if is_elite else 35
        self.image = pygame.Surface((size, size))
        color = set.purple if is_elite else set.red
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > set.screen_height:
            self.kill()


class Bullet(pygame.sprite.Sprite):
    def __init__(self, pos, speed, damage, width, height, is_player=True):
        super().__init__()
        self.speed = speed
        self.damage = damage
        self.is_player = is_player
        self.image = pygame.Surface((width, height))
        self.image.fill(set.yellow if is_player else set.red)
        self.rect = self.image.get_rect()
        self.rect.center = pos

    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0 or self.rect.top > set.screen_height:
            self.kill()
        if self.rect.right < 0 or self.rect.left > set.screen_width:
            self.kill()