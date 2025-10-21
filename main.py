### IMPORTS ###
from random import randint, choice
from typing import Literal, Generator, Final
from time import sleep
from enum import StrEnum

### CONSTANTS ###
MAX_PLAYER_HEALTH: Final[int] = 200

### ENUMS ###
class Action(StrEnum):
    Attack = "Attack"
    RestoreHealth = "Restore health"
    Bank = "Bank roll"

### TYPES ###
type Heads = tuple[Literal["Heads"], Literal[True]]
type Tails = tuple[Literal["Tails"], Literal[False]]
type HeadsOrTails = Heads | Tails
type Rolls = tuple[int, ...]

### CLASSES ###
class Player:
    def __init__(self, name: str):
        self.name = name
        self.score = 0 # used for stats after the game
        self.health = MAX_PLAYER_HEALTH
        self.upgrade = 1
        self.banked = 0

class Die:
    def __init__(self, num_sides: int):
        self.num_sides = num_sides
    def roll(self) -> int:
        return randint(1, self.num_sides)

class Dice:
    def __init__(self, sides: tuple[int, ...] | list[int] | range):
        self.dice = tuple(Die(s) for s in sides)
    def roll(self) -> Rolls:
        return tuple(d.roll() for d in self.dice)

### EXCEPTIONS ###
class NumOutOfRange(Exception):
    def __init__(self, num: int, min_n: int, max_n: int):
        self.min_n = min_n
        self.max_n = max_n
        message = f"Number out of range, must be between {min_n} and {max_n}."
        super().__init__(message)
    def __str__(self):
        return f"Number out of range, must be between {self.min_n} and {self.max_n}."
        

### FUNCTIONS ###
def int_input(prompt: str = "Enter an integer: ", *, err_msg: str = "Invalid input.", min_n=None, max_n=None) -> int:
    while True:
        raw_input = input(prompt)
        try:
            result = int(raw_input)
            if (min_n and result < min_n) or (max_n and result > max_n):
                raise NumOutOfRange(result, min_n, max_n)
            return result
        except ValueError:
            print(err_msg)
        except NumOutOfRange as e:
            print(e)

def is_name_valid(name: str, names: list[str]) -> tuple[bool, str]:
    if name in names:
        return False, f"Name '{name}' is already in use."
    if len(name) < 3:
        return False, f"Name must be at least 3 characters long."
    return True, ""

def turn_generator(players: list[Player]) -> Generator[Player, None, None]:
    while (remaning := [p for p in players if p.health > 0]):
        for player in remaning:
            yield player

def get_players():
    names: list[str] = []
    while True:
        print("Add players below and press enter when you are ready")
        if len(names) > 0:
            print("Players: " + ", ".join(names))
        name = input("Add player: ").strip()
        if not name:
            if len(names) > 1:
                break
            else:
                print("At least 2 players required to start.")
                continue
        is_valid, msg = is_name_valid(name, names)
        if is_valid:
            names.append(name)
        else:
            print(msg)
    return [Player(n) for n in names]

def coin_flip() -> HeadsOrTails:
    return choice([("Heads", True), ("Tails", False)])

def roll_dice(player: Player, dice: Dice) -> Rolls:
    print("Rolling...")
    sleep(1)
    rolls = dice.roll()
    if len(rolls) > 1:
        print(player.name + " rolled " + ", ".join(list(map(str, rolls))) + " (+" + str(sum(rolls)) + " total)")
    else:
        print(player.name + " rolled " + ", ".join(list(map(str, rolls))))
    return rolls

def choose_action(player, score) -> Action:
    actions: list[Action] = [
        Action.Attack,
        Action.Bank
    ]
    if score * player.upgrade > (MAX_PLAYER_HEALTH - player.health) and player.health < MAX_PLAYER_HEALTH:
        actions.append(Action.RestoreHealth)
    print("Choose an option:")
    for i,action in enumerate(actions, 1):
        print(f"[{i}]: {action.value}")
    chosen_index = int_input("Choice: ", min_n=1, max_n=len(actions)) - 1
    chosen_action = actions[chosen_index]
    return chosen_action

def main() -> None:
    players: list[Player] = get_players()
    player_turns: Generator[Player, None, None] = turn_generator(players)

    dice = Dice([6])
    triple_dice = Dice([6, 6, 6])

    def player_turn(player) -> None:
        roll_score: int = 0
        input("Press enter to roll the dice")
        rolls: Rolls = roll_dice(player, dice)
        roll_score += sum(rolls)
        while all([roll == 1 for roll in rolls]):
            print("BONUS")
            input("Press enter to roll the dice again")
            rolls: Rolls = roll_dice(player, triple_dice)
            roll_score += sum(rolls)
        for _ in range(3):
            if input("Double or nothing? (y/n): ").lower().startswith("y"):
                print("Heads = double")
                print("Flipping coin...")
                sleep(1)
                label, value = coin_flip()
                print(label + "!")
                if value:
                    roll_score *= 2
                    print("Your roll is now " + str(roll_score))
                else:
                    roll_score = 0
                    print("Was it worth it?")
                    break
                
            else: break

        if roll_score < 1:
            return

        chosen_action: Action = choose_action(player, roll_score)

        match chosen_action:
            case Action.Attack:
                damage = roll_score * player.upgrade
                current_player_index = players.index(player)
                next_player = players[(current_player_index+1)%len(players)]
                next_player.health -= damage
                print(f"{next_player.name} took {damage} damage.")
                
            case Action.RestoreHealth:
                player.health = MAX_PLAYER_HEALTH

            case Action.Bank:
                player.banked = roll_score
                roll_score = 0
                print(f"Banked: {player.banked}")
        
        #print(player.name + " scored " + str(score))
        player.score += roll_score
        
    
    while True:
        try:
            next_player: Player = next(player_turns)
        except StopIteration:
            break
        else:
            print("  ".join([player.name + ": " + str(player.health) + " HP" for player in players]))
            print("Next player: " + next_player.name)
            sleep(1)
            player_turn(next_player)

            
    print("Game ended")

### MAIN ###
if __name__ == "__main__":
    main()
