# settings.py
class Settings:
    def __init__(self):
        # ---------- 屏幕 & 基础 ----------
        self.screen_width = 1800
        self.screen_height = 1200
        self.fps = 100
        self.save_file = "progress.txt"

        # ---------- 颜色 ----------
        self.bg_color = (10, 10, 30)
        self.white = (255, 255, 255)
        self.black = (0, 0, 0)
        self.red = (200, 50, 50)
        self.green = (50, 200, 50)
        self.blue = (50, 150, 255)
        self.yellow = (255, 255, 100)
        self.gold = (255, 215, 0)
        self.purple = (180, 50, 200)

        # ---------- 玩家 ----------
        self.base_speed = 7
        self.base_attack_speed = 10
        self.base_bullet_damage = 25
        self.base_bullet_size = 5
        self.base_bullet_speed = 10
        self.max_health = 100
        self.enemy_collision_damage = 10

        # ---------- 升级系统 ----------
        self.upgrade_cost_base = 5
        self.upgrade_cost_increment = 5
        self.speed_increment = 2
        self.attack_speed_decrement = 1
        self.bullet_damage_increment = 10
        self.bullet_size_increment = 2
        self.bullet_speed_increment = 2

        # ---------- 装备 ----------
        self.equip_unlock_cost = 50
        self.equip_upgrade_cost_base = 20
        self.equip_upgrade_cost_increment = 10

        self.rocket_base_damage = 30
        self.rocket_damage_increment = 5
        self.rocket_speed = 8
        self.rocket_interval = 120

        self.side_guns_base_damage = 50
        self.side_guns_damage_increment = 10
        self.side_guns_speed = 12
        self.side_guns_interval = 60
        self.side_guns_interval_decrement = 5

        self.shield_avoid_chance_per_level = 0.1

        self.bomb_unlock_cost = 80
        self.bomb_base_damage = 200
        self.bomb_damage_increment = 50
        self.bomb_use_cost = 20
        self.bomb_upgrade_cost_base = 30
        self.bomb_upgrade_cost_inc = 15

        # ---------- 关卡 ----------
        self.coins_base = 5
        self.coins_per_level = 2
        self.score_per_enemy = 10
        self.full_health_bonus = 10
        self.score_requirement_coefficient = 10

        # ---------- 波次系统 ----------
        self.waves_per_level_base = 3
        self.waves_per_level_increment = 1
        self.wave_delay_frames = 90
        self.total_health_base = 120
        self.total_health_increment = 60

        # ---------- 敌人生成 ----------
        self.margin = 30
        self.enemy_base_speed = 1.0
        self.enemy_speed_increment = 0.12
        self.enemy_max_speed = 4.0
        self.enemy_elite_chance_base = 0.1
        self.enemy_elite_chance_increment = 0.015
        self.enemy_elite_health_multiplier = 2.5
        self.enemy_elite_speed_multiplier = 0.8

        # ---------- 音乐 ----------
        self.music_files = {
            "SPLASH": "mainscreen1.mp3",
            "MENU": "mainscreen1.mp3",
            "PLAYING": "conquest1.mp3",
            "UPGRADE": "conquest1.mp3",
            "LAB": "lab.mp3",
            "GAMEOVER": "gameover.mp3",
            "LEVEL_SELECT": "mainscreen1.mp3",
        }

        # ---------- 图片资源 ----------
        self.background_image = "background.png"
        self.menu_background = "menu_background.png"
        self.ship_images = {
            "none": "spaceship_default_noequip.png",
            "rocket": "spaceship_default_withrocket.png",
            "sidegun": "spaceship_default_withsidegun.png",
            "both": "spaceship_default_withrocketandsidegun.png"
        }

        # ---------- 音效 ----------
        self.sound_explosion = "explosion1.mp3"
        self.sound_shoot = "shooting.mp3"
        self.shoot_sound_frequency = 3
        self.shoot_volume = 0.3

        # ---------- 菜单动画参数 ----------
        self.menu_scale_start = 1.0          # 起始缩放
        self.menu_scale_end = 2.0            # 结束缩放（放大倍数）
        self.menu_alpha_start = 255          # 起始透明度（完全可见）
        self.menu_alpha_end = 0              # 结束透明度（完全透明）
        self.menu_animation_duration = 1.0   # 动画持续时间（秒）
        self.menu_particle_count = 150
        self.menu_particle_speed = 3
        self.menu_rotate_speed = 0.05        # 旋转速度（度/帧）