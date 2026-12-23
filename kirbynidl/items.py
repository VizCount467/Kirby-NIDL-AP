from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .world import KirbyNIDLWorld
#See locations.py for explanation of this boilerplate

from BaseClasses import Item, ItemClassification
from .regions import WORLD_NAMES_INDEXED, LEVELS_PER_WORLD_INDEX, SPHERE1_LOCS_PER_LEVEL
import math

# Every item must have a unique integer ID associated with it.
# We will have a lookup from item name to ID here that, in world.py, we will import and bind to the world class.
# Even if an item doesn't exist on specific options, it must be present in this lookup.
# Common practice is to offset these ID's to an arbitrary base id to prevent collisions, like in locations

ITEM_TABLE_READABLE = {
    ##LEVEL KEYS: not in use, would complicate ability acessibility logic immensely. If they were, format would be 1WL, where W = world num, L = Level Num, ie 114 for 1-4
    ##Misc
    'Star Rod Piece' : 1,
    'Vitality' : 5,
    ##Filler pickup items: Format 1X, where X is ID in client script
    'Pep Drink' : 11,
    'Maxim Tomato' : 12,
    '1up' : 13,
    'Invincibility Candy' : 14,
    ##Ability Unlocks. Format 50 + XX, where XX is the in-RAM ability id. 
    'Fire' : 51,
    'Spark' : 52,
    'Cutter' : 53,
    'Sword' : 54,
    'Burning' : 55,
    'Laser' : 56,
    'Mike' : 57,
    'Wheel' : 58,
    'Hammer' : 59,
    'Parasol' : 60,
    'Sleep' : 61,
    'Needle' : 62,
    'Ice' : 63,
    'Freeze' : 64,
    'Hi-Jump' : 65,
    'Beam' : 66,
    'Stone' : 67,
    'Ball' : 68,
    'Tornado' : 69,
    'Crash' : 70,
    'Light' : 71,
    'Backdrop' : 72,
    'Throw' : 73,
    'UFO' : 74,
}
##Add the Side Door Unlocks: Format 2YZ, where Y is the world number and Z is the type
##ie, W1 Museum is 215
SIDE_DOORS_PER_WORLD = [
    '156','12456','23456','13456','123456','123456','16'
]
SIDE_DOOR_MAP = ['Bomb Rally','Air Grind','Quick Draw','Arena','Museum','Warp Station']
for i in range(len(WORLD_NAMES_INDEXED)):
    for sd in SIDE_DOORS_PER_WORLD[i]:
        item_name = f'{WORLD_NAMES_INDEXED[i]} {SIDE_DOOR_MAP[int(sd)-1]} Key'
        ITEM_TABLE_READABLE[item_name] = 200 + (i+1)*10 + int(sd)

##Add the Level Unlocks. Format 3YZ, where Y is the world number and z is the level number, 1-indexed.
#Even though they only exist when the option is enabled, they must be in the item table
for w in range(7):
    for l in range(LEVELS_PER_WORLD_INDEX[w]):
        item_name = f'{WORLD_NAMES_INDEXED[w]} {l+1} Key'
        ITEM_TABLE_READABLE[item_name] = 300 + (w+1)*10 + l+1

#print(ITEM_TABLE_READABLE)
KNIDL_BASE_ID = 2742740
ITEM_NAME_TO_ID = {
    k:ITEM_TABLE_READABLE[k]+KNIDL_BASE_ID for k in ITEM_TABLE_READABLE.keys()
}

#Here to make a weighted choice from among the filler items
Filler_Items = ['Pep Drink','Maxim Tomato','1up','Invincibility Candy']
Filler_Weights = [9,3,2,2] #These are not the in-game ratios, I just made them up. In the future, this will _maybe_ be an option

# Each Item instance must correctly report the "game" it belongs to.
# To make this simple, it is common practice to subclass the basic Item class and override the "game" field.
class KirbyNIDLItem(Item):
    game = "Kirby Nightmare in Dream Land"

