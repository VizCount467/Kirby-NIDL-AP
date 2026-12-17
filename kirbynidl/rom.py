from pathlib import Path
from typing import TYPE_CHECKING, List, Tuple
import io, os, bsdiff4

import Utils
from worlds.Files import APProcedurePatch, APTokenTypes, APTokenMixin
#from BaseClasses import MultiWorld
from settings import get_settings
from .client import ABILITY_LIST_INDEXED
import settings

LEVEL_MAP_TABLE_START = 0x087E8800 #start of the level map table in ROM, with offset

class KirbyNIDLPatch(APProcedurePatch, APTokenMixin):
    game = "Kirby Nightmare in Dream Land"
    hash = "35ae64b0f27e60107c14ab956f6cdf70"
    patch_file_ending = ".apknidl"
    result_file_ending = ".gba"

    procedure = [
        ("apply_bsdiff4", ["data/KNDL_AP_v0.bsdiff"]),
        ("apply_tokens", ["token_data.bin"])
    ]

    @classmethod
    def get_source_data(cls) -> bytes:
        return get_base_rom_as_bytes()



def get_base_rom_as_bytes() -> bytes:
    file_name = get_settings().KNIDL_Settings['rom_file']
    file_path = Path(file_name)
    if not file_path.exists():
        file_path = Path(Utils.user_path(file_name))
        if not file_path.exists():
            raise FileNotFoundError("No valid ROM file selected.")
        
    with file_path.open('rb') as infile: 
        base_rom_bytes = bytes(infile.read())

    return base_rom_bytes

#All at-gen patching happens here
def write_tokens(world, patch):

    ###ENEMY ABILITY SHUFFLE AND/OR PLANDO
    if world.options.ability_shuffle or world.options.ability_plando:
        for enemy in world.enemy_ability_map.keys():
            ability_name = world.enemy_ability_map[enemy][0]
            ability_id = ABILITY_LIST_INDEXED.index(ability_name) #ie, 1 for Fire, 12 for Needle, et.
            enemy_ability_address = world.enemy_ability_map[enemy][1] & 0x8000000 - 1 #Note these must be the BASE rom addresses, not offset by the usual 0x0800 0000
            patch.write_token(
                APTokenTypes.WRITE, enemy_ability_address, ability_id.to_bytes(1,'little')
            )

    ###LEVEL SHUFFLE
    if world.options.level_shuffle:
        level_map_adr = LEVEL_MAP_TABLE_START & 0x8000000 - 1 #set the destination address
        #Loop through every entry in the level map and write an entry in the table
        for (source_level, dest_level) in world.level_shuffle_map.items(): #level_map['1-1'] = '6-7'. Assuming Dict keys are in correct order (technically doesn't matter?)
            (source_w, source_l) = source_level.split('-') #7-6 -> '7','6'
            (dest_w, dest_l) = dest_level.split('-')
            source_entry = (int(source_w)-1 << 8) + int(source_l) - 1 #'7','6' -> 0x0605
            dest_entry = (int(dest_w)-1 << 8) + int(dest_l) - 1
            patch.write_token(
                APTokenTypes.WRITE, level_map_adr, source_entry.to_bytes(2,'little')
            ) #0x0605-> write bytes '0x05, 0x06'
            patch.write_token(
                    APTokenTypes.WRITE, level_map_adr+2, dest_entry.to_bytes(2,'little')
                )
            level_map_adr += 4


    #This line writes all the non-base patch tokens to "token_data.bin". 
    #Then, the patch instruction list in the procedure patch writes the tokens from the .bin file to the patched rom at the time of its creation
    patch.write_file("token_data.bin", patch.get_token_binary())



class KirbyNIDLSettings(settings.Group):
    class KirbyNIDLRomFile(settings.UserFilePath):
        """File name of your US Kirby Nightmare in Dream Land ROM"""
        required = True
        description = "Kirby Nightmare in Dream Land ROM File"
        copy_to = "Kirby Nightmare in Dream Land (USA).gba"
        md5s = ["35ae64b0f27e60107c14ab956f6cdf70"] #Please note this is a LIST of valid hashes (ie, for different localizations or versions)

    rom_file: KirbyNIDLRomFile = KirbyNIDLRomFile("Kirby Nightmare in Dream Land (USA).gba")
    rom_start: bool = True

