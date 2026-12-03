from config import MIN_DAMAGE

class Creature:
    DEFAULT_SPEED = 10
    
    def __init__(self, name: str, level: int, max_hp: int, attack: int, defense: int, sprite=None, speed: int = DEFAULT_SPEED) -> None:
        self.name = name
        self.level = level
        self.max_hp = max_hp
        self.hp = max_hp
        self.attack = attack
        self.speed = speed
        self.defense = defense
        self.sprite = sprite
        self.status_effects: list[str] = []

    def take_damage(self, amount: int) -> None:
        self.hp = max(0, self.hp - amount)

    def heal(self, amount: int) -> None:
        self.hp = min(self.max_hp, self.hp + amount)

    def attack_target(self, target: "Creature") -> int:
        damage = max(MIN_DAMAGE, self.attack - target.defense)
        target.take_damage(damage)
        return damage

    def is_alive(self) -> bool:
        return self.hp > 0
    
    def has_status(self, effect: str) -> bool:
        return effect in self.status_effects
    
    def take_damage(self, amount:int) -> None:
        if amount < 0:
            raise ValueError("amount must be non-negative")
        self.hp = max(0, self.hp - amount)
    
    def apply_status(self, effect: str) -> None:
        if effect not in self.status_effects:
            self.status_effects.append(effect)
            
    def remove_status(self, effect: str) -> None:
        if effect in self.status_effects:
            self.status_effects.remove(effect)

class Player(Creature):
     XP_PER_LEVEL = 100
     HP_PER_LEVEL = 10
     ATTACK_PER_LEVEL = 2
     DEFENSE_PER_LEVEL = 1
     
     def __init__(self, name: str, level: int, max_hp: int, attack: int, defense: int, sprite = None, speed: int = Creature.DEFAULT_SPEED) -> None:
         super().__init__(name, level, max_hp, attack, defense, sprite, speed)
         self.xp = 0
         
     def xp_to_next_level(self) -> int:
         return self.level * self.XP_PER_LEVEL
     
     def gain_xp(self, amount: int) -> bool:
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
         self.level += 1
         self.max_hp += self.HP_PER_LEVEL
         self.hp += self.HP_PER_LEVEL
         self.attack += self.ATTACK_PER_LEVEL
         self.defense += self.DEFENSE_PER_LEVEL
         
class Enemy(Creature):
    
    DEFAULT_XP_REWARD = 20
    
    def __init__(self, name: str, level: int, max_hp: int, attack: int, defense: int, sprite = None, xp_reward: int = DEFAULT_XP_REWARD, speed: int = Creature.DEFAULT_SPEED) -> None:
        super().__init__(name, level, max_hp, attack, defense, sprite, speed)
        self.xp_reward = xp_reward
        if xp_reward < 0:
            raise ValueError("xp_reward must be non-negative")