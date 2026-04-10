from world import World
from agents import HumanMinerAgent, SmartMinerAgent, MonsterAgent
from ui import draw_world


def choose_mode():
    print("Choose miner mode:")
    print("1 - Human")
    print("2 - Smart AI")
    choice = input("Your choice: ").strip()

    if choice == "2":
        return SmartMinerAgent()
    return HumanMinerAgent()


def main():
    world = World()
    miner = choose_mode()
    monster = MonsterAgent()

    while not world.game_over:
        draw_world(world)

        if isinstance(miner, HumanMinerAgent):
            action = miner.choose_action()
        else:
            action = miner.choose_action(world)
            print(f"AI chose: {action}")

        world.move_miner(action)

        if world.game_over:
            break

        next_pos = monster.choose_next_position(world)
        world.move_monster(next_pos)

    draw_world(world)

    if world.win:
        print("Miner wins!")
    else:
        print("Monster wins!")


if __name__ == "__main__":
    main()