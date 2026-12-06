from mimetypes import common_types
from BaseClasses import Item, ItemClassification
from .Types import ItemData, BestTrainerItem, ItemCategory
from .Locations import get_total_locations
from .Options import RegionsAvailables, AddExtraDraftTypesItems, DraftChangeAvailable, RegionsAvailables
from typing import List, Dict, TYPE_CHECKING

if TYPE_CHECKING:
    from . import BestTrainerWorld


def generate_starting_draft_types(world: "BestTrainerWorld") -> List[str]:
    
    starting_draft_types: List[str] = []

    shuffling_draft_types: List[str] = []
    
    if (world.options.DraftTypes.value == 0):
        return []
    
    if (world.options.DraftTypes.value == 2):
        starting_draft_types = ["Draft : Normal Type", "Draft : Fire Type", "Draft : Grass Type", "Draft : Water Type", "Draft : Bug Type", "Draft : Flying Type"]
        return starting_draft_types

    # We get the starting types
    # If add extra types is enabled, we add more common types to the starting types
    for name in item_table.keys():
        number_to_push = 1
        item_group: str = item_table.get(name).group
        if item_group != "Draft Type":
            continue
        if world.options.AddExtraDraftTypesItems:
            if name in draft_groups.get("Common"):
                number_to_push = 3
            if name in draft_groups.get("Rare"):
                number_to_push = 2

        for _ in range(number_to_push):
            shuffling_draft_types.append(name)

    number_to_pick = world.options.NumberOfStartingTypes.value

    # We pick the starting types using the shuffling_draft_types table
    for _ in range(number_to_pick):
        picked = world.random.choice(shuffling_draft_types)
        starting_draft_types.append(picked)

        #We remove every draft type with the same name
        i = 0
        while i < len(shuffling_draft_types):
            if shuffling_draft_types[i] == picked:
                shuffling_draft_types.pop(i)
            else:
                i += 1

    return starting_draft_types



def create_itempool(world: "BestTrainerWorld") -> List[Item]:
    itempool: List[Item] = []

    if world.options.LockDraftPower:
        draft_upgrade_pool: List[Item] = create_multiple_items(world, "Draft Upgrade",
                                                        6,
                                                        ItemClassification.progression)

        #for i in range(5):
        #    draft_upgrade_pool[i].classification = ItemClassification.progression

        itempool += draft_upgrade_pool

    for name in item_table.keys():
        if name == "Draft Upgrade":
            continue
        if name == "Local Cup Unlock : New Bark Town":
            continue
        if name == "Local Cup Unlock : Pallet Town":
            continue
        
        
        if name == "Draft Point":
            continue

        item_type: ItemClassification = item_table.get(name).classification
        item_group: str = item_table.get(name).group
        item_cat: ItemCategory = item_table.get(name).category
        number_to_push: int = 1
        
        if name == "Battle Tower Floor Unlock":
            number_to_push = 9

        if item_type is ItemClassification.filler or item_type is ItemClassification.trap:
            continue

        if item_cat & ItemCategory.KANTO and not RegionsAvailables.KANTO in world.options.RegionsAvailables:
            continue
        if item_cat & ItemCategory.JOHTO and not RegionsAvailables.JOHTO in world.options.RegionsAvailables:
            continue
        if item_cat & ItemCategory.BATTLE_TOWER and not RegionsAvailables.BATTLE_TOWER in world.options.RegionsAvailables:
            continue
        if item_cat & ItemCategory.INDIGO_LEAGUE and world.options.IncludeIndigoLeague.value == 0:
            continue
        if item_group == "Draft Type" and (world.options.DraftTypes.value == 0 or name in world.starting_types):
            continue

        if item_group == "Draft Type" and world.options.AddExtraDraftTypesItems:
            if name in draft_groups.get("Common"):
                number_to_push = 3
            if name in draft_groups.get("Rare"):
                number_to_push = 2

        itempool += create_multiple_items(world, name, item_frequencies.get(name, number_to_push), item_type)

    itempool += create_draft_points(world, get_total_locations(world) - len(itempool))
    itempool += create_junk_items(world, get_total_locations(world) - len(itempool))
    return itempool





def create_item(world: "BestTrainerWorld", name: str) -> Item:
    data = item_table[name]
    return BestTrainerItem(name, data.classification, data.code, world.player)


def create_multiple_items(world: "BestTrainerWorld", name: str, count: int = 1,
                          item_type: ItemClassification = ItemClassification.progression) -> List[Item]:

    data = item_table[name]
    itemlist: List[Item] = []

    for i in range(count):
        itemlist += [BestTrainerItem(name, item_type, data.code, world.player)]

    return itemlist


def create_draft_points(world: "BestTrainerWorld", count: int) -> List[Item]:
    number: int = world.options.DraftChangeAvailable
    if (count < number):
        number = count

    draft_pool: List[Item] = create_multiple_items(world, "Draft Point",
                                                    number,
                                                    ItemClassification.useful)

    return draft_pool


