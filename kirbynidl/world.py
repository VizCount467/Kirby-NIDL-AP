##world.py -- implements the AP World class, which is the master Class for the generation
from collections.abc import Mapping
from typing import Any, ClassVar, TextIO, Dict
import pkgutil, os
# Imports of base Archipelago modules must be absolute.
from worlds.AutoWorld import World
from BaseClasses import MultiWorld

# Imports of your world's files must be relative.
from . import items, locations, regions, rules, web_world, rom
from .regions import ENEMY_ABILITY_MAP, WORLD_NAMES_INDEXED, LEVELS_PER_WORLD_INDEX
from .rom import KirbyNIDLPatch, write_tokens
from . import options as kirbynidl_options  # rename due to a name conflict with World.options
import copy


class KirbyNIDLWorld(World):
    """
    Kirby Nightmare in Dream Land is the GBA remake of the classic Kirby's Adventure on the NES
    Venture through seven varied worlds, copy the unique abilities of your enemies, 
    and collect the pieces of the Star Rod to restore the Fountain of Dreams.
    """
    # This docstring will be displayed on the WebHost. Typically a fun, "back of the box" description of what happens in the game

    game = "Kirby Nightmare in Dream Land"
    web = web_world.KirbyNIDLWebWorld() #webworld goes here

    #Options go here with our world.
    # This is how we associate the options defined in our options.py with our world.
    options_dataclass = kirbynidl_options.KirbyNIDLOptions
    options: kirbynidl_options.KirbyNIDLOptions #This is just a type hint, but it's probably required by the APWorld system

    #Seemingly required to get meta generation settings to work and such?
    settings_key = "KNIDL_Settings"
    settings: ClassVar[rom.KirbyNIDLSettings]

    # The World class must have a static location_name_to_id and item_name_to_id, those names exactly.
    # We define these in regions.py and items.py respectively, just set them here.
    location_name_to_id = locations.LOCATION_NAME_TO_ID
    item_name_to_id = items.ITEM_NAME_TO_ID

    # There is always one region that the generator starts from & assumes you can always go back to.
    # This defaults to "Menu", but you can change it by overriding origin_region_name.
    #In NiDL, we can just use the region representing the World 1 OW
    origin_region_name = "Vegetable Valley"

    #Invoking the init here to add the enemy ability map to the world object, so that it is accessible everywhere
    def __init__(self, multiworld: MultiWorld, player: int):
        super().__init__(multiworld, player)
        self.enemy_ability_map = copy.deepcopy(ENEMY_ABILITY_MAP)

    # Our world class must have certain functions ("steps") that get called during generation.
    # The main ones are: create_regions, set_rules, create_items.
    # For better structure and readability, we have put each of these in their own file, and we invoke them here
    def create_regions(self) -> None:
        regions.create_and_connect_regions(self)
        locations.create_all_locations(self)

    def set_rules(self) -> None:
        rules.set_all_rules(self)

    def create_items(self) -> None:
        items.create_all_items(self)
    
    # Our world class must also have a create_item function that can create any one of our items by name at any time.
    def create_item(self, name: str) -> items.KirbyNIDLItem:
        return items.create_classified_item(self, name)

    # For features such as item links and panic-method start inventory, AP may ask your world to create extra filler.
    # The way it does this is by calling get_filler_item_name.
    # For this purpose, your world *must* have at least one infinitely repeatable item (usually filler).
    # For this purpose we defined a function in items.py.
    def get_filler_item_name(self) -> str:
        return items.get_random_filler_item_name(self)

    #Needed for the client to have access to any player-controlled options, or other thing that only the gen process would know
    def fill_slot_data(self) -> Mapping[str, Any]:
        #options are always part of the slot data
        slot_dict = self.options.as_dict(
            'death_link',
            "pieces_in_pool", "req_pieces_num", "req_pieces_prc", 
            "warp_station_skips", 
            "ability_shuffle", "ability_plando", "level_shuffle", "level_plando",
            "advanced_logic",
            "lock_levels", "lock_bonus_doors", "lock_copy_abilities", 
            "starting_vitality","max_vitality",
            "kracko_requires_hijump"
        )
        #So is the enemy ability map, even if it's unchanged
        slot_dict['enemy_ability_map'] = self.enemy_ability_map
        #The level shuffle map only exists if level shuffle is on
        if self.level_shuffle_map:
            slot_dict['level_shuffle_map'] = self.level_shuffle_map
        return slot_dict

    #Is this function being called?
    def generate_output(self, output_directory: str) -> None:
        
        patch = rom.KirbyNIDLPatch(player=self.player, player_name=self.player_name)
        patch.write_file("data/KNDL_AP_v0.bsdiff", pkgutil.get_data(__name__, "data/KNDL_AP_v0.bsdiff"))
        write_tokens(self, patch) #Everything not in the base patch covered here; see Rom.py
        out_file_name = self.multiworld.get_out_file_name_base(self.player)
        patch.write(os.path.join(output_directory, f"{out_file_name}{patch.patch_file_ending}"))

    #Handle writing custom stuff to the spoiler log (ie, ability shuffle)
    def write_spoiler(self, spoiler_handle: TextIO) -> None:
        if self.options.ability_shuffle:
            spoiler_handle.write(f"\nKNiDL Abiltity Shuffle ({self.multiworld.get_player_name(self.player)}):\n")
            for e in self.enemy_ability_map:
                spoiler_handle.write(f"{e}: {self.enemy_ability_map[e][0]}\n")
        if self.options.level_shuffle:
            spoiler_handle.write(f"\nKNiDL Level Shuffle: ({self.multiworld.get_player_name(self.player)}):\n")
            for (source,dest) in self.level_shuffle_map.items():
                spoiler_handle.write(f"{source} -> {dest}\n")

    #Handle including the shuffled entrance information in hinted locations
    def extend_hint_information(self, hint_data: Dict[int, Dict[int, str]]) -> None:
        if self.options.level_shuffle:
            extended_hint_data = {}
            for w in range(7): #Iterate though every possible level region
                for l in range(LEVELS_PER_WORLD_INDEX[w]):
                    source_name = f'{WORLD_NAMES_INDEXED[w]} {l+1}'
                    dest_str = self.level_shuffle_map[f'{w+1}-{l+1}'] #Find the destination level of the source level door
                    dest_w = int(dest_str.split('-')[0])
                    dest_l = int(dest_str.split('-')[1])
                    dest_level_region = self.multiworld.get_region(f'{WORLD_NAMES_INDEXED[dest_w-1]} {dest_l}', self.player) #find every location in the destination level region
                    for dest_location in dest_level_region.locations: 
                        extended_hint_data[dest_location.address] = source_name #Assign the source door's name (ie Vegetable Valley 1) to the key of the destination location's "address"
            hint_data[self.player] = extended_hint_data
                    

