from config import HP_BAR_WIDTH


def fill_width(hp, max_hp):
    ratio = hp / max_hp
    return int(HP_BAR_WIDTH * ratio)

if __name__ == "__main__":
    print(fill_width(30, 60))
    print(fill_width(15, 60))
    print(fill_width(10, 40))
    