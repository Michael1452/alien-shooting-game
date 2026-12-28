# upgrade.py
# 这个文件只用于定义升级项名称和对应的操作方法，便于扩展
from game_state import game_state

UPGRADE_ITEMS = [
    {"name": "移动速度", "key": "speed", "method": game_state.upgrade_speed},
    {"name": "攻击速度", "key": "attack_speed", "method": game_state.upgrade_attack_speed},
    {"name": "子弹伤害", "key": "bullet_damage", "method": game_state.upgrade_bullet_damage},
    {"name": "子弹大小", "key": "bullet_size", "method": game_state.upgrade_bullet_size},
    {"name": "子弹速度", "key": "bullet_speed", "method": game_state.upgrade_bullet_speed},
]