# The world must be able to create arbitrary amounts of filler as requested by core.
# To do this, it must define a function called world.get_filler_item_name(), which we will define in world.py later.
# This function will help define that required function
def get_random_filler_item_name(world: KirbyNIDLWorld) -> str:
    # IMPORTANT: Whenever you need to use a random generator, we must use world.random.
    # This ensures that generating with the same generator seed yields the same output.
    # NEVER use a bare random object from Python's built-in random module.
    return world.random.choices(Filler_Items,Filler_Weights,k=1)[0]

# Our world class must have a create_item() function that can create any of our items FROM NAME at any time.
# So, we make this helper function that creates the item by name with the correct classification.
# As in APQuest it's good to have it in its own function over here in items.py.
def create_classified_item(world: KirbyNIDLWorld, name: str) -> KirbyNIDLItem:
    #Decide on the correct classification (this will probably be neater and more systematic later)
    #There are only 4 possible filler items. 
    #Star Rod is of course progression
    #Following the lead of the Kirby Super Star AP, all abilities are classified as progression, even if some are not involved in logic
    #EXCEPT for Mike, which is Useful, and Sleep, which is a Trap. (Crash can light fuses in Advanced Logic, making it prog)
    #Vitality upgrades are useful, side door unlocks filler
    classification = None
    if name in Filler_Items:
        classification = ItemClassification.filler
    elif name == 'Vitality':
        classification = ItemClassification.useful
    elif name == 'Mike':
        classification = ItemClassification.useful
    elif name == 'Sleep':
        classification = ItemClassification.trap
    elif 'Key' in name:
        if any(char.isdigit() for char in name): #Is a level key, ofc progression
            classification = ItemClassification.progression
        elif 'Arena' in name or 'Warp Station' in name or 'Museum' in name: #Only Arena keys are progression, Minigames are fluff, Museums and Warp Stations aren't all that useful but can be in rules still
            classification = ItemClassification.progression
        else:
            classification = ItemClassification.filler
    else: #Abilities and Star Rod
        classification = ItemClassification.progression
    #note that you can assign two classifications at once with "|" like this, useful in logic (mainly useful + prog or useful + filler)
    #In Kirby NIDL, all abilities will be useful, but technically not all will be prog. All will be marked prog anyway
    ##classification = ItemClassification.progression | ItemClassification.useful
    
    return KirbyNIDLItem(name, classification, ITEM_NAME_TO_ID[name], world.player)

