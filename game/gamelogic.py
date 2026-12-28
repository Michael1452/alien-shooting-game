# gamelogic.py
import pygame
import random
from settings import Settings
from units import Alien
from game_state import game_state

set = Settings()

def update_game(game):
    if game.state != "PLAYING":
        return

    # ----- 波次生成 -----
    if game.current_wave < len(game.spawn_queue):
        game.wave_timer += 1
        if game.wave_timer >= game.wave_delay:
            game.wave_timer = 0
            wave = game.spawn_queue[game.current_wave]
            for x, y, health, speed, is_elite in wave:
                enemy = Alien(x, y, health, speed, is_elite)
                game.enemies.add(enemy)
                game.all_sprites.add(enemy)
            game.current_wave += 1

    # ----- 自动射击 -----
    if game.player:
        game.main_weapon_timer += 1
        if game.main_weapon_timer >= game.player.attack_speed:
            game.main_weapon_timer = 0
            bullet = game.player.shoot()
            if bullet:
                game.player_bullets.add(bullet)
                game.all_sprites.add(bullet)
                game.shoot_sound_counter_main += 1
                if game.sound_shoot and game.shoot_sound_counter_main % set.shoot_sound_frequency == 0:
                    game.sound_shoot.play()

        if game_state.rocket_unlocked:
            rocket = game.player.shoot_rocket(game.enemies)
            if rocket:
                game.rockets.add(rocket)
                game.all_sprites.add(rocket)

        if game_state.side_guns_unlocked:
            side_bullets = game.player.shoot_side_guns()
            if side_bullets:
                for bullet in side_bullets:
                    game.player_bullets.add(bullet)
                    game.all_sprites.add(bullet)
                game.shoot_sound_counter_side += 1
                if game.sound_shoot and game.shoot_sound_counter_side % set.shoot_sound_frequency == 0:
                    game.sound_shoot.play()

    game.all_sprites.update()
    game.rockets.update()

    # ----- 碰撞检测 -----
    hits = pygame.sprite.groupcollide(game.player_bullets, game.enemies, True, False)
    for bullet, enemies_hit in hits.items():
        for enemy in enemies_hit:
            enemy.health -= bullet.damage
            if enemy.health <= 0:
                enemy.kill()
                game.enemies_killed += 1
                game_state.score += set.score_per_enemy
                game_state.add_coins(1 if not enemy.is_elite else 5)
                game_state.save()

    rocket_hits = pygame.sprite.groupcollide(game.rockets, game.enemies, True, False)
    for rocket, enemies_hit in rocket_hits.items():
        for enemy in enemies_hit:
            enemy.health -= rocket.damage
            if enemy.health <= 0:
                enemy.kill()
                game.enemies_killed += 1
                game_state.score += set.score_per_enemy
                game_state.add_coins(1 if not enemy.is_elite else 5)
                game_state.save()

    # ----- 玩家碰撞 -----
    if game.player and game.player.invincible == 0:
        hits = pygame.sprite.spritecollide(game.player, game.enemies, True)
        if hits:
            shield_level = game_state.shield_level if game_state.shield_unlocked else 0
            avoid_chance = shield_level * set.shield_avoid_chance_per_level
            if random.random() < avoid_chance:
                game.player.invincible = 30
            else:
                if game.sound_explosion:
                    game.sound_explosion.play()
                if game_state.take_damage(set.enemy_collision_damage):
                    print("💀 生命归零，重新开始本关")
                    game.load_level()
                    if game.player is None:
                        game.create_player()
                    else:
                        game.player.rect.midbottom = (set.screen_width//2, set.screen_height - 50)
                        game.player.invincible = 60
                        game.player.apply_upgrades()
                    game.main_weapon_timer = 0
                    return
                else:
                    game.player.invincible = 30

    # ----- 过关 -----
    if (len(game.enemies) == 0 and game.current_wave >= len(game.spawn_queue) and
        game.enemies_killed > 0 and not game.level_clear):
        game.level_clear = True
        level_score = game.enemies_killed * set.score_per_enemy
        if game_state.is_full_health():
            level_score += set.full_health_bonus
        game_state.add_level_score(game.level, level_score)
        game_state.save()
        game.state = "UPGRADE"
        game.play_music("UPGRADE")