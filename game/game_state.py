# game_state.py
import os
import json
import hashlib
import zlib
import base64
from settings import Settings

set = Settings()

class GameState:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.reset()

    def reset(self):
        # 基础升级属性
        self.speed = set.base_speed
        self.attack_speed = set.base_attack_speed
        self.bullet_damage = set.base_bullet_damage
        self.bullet_size = set.base_bullet_size
        self.bullet_speed = set.base_bullet_speed
        self.speed_level = 0
        self.attack_speed_level = 0
        self.bullet_damage_level = 0
        self.bullet_size_level = 0
        self.bullet_speed_level = 0

        # 进度
        self.level = 0
        self.unlocked_level = 1
        self.coins = 0
        self.score = 0

        # 生命值
        self.max_health = set.max_health
        self.player_health = self.max_health

        # 装备
        self.rocket_unlocked = False
        self.rocket_level = 0
        self.side_guns_unlocked = False
        self.side_guns_level = 0
        self.shield_unlocked = False
        self.shield_level = 0
        self.bomb_unlocked = False
        self.bomb_level = 0

        # 关卡得分
        self.level_scores = {}

        # 音效设置
        self.shoot_volume = set.shoot_volume
        self.shoot_frequency = set.shoot_sound_frequency

    # ---------- 生命值方法 ----------
    def reset_health(self):
        self.player_health = self.max_health

    def take_damage(self, amount):
        self.player_health = max(0, self.player_health - amount)
        return self.player_health <= 0

    def is_full_health(self):
        return self.player_health >= self.max_health

    # ---------- 升级费用 ----------
    def get_upgrade_cost(self, level):
        return set.upgrade_cost_base + level * set.upgrade_cost_increment

    def get_equip_upgrade_cost(self, level):
        return set.equip_upgrade_cost_base + level * set.equip_upgrade_cost_increment

    # ---------- 基础升级方法（必须存在） ----------
    def upgrade_speed(self):
        cost = self.get_upgrade_cost(self.speed_level)
        if self.coins >= cost:
            self.coins -= cost
            self.speed_level += 1
            self.speed += set.speed_increment
            self.save()
            return True
        return False

    def upgrade_attack_speed(self):
        cost = self.get_upgrade_cost(self.attack_speed_level)
        if self.coins >= cost:
            self.coins -= cost
            self.attack_speed_level += 1
            self.attack_speed = max(2, self.attack_speed - set.attack_speed_decrement)
            self.save()
            return True
        return False

    def upgrade_bullet_damage(self):
        cost = self.get_upgrade_cost(self.bullet_damage_level)
        if self.coins >= cost:
            self.coins -= cost
            self.bullet_damage_level += 1
            self.bullet_damage += set.bullet_damage_increment
            self.save()
            return True
        return False

    def upgrade_bullet_size(self):
        cost = self.get_upgrade_cost(self.bullet_size_level)
        if self.coins >= cost:
            self.coins -= cost
            self.bullet_size_level += 1
            self.bullet_size += set.bullet_size_increment
            self.save()
            return True
        return False

    def upgrade_bullet_speed(self):
        cost = self.get_upgrade_cost(self.bullet_speed_level)
        if self.coins >= cost:
            self.coins -= cost
            self.bullet_speed_level += 1
            self.bullet_speed += set.bullet_speed_increment
            self.save()
            return True
        return False

    # ---------- 装备 ----------
    def unlock_rocket(self):
        if not self.rocket_unlocked and self.coins >= set.equip_unlock_cost:
            self.coins -= set.equip_unlock_cost
            self.rocket_unlocked = True
            self.save()
            return True
        return False

    def upgrade_rocket(self):
        if self.rocket_unlocked:
            cost = self.get_equip_upgrade_cost(self.rocket_level)
            if self.coins >= cost:
                self.coins -= cost
                self.rocket_level += 1
                self.save()
                return True
        return False

    def unlock_side_guns(self):
        if not self.side_guns_unlocked and self.coins >= set.equip_unlock_cost:
            self.coins -= set.equip_unlock_cost
            self.side_guns_unlocked = True
            self.save()
            return True
        return False

    def upgrade_side_guns(self):
        if self.side_guns_unlocked:
            cost = self.get_equip_upgrade_cost(self.side_guns_level)
            if self.coins >= cost:
                self.coins -= cost
                self.side_guns_level += 1
                self.save()
                return True
        return False

    def unlock_shield(self):
        if not self.shield_unlocked and self.coins >= set.equip_unlock_cost:
            self.coins -= set.equip_unlock_cost
            self.shield_unlocked = True
            self.save()
            return True
        return False

    def upgrade_shield(self):
        if self.shield_unlocked:
            cost = self.get_equip_upgrade_cost(self.shield_level)
            if self.coins >= cost:
                self.coins -= cost
                self.shield_level += 1
                self.save()
                return True
        return False

    def unlock_bomb(self):
        if not self.bomb_unlocked and self.coins >= set.bomb_unlock_cost:
            self.coins -= set.bomb_unlock_cost
            self.bomb_unlocked = True
            self.save()
            return True
        return False

    def upgrade_bomb(self):
        if self.bomb_unlocked:
            cost = set.bomb_upgrade_cost_base + self.bomb_level * set.bomb_upgrade_cost_inc
            if self.coins >= cost:
                self.coins -= cost
                self.bomb_level += 1
                self.save()
                return True
        return False

    def use_bomb(self):
        if self.bomb_unlocked and self.coins >= set.bomb_use_cost:
            self.coins -= set.bomb_use_cost
            self.save()
            return True
        return False

    def add_coins(self, amount):
        self.coins += amount
        self.save()

    def add_level_score(self, level, score):
        if level in self.level_scores:
            return
        self.level_scores[level] = score
        self.score += score
        self.unlock_levels_based_on_score()
        self.save()

    def get_score_requirement(self, level):
        return set.score_requirement_coefficient * level * level

    def unlock_levels_based_on_score(self):
        while True:
            next_level = self.unlocked_level + 1
            if self.score >= self.get_score_requirement(next_level):
                self.unlocked_level = next_level
            else:
                break

    # ---------- 保存/加载 ----------
    def save(self):
        data = {
            "level": self.level,
            "unlocked_level": self.unlocked_level,
            "coins": self.coins,
            "score": self.score,
            "speed_level": self.speed_level,
            "attack_speed_level": self.attack_speed_level,
            "bullet_damage_level": self.bullet_damage_level,
            "bullet_size_level": self.bullet_size_level,
            "bullet_speed_level": self.bullet_speed_level,
            "rocket_unlocked": self.rocket_unlocked,
            "rocket_level": self.rocket_level,
            "side_guns_unlocked": self.side_guns_unlocked,
            "side_guns_level": self.side_guns_level,
            "shield_unlocked": self.shield_unlocked,
            "shield_level": self.shield_level,
            "bomb_unlocked": self.bomb_unlocked,
            "bomb_level": self.bomb_level,
            "level_scores": json.dumps(self.level_scores),
            "shoot_volume": self.shoot_volume,
            "shoot_frequency": self.shoot_frequency,
        }
        json_str = json.dumps(data, sort_keys=True)
        checksum = hashlib.sha256(json_str.encode()).hexdigest()
        compressed = zlib.compress(json_str.encode())
        combined = checksum.encode() + b'|' + base64.b64encode(compressed)
        with open(set.save_file, "wb") as f:
            f.write(combined)

    def load(self):
        if not os.path.exists(set.save_file):
            return False
        try:
            with open(set.save_file, "rb") as f:
                combined = f.read()
            checksum, rest = combined.split(b'|', 1)
            checksum = checksum.decode()
            compressed = base64.b64decode(rest)
            json_str = zlib.decompress(compressed).decode()
            if hashlib.sha256(json_str.encode()).hexdigest() != checksum:
                print("存档校验失败")
                return False
            data = json.loads(json_str)
            for key, value in data.items():
                if key == "level_scores":
                    self.level_scores = json.loads(value)
                else:
                    setattr(self, key, value)
            # 重新计算衍生属性
            self.speed = set.base_speed + self.speed_level * set.speed_increment
            self.attack_speed = max(2, set.base_attack_speed - self.attack_speed_level * set.attack_speed_decrement)
            self.bullet_damage = set.base_bullet_damage + self.bullet_damage_level * set.bullet_damage_increment
            self.bullet_size = set.base_bullet_size + self.bullet_size_level * set.bullet_size_increment
            self.bullet_speed = set.base_bullet_speed + self.bullet_speed_level * set.bullet_speed_increment
            self.max_health = set.max_health
            self.player_health = self.max_health
            # 旧存档兼容
            if not hasattr(self, 'shoot_volume'):
                self.shoot_volume = set.shoot_volume
            if not hasattr(self, 'shoot_frequency'):
                self.shoot_frequency = set.shoot_sound_frequency
            return True
        except Exception as e:
            print(f"加载存档出错: {e}")
            return False

    def delete_save(self):
        if os.path.exists(set.save_file):
            os.remove(set.save_file)
        self.reset()
        self.save()

# 全局单例
game_state = GameState()