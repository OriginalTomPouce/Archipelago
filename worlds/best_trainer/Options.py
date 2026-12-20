from re import A
from typing import List, TYPE_CHECKING, Dict, Any
from schema import Schema, Optional
from dataclasses import dataclass
from worlds.AutoWorld import PerGameCommonOptions
from Options import Range, Toggle, Choice, OptionSet, OptionDict, DefaultOnToggle, OptionGroup, StartInventoryPool

if TYPE_CHECKING:
    from . import BestTrainerWorld


def create_option_groups() -> List[OptionGroup]:
    option_group_list: List[OptionGroup] = []
    for name, options in best_trainer_option_groups.items():
        option_group_list.append(OptionGroup(name=name, options=options))

    return option_group_list


def adjust_options(world: "BestTrainerWorld"):

    if world.options.DraftChangeAvailable.value > 20:
        world.options.DraftChangeAvailable.value = 20
        

    if not any(region in [RegionsAvailables.JOHTO, RegionsAvailables.KANTO, RegionsAvailables.BATTLE_TOWER] for region in world.options.RegionsAvailables.value):
        world.options.RegionsAvailables.value = [world.options.RegionsAvailables.BATTLE_TOWER]

        
    if not any(region in [RegionsAvailables.JOHTO, RegionsAvailables.KANTO] for region in world.options.RegionsAvailables.value):
        world.options.AddAchievements.value = 0

    if world.options.IncludeIndigoLeague.value == 1 and world.options.Goal.value == 3:
        world.options.Goal.value = 1

class EnhancedOptionSet(OptionSet):

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.valid_keys:
            keys = list(cls.valid_keys)
            for meta in ("_All", "_Random"):
                if meta not in keys:
                    keys.append(meta)
            cls.valid_keys = keys

    def __init__(self, value):
        if isinstance(value, list):
            value = [x.title() if x.title() in ('_All', '_Random') else x for x in value]

            if "_All" in value:
                value = [k for k in self.valid_keys if not k.startswith("_")]

            if "_Random" in value:
                value = [v for v in value if v != "_Random"]
                value += [k for k in sorted(self.valid_keys) if not k.startswith("_") and random.getrandbits(1)]

        super().__init__(set(value))

class Goal(Choice):
    """Goal required to beat the game.
    One Region: Complete one region available on the game
    
    Every Region: Complete every regions available

    Indigo League : Complete the Indigo League (requires include_indigo_league to be enabled)
    """
    display_name = "Goal"
    option_one_region = 1
    option_every_regions = 2
    option_indigo_league = 3
    default = 2


class RegionsAvailables(EnhancedOptionSet):
    """Selected regions to be included in the game.
    Johto: Only Johto regions are included in the game
    Kanto: Only Kanto regions are included in the game
    Battle Tower: Battle Tower is included in the game
    _Random : Randomly select regions to be included in the game
    _All : All regions are included in the game
    If empty, Battle Tower will be the only region available.
    """
    display_name = "Regions available"
    JOHTO = "Johto"
    KANTO = "Kanto"
    BATTLE_TOWER = "Battle Tower"
    
    default = [BATTLE_TOWER]
    valid_keys = [JOHTO, KANTO, BATTLE_TOWER]


class IncludeIndigoLeague(Toggle):
    """If enabled, Indigo League will be included to the game.
    Indigo League is a tournament that requires to win 15 battles (in a row) to be completed.
    It can be unlocked by completing a region.
    """
    display_name = "Include Indigo League"


class BattleTowerTrainersPerFloor(Range):
    """How many trainers are on each floor of the Battle Tower."""
    display_name = "Battle Tower Trainers Per Floor"
    range_start = 1
    range_end = 10
    default = 5
    


class TrainerRoundSanity(Toggle):
    """If enabled, every swiss round won of a tournament will send a check."""
    display_name = "Trainer Round Sanity"
    

class DraftChangeAvailable(Range):
    """How much draft change points will be available."""
    display_name = "Draft change available"
    range_start = 0
    range_end = 20
    default = 10
    
