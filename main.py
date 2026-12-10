import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BG_COLOR
from src.exploration import WorldMap

WINDOW_TITLE = "Turn-Based RPG - Team Project"
STATE_MENU = "MENU"
STATE_EXPLORATION = "EXPLORATION"
STATE_COMBAT = "COMBAT"


def run_game() -> None:
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()

    world_map = WorldMap()

    # Temporary entry state until MENU is implemented
    game_state = STATE_EXPLORATION
    running = True

    while running:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False

        screen.fill(BG_COLOR)

        if game_state == STATE_EXPLORATION:
            world_map.handle_events(events)
            world_map.update()
            world_map.render(screen)

            if world_map.consume_encounter():
                # TODO: instantiate Combat(player, enemy, inventory) and switch to STATE_COMBAT
                pass

        # TODO: uncomment each block as the module gets implemented
        # elif game_state == STATE_MENU:
        #     menu.handle_events(events)
        #     menu.update()
        #     menu.render(screen)
        # elif game_state == STATE_COMBAT:
        #     combat.handle_events(events)
        #     combat.update()
        #     combat.render(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    run_game()