def create_junk_items(world: "BestTrainerWorld", count: int) -> List[Item]:
    junk_pool: List[Item] = []
    junk_list: Dict[str, int] = {}
    ic: ItemClassification

    for name in item_table.keys():
        ic = item_table[name].classification
        if ic == ItemClassification.filler or ic == ItemClassification.useful:

            junk_list[name] = junk_weights.get(name)

    for i in range(count):
        junk_pool.append(world.create_item(
            world.random.choices(list(junk_list.keys()), weights=list(junk_list.values()), k=1)[0]))

    return junk_pool



best_trainer_items = {
    # Mc Guffins
    "Draft Upgrade": ItemData(2000300001, ItemClassification.progression, "Upgrade", ItemCategory.DRAFT),

    # Draft Types
    "Draft : Normal Type": ItemData(2000300011, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Fire Type": ItemData(2000300012, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Water Type": ItemData(2000300013, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Grass Type": ItemData(2000300014, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Electric Type": ItemData(2000300015, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Bug Type": ItemData(2000300016, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Flying Type": ItemData(2000300017, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Fighting Type": ItemData(2000300018, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Ground Type": ItemData(2000300019, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Rock Type": ItemData(2000300020, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Poison Type": ItemData(2000300021, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Psychic Type": ItemData(2000300022, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Ice Type": ItemData(2000300023, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Ghost Type": ItemData(2000300024, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Dragon Type": ItemData(2000300025, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Steel Type": ItemData(2000300026, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Dark Type": ItemData(2000300027, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),
    "Draft : Fairy Type": ItemData(2000300028, ItemClassification.progression, "Draft Type", ItemCategory.DRAFT),


    # Cup Unlocks
    "Local Cup Unlock : New Bark Town": ItemData(2000300101, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "Local Cup Unlock : Cherrygrove City": ItemData(2000300102, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "Local Cup Unlock : Violet City": ItemData(2000300103, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "Local Cup Unlock : Azalea Town": ItemData(2000300104, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "Local Cup Unlock : Cianwood City": ItemData(2000300105, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "Local Cup Unlock : Mahogany Town": ItemData(2000300106, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    
    "City Cup Unlock : Goldenrod City": ItemData(2000300107, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "City Cup Unlock : Ecruteak City": ItemData(2000300108, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "City Cup Unlock : Olivine City": ItemData(2000300109, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "City Cup Unlock : Blackthorn City": ItemData(2000300110, ItemClassification.progression, "Cup", ItemCategory.JOHTO),

    
    "Subregion Cup Unlock : West Johto": ItemData(2000300111, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "Subregion Cup Unlock : South Johto": ItemData(2000300112, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "Subregion Cup Unlock : North Johto": ItemData(2000300113, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    "Region Cup Unlock : Johto": ItemData(2000300114, ItemClassification.progression, "Cup", ItemCategory.JOHTO),
    
    "World Cup Unlock : Indigo League": ItemData(2000300115, ItemClassification.progression, "Cup", ItemCategory.INDIGO_LEAGUE),

    
    "Local Cup Unlock : Pallet Town": ItemData(2000300201, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "Local Cup Unlock : Viridian City": ItemData(2000300202, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "Local Cup Unlock : Cerulean City": ItemData(2000300203, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "Local Cup Unlock : Vermilion City": ItemData(2000300204, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "Local Cup Unlock : Lavender Town": ItemData(2000300205, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "Local Cup Unlock : Cinnabar Island": ItemData(2000300206, ItemClassification.progression, "Cup", ItemCategory.KANTO),

    
    "City Cup Unlock : Pewter City": ItemData(2000300207, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "City Cup Unlock : Celadon City": ItemData(2000300208, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "City Cup Unlock : Fuchsia City": ItemData(2000300209, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "City Cup Unlock : Saffron City": ItemData(2000300210, ItemClassification.progression, "Cup", ItemCategory.KANTO),

    
    "Subregion Cup Unlock : West Kanto": ItemData(2000300211, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "Subregion Cup Unlock : East Kanto": ItemData(2000300212, ItemClassification.progression, "Cup", ItemCategory.KANTO),
    "Region Cup Unlock : Kanto": ItemData(2000300213, ItemClassification.progression, "Cup", ItemCategory.KANTO),

    "Battle Tower Floor Unlock": ItemData(2000300214, ItemClassification.progression, "Cup", ItemCategory.BATTLE_TOWER),


    # Progression
    "Draft Point": ItemData(2000300301, ItemClassification.useful, "Upgrade"),

    # Inventory items
    "Rare Stone": ItemData(2000300302, ItemClassification.useful, "Inventory"),
    "HP Up": ItemData(2000300303, ItemClassification.filler, "Inventory"),
    "Protein": ItemData(2000300304, ItemClassification.filler, "Inventory"),
    "Iron": ItemData(2000300305, ItemClassification.filler, "Inventory"),
    "Carbon": ItemData(2000300306, ItemClassification.filler, "Inventory"),
    "Calcium": ItemData(2000300307, ItemClassification.filler, "Inventory"),
    "Zinc": ItemData(2000300308, ItemClassification.filler, "Inventory"),
    "Normal TM": ItemData(2000300309, ItemClassification.filler, "Inventory"),
    "Grass TM": ItemData(2000300310, ItemClassification.filler, "Inventory"),
    "Fire TM": ItemData(2000300311, ItemClassification.filler, "Inventory"),
    "Water TM": ItemData(2000300312, ItemClassification.filler, "Inventory"),
    "Electric TM": ItemData(2000300313, ItemClassification.filler, "Inventory"),
    "Bug TM": ItemData(2000300314, ItemClassification.filler, "Inventory"),
    "Water TM": ItemData(2000300315, ItemClassification.filler, "Inventory"),
    "Electric TM": ItemData(2000300316, ItemClassification.filler, "Inventory"),
    "Bug TM": ItemData(2000300317, ItemClassification.filler, "Inventory"),
    "Flying TM": ItemData(2000300318, ItemClassification.filler, "Inventory"),
    "Ground TM": ItemData(2000300319, ItemClassification.filler, "Inventory"),
    "Rock TM": ItemData(2000300320, ItemClassification.filler, "Inventory"),
    "Ground TM": ItemData(2000300321, ItemClassification.filler, "Inventory"),
    "Fighting TM": ItemData(2000300322, ItemClassification.filler, "Inventory"),
    "Psychic TM": ItemData(2000300323, ItemClassification.filler, "Inventory"),
    "Poison TM": ItemData(2000300324, ItemClassification.filler, "Inventory"),
    "Ghost TM": ItemData(2000300325, ItemClassification.filler, "Inventory"),
    "Ice TM": ItemData(2000300326, ItemClassification.filler, "Inventory"),
    "Dragon TM": ItemData(2000300327, ItemClassification.filler, "Inventory"),
    "Steel TM": ItemData(2000300328, ItemClassification.filler, "Inventory"),
    "Dark TM": ItemData(2000300329, ItemClassification.filler, "Inventory"),
    "Fairy TM": ItemData(2000300330, ItemClassification.filler, "Inventory"),
    "Random TM": ItemData(2000300331, ItemClassification.filler, "Inventory"),
    "Vitamins": ItemData(2000300332, ItemClassification.filler, "Inventory"),


    # Garbage items
    "a single Pokeball": ItemData(2000300333, ItemClassification.filler, "Junk"),
    "used Potion": ItemData(2000300334, ItemClassification.filler, "Junk"),
    "Nugget (chicken nugget)": ItemData(2000300335, ItemClassification.filler, "Junk"),
    "Plastic Badge": ItemData(2000300336, ItemClassification.filler, "Junk"),
    "Fan Letter": ItemData(2000300337, ItemClassification.filler, "Junk"),  
}

draft_groups = {
    "Common": {"Draft : Normal Type", "Draft : Fire Type", "Draft : Water Type", "Draft : Grass Type", "Draft : Bug Type", "Draft : Flying Type"},
    "Rare" : {"Draft : Electric Type", "Draft : Fighting Type", "Draft : Ground Type", "Draft : Rock Type", "Draft : Poison Type", "Draft : Psychic Type"},
    "Legendary" : {"Draft : Ice Type", "Draft : Ghost Type", "Draft : Dragon Type", "Draft : Steel Type", "Draft : Dark Type", "Draft : Fairy Type"},
}


item_frequencies = {
    "Draft Point": 2,
    "a single Pokeball": 2,
    "used Potion": 2,
    "Nugget (chicken nugget)": 2,
    "Plastic Badge": 2,
    "Fan Letter": 2,
}

junk_weights = {
    "Draft Point": 5,
    "Rare Stone": 5,
    "HP Up": 1,
    "Protein": 1,
    "Iron": 1,
    "Carbon": 1,
    "Calcium": 1,
    "Zinc": 1,
    "Normal TM": 1,
    "Grass TM": 1,
    "Fire TM": 1,
    "Water TM": 1,
    "Electric TM": 1,
    "Bug TM": 1,
    "Flying TM": 1,
    "Ground TM": 1,
    "Rock TM": 1,
    "Fighting TM": 1,
    "Psychic TM": 1,
    "Poison TM": 1,
    "Ghost TM": 1,
    "Ice TM": 1,
    "Dragon TM": 1,
    "Steel TM": 1,
    "Dark TM": 1,
    "Fairy TM": 1,
    "Random TM": 1,
    "Vitamins": 1,
    "a single Pokeball": 1,
    "used Potion": 1,
    "Nugget (chicken nugget)": 1,
    "Plastic Badge": 1,
    "Fan Letter": 1,
}

item_table = {
    **best_trainer_items
}
