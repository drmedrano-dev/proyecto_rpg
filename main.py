"""Game entry point: state machine and module orchestration."""

import pygame

from config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    BG_COLOR,
    ENEMY_PANEL_POS,
    PLAYER_PANEL_POS,
    DEFAULT_PLAYER_NAME,
    DEFAULT_PLAYER_LEVEL,
    DEFAULT_PLAYER_MAX_HP,
    DEFAULT_PLAYER_ATTACK,
    DEFAULT_PLAYER_DEFENSE,
    STARTER_POTION_NAME,
    STARTER_POTION_HEAL,
    STARTER_POTION_QUANTITY,
    MENU_NEW_GAME,
    MENU_CONTINUE,
    MENU_QUIT,
    COMBAT_ATTACK,
    COMBAT_ITEM,
    COMBAT_BACK,
)
from src.combat import Combat
from src.database import Database
from src.entities import Player
from src.exploration import WorldMap
from src.inventory import Inventory, Item
from src.ui import UIRenderer

WINDOW_TITLE = "Turn-Based RPG - Team Project"
STATE_MENU = "MENU"
STATE_EXPLORATION = "EXPLORATION"
STATE_COMBAT = "COMBAT"

MENU_TITLE_POS = (SCREEN_WIDTH // 2 - 120, 120)
MENU_HINT_POS = (SCREEN_WIDTH // 2 - 160, 160)


class Game:
    """Owns shared runtime instances and routes MENU / EXPLORATION / COMBAT."""

    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()

        self.db = Database()
        self.ui = UIRenderer()
        self.inventory = Inventory()
        self.player: Player | None = None
        self.world_map: WorldMap | None = None
        self.combat: Combat | None = None

        self.game_state = STATE_MENU
        self.running = True
        self.has_save = self.db.load_player() is not None

        self.menu_options: list[str] = []
        self.menu_index = 0
        self._refresh_menu_options()

        self.combat_view = "actions"
        self.combat_index = 0
        self.xp_awarded = False
        self.awaiting_battle_end = False

    def run(self) -> None:
        try:
            while self.running:
                events = pygame.event.get()
                for event in events:
                    if event.type == pygame.QUIT:
                        self._quit_game()

                if not self.running:
                    break

                if self.game_state == STATE_MENU:
                    self.handle_menu_events(events)
                    self.render_menu()
                elif self.game_state == STATE_EXPLORATION:
                    self.handle_exploration_events(events)
                    self.update_exploration()
                    self.render_exploration()
                elif self.game_state == STATE_COMBAT:
                    self.handle_combat_events(events)
                    if self.game_state == STATE_COMBAT and self.combat is not None:
                        self.update_combat()
                        self.render_combat()

                pygame.display.flip()
                self.clock.tick(FPS)
        finally:
            self.db.close()
            pygame.quit()

    # ------------------------------------------------------------------ menu
    def _refresh_menu_options(self) -> None:
        options = [MENU_NEW_GAME]
        if self.has_save:
            options.append(MENU_CONTINUE)
        options.append(MENU_QUIT)
        self.menu_options = options
        if self.menu_index >= len(self.menu_options):
            self.menu_index = 0

    def handle_menu_events(self, events) -> None:
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key in (pygame.K_UP, pygame.K_w):
                self.menu_index = (self.menu_index - 1) % len(self.menu_options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.menu_index = (self.menu_index + 1) % len(self.menu_options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                self._select_menu_option()

    def _select_menu_option(self) -> None:
        choice = self.menu_options[self.menu_index]
        if choice == MENU_NEW_GAME:
            self._start_new_game()
        elif choice == MENU_CONTINUE:
            self._continue_game()
        elif choice == MENU_QUIT:
            self._quit_game()

    def _create_starter_inventory(self) -> None:
        self.inventory = Inventory()
        potion = Item(STARTER_POTION_NAME, "heal", STARTER_POTION_HEAL)
        self.inventory.add_item(potion, STARTER_POTION_QUANTITY)

    def _start_new_game(self) -> None:
        self.player = Player(
            DEFAULT_PLAYER_NAME,
            DEFAULT_PLAYER_LEVEL,
            DEFAULT_PLAYER_MAX_HP,
            DEFAULT_PLAYER_ATTACK,
            DEFAULT_PLAYER_DEFENSE,
        )
        self._create_starter_inventory()
        self.world_map = WorldMap(player=self.player)
        self.combat = None
        self.game_state = STATE_EXPLORATION

    def _continue_game(self) -> None:
        loaded = self.db.load_player()
        if loaded is None:
            self.has_save = False
            self._refresh_menu_options()
            return
        if loaded.hp <= 0:
            loaded.heal(loaded.max_hp)
        self.player = loaded
        self._create_starter_inventory()
        self.world_map = WorldMap(player=self.player)
        self.combat = None
        self.game_state = STATE_EXPLORATION

    def render_menu(self) -> None:
        self.screen.fill(BG_COLOR)
        self.ui.draw_text(self.screen, WINDOW_TITLE, MENU_TITLE_POS)
        self.ui.draw_text(
            self.screen,
            "Up/Down select, Enter confirm",
            MENU_HINT_POS,
            font=self.ui.small_font,
        )
        self.ui.draw_battle_menu(self.screen, self.menu_options, self.menu_index)

    # ----------------------------------------------------------- exploration
    def handle_exploration_events(self, events) -> None:
        assert self.world_map is not None
        self.world_map.handle_events(events)

    def update_exploration(self) -> None:
        assert self.world_map is not None
        assert self.player is not None
        self.world_map.update()
        if self.world_map.consume_encounter():
            self._begin_combat()

    def _begin_combat(self) -> None:
        enemy = self.db.random_enemy()
        if enemy is None:
            if self.world_map is not None:
                self.world_map.status_message = "No enemies available"
            return
        assert self.player is not None
        self.combat = Combat(self.player, enemy, self.inventory)
        self.combat_view = "actions"
        self.combat_index = 0
        self.xp_awarded = False
        self.awaiting_battle_end = False
        self.game_state = STATE_COMBAT

    def render_exploration(self) -> None:
        assert self.world_map is not None
        self.world_map.render(self.screen)

    # ---------------------------------------------------------------- combat
    def _action_options(self) -> list[str]:
        return [COMBAT_ATTACK, COMBAT_ITEM]

    def _item_options(self) -> list[str]:
        names = list(self.inventory.items.keys())
        return names + [COMBAT_BACK]

    def _current_combat_options(self) -> list[str]:
        if self.combat_view == "items":
            return self._item_options()
        return self._action_options()

    def handle_combat_events(self, events) -> None:
        if self.combat is None:
            return

        for event in events:
            if self.combat is None:
                break

            if event.type != pygame.KEYDOWN:
                continue

            if self.awaiting_battle_end or self.combat.battle_over:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                    self._finish_combat()
                continue

            if not self.combat.player_turn:
                continue

            options = self._current_combat_options()
            if not options:
                continue

            if event.key in (pygame.K_UP, pygame.K_w):
                self.combat_index = (self.combat_index - 1) % len(options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.combat_index = (self.combat_index + 1) % len(options)
            elif event.key == pygame.K_ESCAPE and self.combat_view == "items":
                self.combat_view = "actions"
                self.combat_index = 0
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                self._confirm_combat_option(options[self.combat_index])

    def _confirm_combat_option(self, choice: str) -> None:
        assert self.combat is not None
        if self.combat.battle_over or not self.combat.player_turn:
            return

        if self.combat_view == "actions":
            if choice == COMBAT_ATTACK:
                self.combat.player_attack()
                self._after_player_action()
            elif choice == COMBAT_ITEM:
                self.combat_view = "items"
                self.combat_index = 0
            return

        if choice == COMBAT_BACK:
            self.combat_view = "actions"
            self.combat_index = 0
            return

        used = self.combat.use_item(choice)
        if used:
            self.combat_view = "actions"
            self.combat_index = 0
            self._after_player_action()

    def _after_player_action(self) -> None:
        assert self.combat is not None
        if self.combat.battle_over:
            self._on_battle_over()
            return
        if not self.combat.player_turn:
            self.combat.enemy_turn()
            if self.combat.battle_over:
                self._on_battle_over()

    def _on_battle_over(self) -> None:
        assert self.combat is not None
        assert self.player is not None
        if self.awaiting_battle_end:
            return
        self.awaiting_battle_end = True
        if self.combat.winner == self.player.name and not self.xp_awarded:
            leveled_up = self.player.gain_xp(self.combat.enemy.xp_reward)
            self.xp_awarded = True
            if leveled_up:
                self.combat.message += f" {self.player.name} leveled up!"
            self.db.save_player(self.player)
            self.has_save = True
        self.combat.message += " Press Enter to continue."

    def _finish_combat(self) -> None:
        assert self.combat is not None
        assert self.player is not None
        player_won = self.combat.winner == self.player.name
        if not player_won:
            self.player.heal(self.player.max_hp)
            if self.world_map is not None:
                self.world_map.status_message = "You were defeated. HP restored."
        self.combat = None
        self.xp_awarded = False
        self.awaiting_battle_end = False
        self.combat_view = "actions"
        self.combat_index = 0
        self.game_state = STATE_EXPLORATION

    def update_combat(self) -> None:
        if self.combat is None:
            return
        if self.combat.battle_over and not self.awaiting_battle_end:
            self._on_battle_over()

    def render_combat(self) -> None:
        assert self.combat is not None
        self.screen.fill(BG_COLOR)
        self.ui.draw_creature_panel(self.screen, ENEMY_PANEL_POS, self.combat.enemy)
        self.ui.draw_creature_panel(self.screen, PLAYER_PANEL_POS, self.combat.player)
        self.ui.draw_dialogue_box(self.screen, self.combat.message)
        if not self.awaiting_battle_end and not self.combat.battle_over:
            options = self._current_combat_options()
            index = self.combat_index if options else 0
            if options:
                index = min(index, len(options) - 1)
            self.ui.draw_battle_menu(self.screen, options, index)

    # ------------------------------------------------------------------ quit
    def _quit_game(self) -> None:
        if self.player is not None and self.player.is_alive():
            self.db.save_player(self.player)
            self.has_save = True
        self.running = False


def run_game() -> None:
    Game().run()


if __name__ == "__main__":
    run_game()
