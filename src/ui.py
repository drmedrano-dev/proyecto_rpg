from config import HP_BAR_WIDTH


def fill_width(hp, max_hp):
    if max_hp <= 0:
        return 0
    if hp < 0:
        hp = 0
    if hp > max_hp:
        hp = max_hp
    ratio = hp / max_hp
    return int(HP_BAR_WIDTH * ratio)


if __name__ == "__main__":
    print(fill_width(30, 60))
    print(fill_width(15, 60))
    print(fill_width(10, 40))
    print(fill_width(0, 0))

print(fill_width(80, 60))
print(fill_width(-10, 60))