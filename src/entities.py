from config import MIN_DAMAGE


class Creature:
    """Base data model for any living entity in the game (player or enemy)."""

    DEFAULT_SPEED = 10

    def __init__(self, name: str, level: int, max_hp: int, attack: int, defense: int,
                 sprite=None, speed: int = DEFAULT_SPEED) -> None:
        """Create a creature.

        Args:
            name: Display name of the creature.
            level: Current level of the creature.
            max_hp: Maximum hit points. Current hp starts at this value.
            attack: Attack stat used to compute damage dealt.
            defense: Defense stat used to reduce damage received.
            sprite: Optional pre-loaded image. Drawing is handled by ui.py.
            speed: Determines turn order in combat (higher acts first).
        
        Raises: 
          ValueError: if level < 1, max_hp <= 0, attack < 0 or defense < 0.
        """
        if level < 1:
            raise ValueError("level must be at least 1")
        if max_hp <= 0:
            raise ValueError("max_hp must be a positive")
        if attack < 0:
            raise ValueError("attack must be a non-negative")
        if defense < 0:
            raise ValueError("defense must be a non-negative")
        self.name = name
        self.level = level
        self.max_hp = max_hp
        self.hp = max_hp
        self.attack = attack
        self.defense = defense
        self.sprite = sprite
        self.speed = speed
        self.status_effects: list[str] = []

    def take_damage(self, amount: int) -> None:
        """Reduce hp by amount, never going below 0.

        Raises:
            ValueError: If amount is negative.
        """
        if amount < 0:
            raise ValueError("amount must be non-negative")
        self.hp = max(0, self.hp - amount)

    def heal(self, amount: int) -> None:
        """Increase hp by amount, never going above max_hp.
        
        Raises:
           ValueError: if amount is negative.
        """
        if amount < 0:
            raise ValueError("amount must be non-negative")
        self.hp = min(self.max_hp, self.hp + amount)

    def attack_target(self, target: "Creature") -> int:
        """Attack another creature and return the damage dealt.

        Damage is attack minus the target's defense, with a floor of MIN_DAMAGE.
        """
        damage = max(MIN_DAMAGE, self.attack - target.defense)
        target.take_damage(damage)
        return damage

    def is_alive(self) -> bool:
        """Return True if the creature still has hp left."""
        return self.hp > 0

    def has_status(self, effect: str) -> bool:
        """Return True if the given status effect is currently active."""
        return effect in self.status_effects

    def apply_status(self, effect: str) -> None:
        """Add a status effect. Does nothing if it is already active."""
        if effect not in self.status_effects:
            self.status_effects.append(effect)

    def remove_status(self, effect: str) -> None:
        """Remove a status effect. Does nothing if it is not active."""
        if effect in self.status_effects:
            self.status_effects.remove(effect)


class Player(Creature):
    """A creature controlled by the player, with experience and levels."""

    XP_PER_LEVEL = 100
    HP_PER_LEVEL = 10
    ATTACK_PER_LEVEL = 2
    DEFENSE_PER_LEVEL = 1

    def __init__(self, name: str, level: int, max_hp: int, attack: int, defense: int,
                 sprite=None, speed: int = Creature.DEFAULT_SPEED) -> None:
        """Create a player with zero experience. Arguments match Creature."""
        super().__init__(name, level, max_hp, attack, defense, sprite, speed)
        self.xp = 0

    def xp_to_next_level(self) -> int:
        """Return the total xp required to reach the next level."""
        return self.level * self.XP_PER_LEVEL

    def gain_xp(self, amount: int) -> bool:
        """Add experience and level up as many times as needed.

        Raises:
            ValueError: If amount is negative.

        Returns:
            True if the player leveled up at least once, False otherwise.
        """
        if amount < 0:
            raise ValueError("amount must be non-negative")
        self.xp += amount
        leveled_up = False
        while self.xp >= self.xp_to_next_level():
            self.xp -= self.xp_to_next_level()
            self.level_up()
            leveled_up = True
        return leveled_up

    def level_up(self) -> None:
        """Increase level and raise stats.

        Max hp and current hp both grow by HP_PER_LEVEL, so the player
        is not fully healed on level up.
        """
        self.level += 1
        self.max_hp += self.HP_PER_LEVEL
        self.hp += self.HP_PER_LEVEL
        self.attack += self.ATTACK_PER_LEVEL
        self.defense += self.DEFENSE_PER_LEVEL


class Enemy(Creature):
    """A hostile creature that grants experience when defeated."""

    DEFAULT_XP_REWARD = 20

    def __init__(self, name: str, level: int, max_hp: int, attack: int, defense: int,
                 sprite=None, xp_reward: int = DEFAULT_XP_REWARD,
                 speed: int = Creature.DEFAULT_SPEED) -> None:
        """Create an enemy.

        Args:
            xp_reward: Experience granted to the player when defeated.
            Other arguments match Creature.

        Raises:
            ValueError: If xp_reward is negative.
        """
        if xp_reward < 0:
            raise ValueError("xp_reward must be non-negative")
        super().__init__(name, level, max_hp, attack, defense, sprite, speed)
        self.xp_reward = xp_reward