#This function will actually create all the items
#According to AP spec, there must be exactly as many items created as locations
#Filler solves it when locations > items
#But on certain settings (if we decide to make them options), there may be more items than locations, 
#in which point that option set is invalid, but that's later
def create_all_items(world: KirbyNIDLWorld) -> None:
    # Creating items should generally be done via the world's create_item method.

    # Star Rod pieces. Always exist
    itempool: list[Item] = []
    for _ in range(world.options.pieces_in_pool):
        itempool.append(world.create_item("Star Rod Piece"))

    #Handle vitality computation from options
    vitality_count = world.options.max_vitality - world.options.starting_vitality
    if vitality_count < 0:
        raise Exception('Error in vitality options: Starting Vitality cannot be less than Max Vitality!')
    for _ in range(vitality_count):
        itempool.append(world.create_item("Vitality"))

    ###Do the Star Rod calculation from options
    if world.options.req_pieces_prc == 0:
        req_pieces = world.options.req_pieces_num
    else:
        req_pieces = int(world.options.req_pieces_prc/100 * world.options.pieces_in_pool)
    if req_pieces > world.options.pieces_in_pool:
        raise Exception('Error in Star Rod Piece Options: number of required pieces cannot be greater than amount in pool')
    if req_pieces < 7:
        raise Exception('Error in Received Star Rod Piece Options: number of required pieces is less than 7 (percent set too low)')
    if world.options.lock_levels == True and (req_pieces > 55 or world.options.pieces_in_pool > 55):
        raise Exception('Error in Lock Levels + Star Rod options: with Level Lock, pool pieces and required pieces cannot be greater than 27!')
    #Calculate the required pieces for each boss
    req_pieces_per_boss = int(req_pieces/7)

    #If level lock is on, choose a random level from world 1 to give the key for.
    #To ward off fill errors, if level lock is on, this cannot be a level with only 1 free location
    # if world.options.lock_levels:
    #     sphere1_loc_count_satisfied = False
    #     while not sphere1_loc_count_satisfied:
    #         sphere0_level_choice = world.random.choice((1,2,3,4))
    #         if world.options.level_shuffle == True:
    #             dest_str = world.level_shuffle_map[f"1-{sphere0_level_choice}"]
    #             dest_w = int(dest_str.split('-')[0])
    #             dest_l = int(dest_str.split('-')[1])
    #         else:
    #             dest_w = 1
    #             dest_l = sphere0_level_choice
    #         sphere1_loc_count = SPHERE1_LOCS_PER_LEVEL[dest_w-1][dest_l-1]
    #         if sphere1_loc_count > 2:
    #             sphere1_loc_count_satisfied = True
    #     sphere0_level_id = sphere0_level_choice + 310 #ie, 1-1 = 311

    if world.options.lock_levels:
        sphere1_loc_count_satisfied = False
        while not sphere1_loc_count_satisfied:
            starting_level_count = math.ceil(req_pieces_per_boss/2)
            sphere0_level_choices = world.random.sample((1,2,3,4),starting_level_count)
            sphere1_loc_count = 0
            for choice in sphere0_level_choices:
                if world.options.level_shuffle == True:
                    dest_str = world.level_shuffle_map[f"1-{choice}"]
                    dest_w = int(dest_str.split('-')[0])
                    dest_l = int(dest_str.split('-')[1])
                else:
                    dest_w = 1
                    dest_l = choice
                sphere1_loc_count += SPHERE1_LOCS_PER_LEVEL[dest_w-1][dest_l-1]
            #if not sphere0_level_choices in [[1],[3],[1,3]]: #avoid these restrictive combinations
            if True: 
                sphere1_loc_count_satisfied = True
            
        sphere0_level_ids = [choice + 310 for choice in sphere0_level_choices] #ie, 1-1 = 311


    #Handle everything else: abilities and door keys
    for k in ITEM_TABLE_READABLE.keys():
        if ITEM_TABLE_READABLE[k] > 50 and ITEM_TABLE_READABLE[k] < 75: #Item is an ability -- in the range of those item ID's
            if world.options.lock_copy_abilities: #Create copy ability items if locked in options. else, give them to starting inventory
                itempool.append(world.create_item(k))
            else:
                world.push_precollected(world.create_item(k))

        elif ITEM_TABLE_READABLE[k] > 200 and ITEM_TABLE_READABLE[k] < 300: #Item is a side door key
            if world.options.lock_bonus_doors: #If side doors are locked, add keys to item pool. Else, add to starting inventory (Except WS keys if WS skips are on)
                itempool.append(world.create_item(k))
            else:
                if world.options.warp_star_skips == True and 'Warp Station' in k:
                    itempool.append(world.create_item(k))
                else:
                    world.push_precollected(world.create_item(k))

        elif ITEM_TABLE_READABLE[k] > 300: #Item is a level key. Only exists if the option is enabled
            if world.options.lock_levels:
                #if ITEM_TABLE_READABLE[k] == sphere0_level_id: #The chosen sphere 1 level is added to starting inventory and is NOT in the general pool
                if ITEM_TABLE_READABLE[k] in sphere0_level_ids: #The chosen sphere 1 levels are added to starting inventory and is NOT in the general pool
                    world.push_precollected(world.create_item(k))
                    #raise Exception(f'DEBUG: initial sphere 0 level key is {k}')
                else:
                    itempool.append(world.create_item(k))
        

    #Now find how much filler to place
    #First use this handy helper function (note that since no locations are filled yet, this is all the fillable locations)
    #You could also do len(world.get_locations()), but this would include the "Fake" event locations
    n_locs = len(world.multiworld.get_unfilled_locations(world.player))
    n_filler = n_locs - len(itempool)

    #Don't do this if the World has a specific set of filler items, but since filler is arbitrary in KirbyNIDL, this is fine
    #create_filler will use the "get random filler item name" function that we made above, eventually
    itempool += [world.create_filler() for _ in range(n_filler)]
    #Final statement to place in World object
    world.multiworld.itempool += itempool

