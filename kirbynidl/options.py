from dataclasses import dataclass
from schema import Schema, Optional
from Options import Choice, Range, Toggle, DefaultOnToggle,  OptionSet, PerGameCommonOptions, DeathLink, OptionDict

class NumberStarRod(Range): #Note: the maximum number of pieces allowable is 7 x 7 + 6 = 55. 7 worlds x 7 free slots in W1 with level keys on, plus 6 extra as a remainder
    """Number of Star Rod Pieces in the item pool."""
    display_name = "Number of Star Rod Pieces"
    range_start = 7
    range_end = 55
    default = 7

class ReqNumStarRod(Range):
    """Number of Star Rod Pieces required to beat the game."""
    display_name = "Required Number of Star Rod Pieces"
    range_start = 7
    range_end = 55
    default = 7

class ReqPrcStarRod(Range):
    """Percent of Star Rod Pieces required to beat the game. Set to 0 to use Required Number instead."""
    display_name = "Required Percent of Star Rod Pieces"
    range_start = 0
    range_end = 100
    default = 0

class WarpStationSkips(Toggle):
    """Allows early access to a world from the Warp Star Station if that world's Warp Station Key is collected. 
    Does not affect boss progression. Does not allow backtracking to lower-numbered worlds"""
    display_name = 'Warp Station Skips'

class EnemyAbilityShuffle(Toggle):
    """Randomizes the abilities given by all enemies in the game, including midbosses and midboss/boss projectiles.
    Each ability is guaranteed to appear at least once from a renewable source.
    The Light ability is not randomized. The UFO ability and UFO enemy are not considered in Logic."""
    display_name = 'Ability Shuffle'

class AbilityPlando(OptionDict): #result is a Dictionary accessible as world.options.ability_plando
    """Plando abilities onto specific enemies, ie 'Waddle Dee' : 'Hammer' .
    For a complete list of enemies, check the spoiler log for a game generated with shuffle on.
    Does not work with the Light ability; this ability is locked to its original enemy.
    Some extremely restrictive combinations may throw logic errors"""
    display_name = "Ability Plando"
    schema = Schema({
        Optional(str): str
    })

class LevelShuffle(Toggle):
    "Shuffle the order of levels in the Overworld. Any door can lead to any level in the game!"
    display_name = 'Level Shuffle'

class LevelPlando(OptionDict): #result is a Dictionary accessible as world.options.ability_plando
    """Plando levels onto certain locations in the overworld, ie '1-1' : '7-6' for the Vegetable Valley 1 door to lead to Rainbow Resort 6. 
    Requires level shuffle to be active.
    All levels must appear once as a destination, and each overworld door must have a unique destination.
    Configurations that violate this rule will result in Logic Errors. Any level not specfied will be shuffled via Level Shuffle
    """
    display_name = "Level Plando"
    schema = Schema({
        Optional(str): str
    })

class AdvancedLogic(Toggle):
    """Incorporates various difficult, obscure, or unintuitive tricks into item placement logic. Check game page for more info"""
    display_name = 'Advanced Logic'

class LockLevels(Toggle):
    """Lock individual levels until a key item is obtained. Adds a level key for each of the 39 levels to the item pool.
    You will start with at least one key for one of the levels in World 1, chosen at random.
    With higher number of required Star Rod Pieces, you will start with more keys, up to all 4 World 1 keys at >49 required pieces."""
    display_name = 'Lock Levels'

class LockBonusDoors(DefaultOnToggle): #instead of setting the default of the Toggle option to "true", you must use this alt object to set a toggle option as true by default (ugh)
    """Locks all doors to minigames, arenas, museums and warp star stations in the overworld until a Key Item is collected. Adds bonus door keys to the item pool.
    Warp Star Stations will still be locked behind keys if this options is disabled while Warp Station Skips are enabled"""
    display_name = "Lock Bonus Doors"

class LockCopyAbilities(DefaultOnToggle):
    """Prevents Kirby from using copy abilities until unlocked. Adds copy ability unlocks to the item pool"""
    display_name = "Lock Copy Abilities"

## Postponing this as an option, since it would require changing the ROM patch procedure to leave the healing item routine alone
# class RandomizePickups(Toggle):
#     """Adds all Pep Drinks, Maxim Tomatoes, and 1ups in normal levels to the location pool"""
#     display_name = "Randomize Pickups"

class StartingVitality(Range):
    """Number of health segments Kirby will start the game with"""
    display_name = "Starting Vitality"
    range_start = 1
    range_end = 6
    default = 3

class MaxVitality(Range):
    """Maximum number of health segments Kirby can obtain after obtaining all vitality items. A number of vitality items equal to this minus the starting vitality will be added to the item pool"""
    display_name = "Maximum Vitality"
    range_start = 1
    range_end = 6
    default = 6

class KrackoException(Toggle):
    """If True, Hi-Jump is logically required to defeat Kracko in World 4"""
    display_nam = 'Kracko Requires Hi-Jump'

@dataclass
class KirbyNIDLOptions(PerGameCommonOptions):
    death_link: DeathLink
    pieces_in_pool: NumberStarRod
    req_pieces_num: ReqNumStarRod
    req_pieces_prc: ReqPrcStarRod
    warp_station_skips: WarpStationSkips
    ability_shuffle: EnemyAbilityShuffle
    ability_plando: AbilityPlando
    level_shuffle: LevelShuffle
    level_plando: LevelPlando
    advanced_logic: AdvancedLogic
    lock_levels: LockLevels
    lock_bonus_doors: LockBonusDoors
    lock_copy_abilities: LockCopyAbilities
    #randomize_pickups: RandomizePickups
    starting_vitality: StartingVitality
    max_vitality: MaxVitality
    kracko_requires_hijump: KrackoException