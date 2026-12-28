# level_generator.py
import random
from settings import Settings

set = Settings()

def generate_waves(level):
    total_health = set.total_health_base + (level - 1) * set.total_health_increment
    num_waves = set.waves_per_level_base + (level - 1) * set.waves_per_level_increment

    ratios = [random.uniform(0.5, 1.5) for _ in range(num_waves)]
    total_ratio = sum(ratios)
    wave_healths = [int(total_health * (r / total_ratio)) for r in ratios]
    while sum(wave_healths) < total_health:
        wave_healths[random.randint(0, num_waves-1)] += 1
    while sum(wave_healths) > total_health:
        wave_healths[random.randint(0, num_waves-1)] -= 1

    base_speed = set.enemy_base_speed + min((level - 1) * set.enemy_speed_increment, set.enemy_max_speed - set.enemy_base_speed)
    elite_chance = min(set.enemy_elite_chance_base + (level - 1) * set.enemy_elite_chance_increment, 0.3)

    waves = []
    for wave_hp in wave_healths:
        enemies = []
        has_elite = random.random() < elite_chance
        current_hp = 0
        while current_hp < wave_hp:
            base_enemy_health = 15 + level * 2
            health = int(base_enemy_health * (1 + random.uniform(-0.2, 0.2)))
            health = max(8, health)
            if current_hp + health > wave_hp:
                health = wave_hp - current_hp
                if health < 5:
                    break
            x = random.randint(set.margin, set.screen_width - set.margin)
            y = random.randint(-100, -40)
            speed = base_speed * (1 + random.uniform(-0.1, 0.1))
            speed = max(0.5, speed)
            is_elite = False
            if has_elite and len(enemies) == 0 and current_hp == 0:
                is_elite = True
                health = int(health * set.enemy_elite_health_multiplier)
                speed = max(0.8, speed * set.enemy_elite_speed_multiplier)
                has_elite = False
                if health > wave_hp:
                    health = wave_hp
                    if health < 5:
                        health = 20
            enemies.append((x, y, health, speed, is_elite))
            current_hp += health
        waves.append(enemies)

    return waves