class DraftTypes(Choice):
    """How Pokemon Types in draft will be handled: 
    All Available : All Pokemon Types will be available in the draft
    Random Locked : Random Pokemon Types will be locked in the draft
    Start with common : Start with common Pokemon Types in the draft
    """
    display_name = "Draft Types"
    option_all_available = 0
    option_random_locked = 1
    option_start_with_common = 2
    default = 0
    

class NumberOfStartingTypes(Range):
    """If you start with a random number of types, tell you how many types you'll get when you start the game.
    Minimum number is 1
    Maximum is 18"""
    display_name = "Number of Starting Types"
    range_start = 3
    range_end = 18
    default = 5

class AddExtraDraftTypesItems(Choice):
    """If enabled, add extra common draft types items, depending of the locked type.
    If only Common is selected : 
    The following types will have 1 more copies of the unlock item : Normal, Fire, Water, Electric, Bug, Flying
    If Common and Uncommon is selected : 
    The following types will have 2 more copies of the unlock item : Normal, Fire, Water, Electric, Bug, Flying
    The following types will have 1 more copies of the unlock item : Electric, Fighting, Ground, Rock, Poison, Psychic
    """
    display_name = "Add Extra Draft Types Items"
    option_none = 0
    option_only_common = 1
    option_common_and_uncommon = 2
    default = 1

class LockDraftPower(Toggle):
    """If enabled, lock the power of the Pokemon you can draft."""
    display_name = "Lock Draft Power"

class AddAchievements(Toggle):
    """If enabled, achievements will send a check."""
    display_name = "Add Achievements"
    
    
class AIModifier(Range):
    """Define the base difficulty of the game AI.
    Minimum number is 0
    Maximum is 5"""
    display_name = "Battle Pokémon Selected"
    range_start = 0
    range_end = 5
    default = 1

class BattlePokemonSelected(Range):
    """Define how many Pokémon are picked for every battle. Default value is 3.
    Minimum number is 1
    Maximum is 6"""
    display_name = "Battle Pokémon Selected"
    range_start = 1
    range_end = 6
    default = 3
    
class MaturityMultiplier(Range):
    """Define the mutplier of the maturty points gained during the journey.and
    Maturity is a mechanic that add stats points to your Pokemon, in the similar way the Gen1 EVs mechanics does.
    Base multiplier is 10 (x1), Max is 50 (x5)
    Minimum number is 0
    Maximum is 50"""
    display_name = "Maturity Multiplier"
    range_start = 0
    range_end = 50
    default = 10

@dataclass
class BestTrainerOptions(PerGameCommonOptions):
    start_inventory_from_pool: StartInventoryPool

    Goal:                           Goal
    RegionsAvailables:              RegionsAvailables
    IncludeIndigoLeague:            IncludeIndigoLeague
    BattleTowerTrainersPerFloor:    BattleTowerTrainersPerFloor
    TrainerRoundSanity:             TrainerRoundSanity
    AddAchievements:                AddAchievements
    DraftChangeAvailable:           DraftChangeAvailable
    DraftTypes:                     DraftTypes
    NumberOfStartingTypes:          NumberOfStartingTypes
    AddExtraDraftTypesItems:        AddExtraDraftTypesItems
    LockDraftPower:                 LockDraftPower
    AIModifier:                     AIModifier
    MaturityMultiplier:             MaturityMultiplier
    BattlePokemonSelected:          BattlePokemonSelected


best_trainer_option_groups: Dict[str, List[Any]] = {
    "General Options": [Goal, RegionsAvailables, IncludeIndigoLeague, BattleTowerTrainersPerFloor, DraftTypes, LockDraftPower, NumberOfStartingTypes],

    "Checks Options": [TrainerRoundSanity, AddAchievements],

    "Item Options": [DraftChangeAvailable, AddExtraDraftTypesItems],

    "Ingame Options": [AIModifier, MaturityMultiplier, BattlePokemonSelected],
}


slot_data_options: List[str] = [
    "Goal",
    "RegionsAvailables",
    "BattleTowerTrainersPerFloor",
    "TrainerRoundSanity",
    "AddAchievements",
    "DraftTypes",
    "NumberOfStartingTypes",
    "LockDraftPower",
    "DraftChangeAvailable",
    "AddExtraDraftTypesItems",
    "AIModifier",
    "BattlePokemonSelected",
    "MaturityMultiplier",
]
