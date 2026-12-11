
from src.entities import Player, Enemy
from src.inventory import Inventory


class Combat:
    def __init__(self, player: Player, enemy: Enemy, inventory: Inventory | None = None):
        self.player = player
        self.enemy = enemy
        self.inventory = inventory

        self.player_turn = True
        self.battle_over = False
        self.winner = None
        # UI utiliza este atributo para mostrar los mensajes del combate.
        self.message = "¡El combate ha comenzado!"

    def player_attack(self):
        if self.battle_over or not self.player_turn:
            return

        damage = self.player.attack_target(self.enemy)

        self.message = (
            f"{self.player.name} atacó a {self.enemy.name} "
            f"y causó {damage} puntos de daño."
        )

        if not self.enemy.is_alive():
            self.battle_over = True
            self.winner = self.player.name
            self.message += f" ¡{self.player.name} ha ganado!"
        else:
            self.player_turn = False

    def enemy_turn(self):
        if self.battle_over or self.player_turn:
            return

        damage = self.enemy.attack_target(self.player)

        self.message = (
            f"{self.enemy.name} atacó a {self.player.name} "
            f"y causó {damage} puntos de daño."
        )

        if not self.player.is_alive():
            self.battle_over = True
            self.winner = self.enemy.name
            self.message += f" ¡{self.enemy.name} ha ganado!"
        else:
            self.player_turn = True

    def use_item(self, item_name):
        if self.battle_over or not self.player_turn:
            return False

        if self.inventory is None:
            self.message = "No tienes un inventario disponible."
            return False

        used = self.inventory.use_item(item_name, self.player)

        if used:
            self.message = f"{self.player.name} utilizó {item_name}."
            self.player_turn = False
            return True

        self.message = "No se pudo utilizar ese objeto."
        return False


    def check_battle_status(self):
        """
        Comprueba si el jugador o el enemigo han sido derrotados.
        Debe invocarse después de efectos externos que puedan
        modificar la vida de alguno de los participantes.
        """
        if not self.player.is_alive():
            self.battle_over = True
            self.winner = self.enemy.name
            self.message = f"{self.enemy.name} ha ganado."

        elif not self.enemy.is_alive():
            self.battle_over = True
            self.winner = self.player.name
            self.message = f"{self.player.name} ha ganado."

        return self.battle_over