# screens.py
import pygame
from settings import Settings
from upgrade import UPGRADE_ITEMS

set = Settings()

def draw_button(screen, text, rect, color, text_color, font, border_radius=5):
    pygame.draw.rect(screen, color, rect, border_radius=border_radius)
    pygame.draw.rect(screen, set.white, rect, 2, border_radius=border_radius)
    text_surf = font.render(text, True, text_color)
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)
    return rect

def draw_splash(screen, font_large, font_medium, font_small):
    overlay = pygame.Surface((set.screen_width, set.screen_height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 128))
    screen.blit(overlay, (0, 0))
    title = font_large.render("🌍 守护绿色星球", True, set.white)
    screen.blit(title, (set.screen_width//2 - title.get_width()//2, 200))
    sub = font_medium.render("本游戏致力于唤起对环境保护的关注", True, set.yellow)
    screen.blit(sub, (set.screen_width//2 - sub.get_width()//2, 320))
    lines = [
        "每一发子弹，都是对污染的反击；",
        "每一次升级，都是为未来投资。",
        "保护环境，从你我开始。"
    ]
    y = 450
    for line in lines:
        text = font_small.render(line, True, set.white)
        screen.blit(text, (set.screen_width//2 - text.get_width()//2, y))
        y += 50
    prompt = font_small.render("按任意键继续...", True, set.green)
    screen.blit(prompt, (set.screen_width//2 - prompt.get_width()//2, 650))

def draw_menu(screen, font_large, font_medium, font_small, has_save, menu_bg_image, angle=0, scale=1.0, alpha=255, particles=None):
    # 绘制背景（缩放旋转 + 透明度控制）
    if menu_bg_image:
        orig_rect = menu_bg_image.get_rect()
        scaled_img = pygame.transform.scale(menu_bg_image,
            (int(orig_rect.width * scale), int(orig_rect.height * scale)))
        rotated_img = pygame.transform.rotate(scaled_img, angle)
        rect = rotated_img.get_rect(center=(set.screen_width//2, set.screen_height//2))
        # 处理透明度
        if alpha < 255:
            temp = rotated_img.copy()
            temp.fill((255, 255, 255, alpha), None, pygame.BLEND_RGBA_MULT)
            screen.blit(temp, rect)
        else:
            screen.blit(rotated_img, rect)
    else:
        screen.fill(set.bg_color)

    # 绘制粒子
    if particles:
        for p in particles:
            ratio = max(0.0, min(1.0, p['life'] / p['max_life']))
            r = int(max(0, min(255, 200 + 55 * ratio)))
            g = int(max(0, min(255, 200 + 55 * ratio)))
            b = 255
            color = (r, g, b)
            pygame.draw.circle(screen, color, (int(p['x']), int(p['y'])), p['size'])

    # 半透明遮罩
    overlay = pygame.Surface((set.screen_width, set.screen_height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 100))
    screen.blit(overlay, (0, 0))

    # 标题
    title = font_large.render("星际猎手 · 无限升级", True, set.white)
    screen.blit(title, (set.screen_width//2 - title.get_width()//2, 150))

    # 按钮
    start_label = "继续游戏" if has_save else "开始新游戏"
    start_rect = pygame.Rect(set.screen_width//2 - 150, 300, 300, 60)
    draw_button(screen, start_label, start_rect, set.green, set.white, font_medium)

    level_rect = pygame.Rect(set.screen_width//2 - 150, 380, 300, 60)
    draw_button(screen, "选择关卡", level_rect, (100, 100, 200), set.white, font_medium)

    lab_rect = pygame.Rect(set.screen_width//2 - 150, 460, 300, 60)
    draw_button(screen, "实验室", lab_rect, set.blue, set.white, font_medium)

    settings_rect = pygame.Rect(set.screen_width//2 - 150, 540, 300, 60)
    draw_button(screen, "设置", settings_rect, set.yellow, set.black, font_medium)

    desc = font_small.render("消灭敌人 → 获得金币 → 升级飞船", True, set.white)
    screen.blit(desc, (set.screen_width//2 - desc.get_width()//2, 650))

    return {
        "start": start_rect,
        "levels": level_rect,
        "lab": lab_rect,
        "settings": settings_rect
    }

# 以下函数（draw_settings, draw_hud, draw_upgrade, draw_game_over, draw_lab, draw_level_select）与之前完全相同，此处省略（请从之前的完整版本中复制）。
# 为完整起见，你应当保留它们。
def draw_settings(screen, font_large, font_medium, font_small, game_state):
    screen.fill(set.bg_color)
    title = font_large.render("设置", True, set.white)
    screen.blit(title, (set.screen_width//2 - title.get_width()//2, 150))

    delete_rect = pygame.Rect(set.screen_width//2 - 150, 300, 300, 60)
    draw_button(screen, "删除所有数据", delete_rect, set.red, set.white, font_medium)

    vol_label = font_small.render("射击音量", True, set.white)
    screen.blit(vol_label, (set.screen_width//2 - 100, 400))
    vol_text = font_small.render(f"{game_state.shoot_volume:.1f}", True, set.yellow)
    screen.blit(vol_text, (set.screen_width//2 + 50, 400))
    vol_minus_rect = pygame.Rect(set.screen_width//2 - 80, 390, 40, 40)
    draw_button(screen, "-", vol_minus_rect, set.blue, set.white, font_small)
    vol_plus_rect = pygame.Rect(set.screen_width//2 + 80, 390, 40, 40)
    draw_button(screen, "+", vol_plus_rect, set.blue, set.white, font_small)

    freq_label = font_small.render("射击频率 (每N次播放)", True, set.white)
    screen.blit(freq_label, (set.screen_width//2 - 120, 470))
    freq_text = font_small.render(f"{game_state.shoot_frequency}", True, set.yellow)
    screen.blit(freq_text, (set.screen_width//2 + 50, 470))
    freq_minus_rect = pygame.Rect(set.screen_width//2 - 80, 460, 40, 40)
    draw_button(screen, "-", freq_minus_rect, set.blue, set.white, font_small)
    freq_plus_rect = pygame.Rect(set.screen_width//2 + 80, 460, 40, 40)
    draw_button(screen, "+", freq_plus_rect, set.blue, set.white, font_small)

    back_rect = pygame.Rect(set.screen_width//2 - 100, 550, 200, 50)
    draw_button(screen, "返回主菜单", back_rect, set.blue, set.white, font_small)

    return {
        "delete": delete_rect,
        "vol_minus": vol_minus_rect,
        "vol_plus": vol_plus_rect,
        "freq_minus": freq_minus_rect,
        "freq_plus": freq_plus_rect,
        "back": back_rect
    }

def draw_hud(screen, font_small, player, level, game_state, enemies):
    health_ratio = game_state.player_health / game_state.max_health
    bar_x = 20
    bar_y = 20
    bar_width = 200
    bar_height = 20
    pygame.draw.rect(screen, set.red, (bar_x, bar_y, bar_width, bar_height))
    if health_ratio > 0.6:
        color = set.green
    elif health_ratio > 0.3:
        color = set.yellow
    else:
        color = set.red
    pygame.draw.rect(screen, color, (bar_x, bar_y, int(bar_width * health_ratio), bar_height))
    pygame.draw.rect(screen, set.white, (bar_x, bar_y, bar_width, bar_height), 2)
    health_text = font_small.render(f"HP: {game_state.player_health}/{game_state.max_health}", True, set.white)
    screen.blit(health_text, (bar_x + bar_width + 10, bar_y - 2))

    level_text = font_small.render(f"第 {level} 关", True, set.white)
    score = font_small.render(f"得分 {game_state.score}", True, set.white)
    coins = font_small.render(f"金币 {game_state.coins}", True, set.gold)
    enemy_count = font_small.render(f"剩余敌人: {len(enemies)}", True, set.red)
    screen.blit(level_text, (set.screen_width//2 - 60, 20))
    screen.blit(score, (set.screen_width - 180, 20))
    screen.blit(coins, (set.screen_width - 180, 60))
    screen.blit(enemy_count, (set.screen_width - 180, 100))

def draw_upgrade(screen, font_large, font_medium, font_small, game_state, current_level):
    overlay = pygame.Surface((set.screen_width, set.screen_height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    title = font_large.render("--- 升级飞船 ---", True, set.white)
    screen.blit(title, (set.screen_width//2 - title.get_width()//2, 80))

    coins_text = font_medium.render(f"金币: {game_state.coins}", True, set.gold)
    screen.blit(coins_text, (set.screen_width//2 - coins_text.get_width()//2, 160))

    buttons = {}
    y_start = 250
    for i, item in enumerate(UPGRADE_ITEMS):
        key = item["key"]
        level_attr = f"{key}_level"
        current_level_attr = getattr(game_state, level_attr)
        cost = game_state.get_upgrade_cost(current_level_attr)
        value_attr = key
        current_value = getattr(game_state, value_attr)

        name_display = f"{i+1}. {item['name']} (Lv.{current_level_attr})"
        if key == "attack_speed":
            value_display = f"冷却: {current_value}帧"
        elif key == "speed":
            value_display = f"速度: {current_value}"
        elif key == "bullet_damage":
            value_display = f"伤害: {current_value}"
        elif key == "bullet_size":
            value_display = f"大小: {current_value}"
        elif key == "bullet_speed":
            value_display = f"速度: {current_value}"

        can_afford = game_state.coins >= cost
        color = set.green if can_afford else set.red
        text_color = set.white

        btn_rect = pygame.Rect(set.screen_width//2 - 250, y_start + i*80, 500, 60)
        pygame.draw.rect(screen, (40, 40, 60), btn_rect, border_radius=8)
        pygame.draw.rect(screen, color, btn_rect, 3, border_radius=8)

        line1 = font_small.render(f"{name_display}  |  {value_display}", True, text_color)
        line2 = font_small.render(f"费用: {cost} 金币", True, color)
        screen.blit(line1, (btn_rect.x + 20, btn_rect.y + 5))
        screen.blit(line2, (btn_rect.x + 20, btn_rect.y + 30))

        buttons[f"upgrade_{i}"] = btn_rect

    next_level = current_level + 1
    required_score = game_state.get_score_requirement(next_level)
    can_advance = game_state.score >= required_score

    if can_advance:
        next_rect = pygame.Rect(set.screen_width//2 - 100, y_start + 5*80 + 30, 200, 50)
        draw_button(screen, "继续下一关", next_rect, set.yellow, set.black, font_small)
        buttons["next_level"] = next_rect
    else:
        next_rect = pygame.Rect(set.screen_width//2 - 100, y_start + 5*80 + 30, 200, 50)
        pygame.draw.rect(screen, (60, 60, 60), next_rect, border_radius=5)
        pygame.draw.rect(screen, set.white, next_rect, 2, border_radius=5)
        txt = font_small.render(f"需 {required_score} 分解锁", True, set.white)
        txt_rect = txt.get_rect(center=next_rect.center)
        screen.blit(txt, txt_rect)

    quit_rect = pygame.Rect(set.screen_width//2 - 100, y_start + 5*80 + 90, 200, 50)
    draw_button(screen, "返回主菜单", quit_rect, set.red, set.white, font_small)
    buttons["quit_to_menu"] = quit_rect

    return buttons

def draw_game_over(screen, font_large, font_medium, font_small, game_state, level):
    screen.fill(set.bg_color)
    over = font_large.render("任务失败", True, set.red)
    score = font_medium.render(f"得分: {game_state.score}", True, set.white)
    level_text = font_medium.render(f"关卡: {level}", True, set.white)
    screen.blit(over, (set.screen_width//2 - over.get_width()//2, 200))
    screen.blit(score, (set.screen_width//2 - score.get_width()//2, 320))
    screen.blit(level_text, (set.screen_width//2 - level_text.get_width()//2, 390))

    retry_rect = pygame.Rect(set.screen_width//2 - 120, 460, 240, 60)
    draw_button(screen, "重试本关", retry_rect, set.green, set.white, font_medium)
    menu_rect = pygame.Rect(set.screen_width//2 - 120, 540, 240, 60)
    draw_button(screen, "返回主菜单", menu_rect, set.blue, set.white, font_medium)

    return {"retry": retry_rect, "main_menu": menu_rect}

def draw_lab(screen, font_large, font_medium, font_small, game_state, player):
    screen.fill(set.bg_color)

    ship_x = 200
    ship_y = set.screen_height // 2
    ship_points = [
        (ship_x, ship_y - 80),
        (ship_x - 50, ship_y + 30),
        (ship_x - 30, ship_y + 30),
        (ship_x - 30, ship_y + 60),
        (ship_x - 10, ship_y + 60),
        (ship_x - 10, ship_y + 30),
        (ship_x + 10, ship_y + 30),
        (ship_x + 10, ship_y + 60),
        (ship_x + 30, ship_y + 60),
        (ship_x + 30, ship_y + 30),
        (ship_x + 50, ship_y + 30),
    ]
    pygame.draw.polygon(screen, set.blue, ship_points)
    pygame.draw.circle(screen, set.white, (ship_x, ship_y - 40), 15)
    pygame.draw.line(screen, set.gold, (ship_x - 50, ship_y + 10), (ship_x - 30, ship_y - 10), 5)
    pygame.draw.line(screen, set.gold, (ship_x + 50, ship_y + 10), (ship_x + 30, ship_y - 10), 5)

    stats = [
        f"速度: {game_state.speed}",
        f"攻击冷却: {game_state.attack_speed}帧",
        f"子弹伤害: {game_state.bullet_damage}",
        f"子弹大小: {game_state.bullet_size}",
        f"子弹速度: {game_state.bullet_speed}"
    ]
    y_stat = 150
    for stat in stats:
        stat_text = font_small.render(stat, True, set.white)
        screen.blit(stat_text, (ship_x + 100, y_stat))
        y_stat += 40

    title = font_large.render("--- 实验室 ---", True, set.white)
    screen.blit(title, (set.screen_width//2 + 100, 50))

    coins_text = font_medium.render(f"金币: {game_state.coins}", True, set.gold)
    screen.blit(coins_text, (set.screen_width//2 + 100, 130))

    buttons = {}
    y = 200
    for i, item in enumerate(UPGRADE_ITEMS):
        key = item["key"]
        level_attr = f"{key}_level"
        current_level = getattr(game_state, level_attr)
        cost = game_state.get_upgrade_cost(current_level)
        can_afford = game_state.coins >= cost
        color = set.green if can_afford else set.red
        label = f"{i+1}. {item['name']} (Lv.{current_level}) 费用:{cost}"
        btn_rect = pygame.Rect(set.screen_width//2 + 50, y, 400, 35)
        draw_button(screen, label, btn_rect, (60,60,80), color, font_small)
        buttons[f"lab_upgrade_{i}"] = btn_rect
        y += 45

    equipments = [
        {"key": "rocket", "label": "火箭（自动追踪）"},
        {"key": "side_guns", "label": "侧炮（高伤害）"},
        {"key": "shield", "label": "护盾（免死）"},
        {"key": "bomb", "label": "巨型炸弹（消耗金币）"},
    ]
    y += 20
    for idx, equip in enumerate(equipments):
        key = equip["key"]
        unlocked = getattr(game_state, f"{key}_unlocked")
        level = getattr(game_state, f"{key}_level")
        status = f"Lv.{level}" if unlocked else "未解锁"
        if key == "bomb":
            if not unlocked:
                cost = set.bomb_unlock_cost
                action = f"解锁费用 {cost}"
            else:
                cost = set.bomb_upgrade_cost_base + level * set.bomb_upgrade_cost_inc
                action = f"升级费用 {cost}"
        else:
            if not unlocked:
                cost = set.equip_unlock_cost
                action = f"解锁费用 {cost}"
            else:
                cost = game_state.get_equip_upgrade_cost(level)
                action = f"升级费用 {cost}"
        can_afford = game_state.coins >= cost
        color = set.green if can_afford else set.red
        label = f"{idx+4}. {equip['label']}  {status}  {action}"
        btn_rect = pygame.Rect(set.screen_width//2 + 50, y, 550, 35)
        draw_button(screen, label, btn_rect, (60,60,80), color, font_small)
        buttons[f"lab_equip_{key}"] = btn_rect
        y += 45

    back_rect = pygame.Rect(set.screen_width//2 + 200, y+30, 200, 50)
    draw_button(screen, "返回主菜单", back_rect, set.blue, set.white, font_small)
    buttons["lab_back"] = back_rect

    return buttons

def draw_level_select(screen, font_medium, font_small, game_state, current_level):
    screen.fill(set.bg_color)
    title = font_medium.render("选择关卡", True, set.white)
    screen.blit(title, (set.screen_width//2 - title.get_width()//2, 100))

    buttons = {}
    unlocked = game_state.unlocked_level
    cols = 8
    rows = (unlocked + cols - 1) // cols
    if rows < 1:
        rows = 1
    cell_w = 120
    cell_h = 80
    spacing_x = 30
    spacing_y = 30
    total_width = cols * (cell_w + spacing_x) - spacing_x
    total_height = rows * (cell_h + spacing_y) - spacing_y
    start_x = (set.screen_width - total_width) // 2
    start_y = (set.screen_height - total_height) // 2 + 50

    for i in range(1, unlocked + 1):
        row = (i-1) // cols
        col = (i-1) % cols
        x = start_x + col * (cell_w + spacing_x)
        y = start_y + row * (cell_h + spacing_y)
        rect = pygame.Rect(x, y, cell_w, cell_h)
        if i == current_level:
            color = set.gold
        else:
            color = set.green
        score_text = ""
        if i in game_state.level_scores:
            score_text = f" {game_state.level_scores[i]}分"
        label = f"第{i}关" + score_text
        draw_button(screen, label, rect, color, set.black, font_small)
        buttons[i] = rect

    back_rect = pygame.Rect(set.screen_width//2 - 100, set.screen_height - 80, 200, 50)
    draw_button(screen, "返回主菜单", back_rect, set.blue, set.white, font_medium)
    buttons["back"] = back_rect

    return buttons