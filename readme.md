# Kirby Nightmare in Dream Land Archipelago

Welcome to the Kirby Nightmare in Dreamland Archiepelago implementation. This game is fully playable, and development is ongoing with various planned features. The client is stable and the game is functional, but some undetected bugs may still exist. Please report any bugs/issues to [the AP Discord thread](https://discord.com/channels/731205301247803413/1533318615057567885) in "future-game-design". 

## General Structure

All levels and doors are unlocked from the start, except for boss doors. You will not be able to enter boss doors until obtaining the required number of Star Rod Pieces. Collect all necessary Star Rod pieces and defeat Nightmare at the Fountain of Dreams to win. See [the guide in the docs](https://github.com/VizCount467/Kirby-NIDL-AP/blob/master/kirbynidl/docs/en_Kirby_Nightmare_in_Dream_Land.md) for more detailed game information and info on the configurable options. 

## Installation

Download the kirbynidl.apworld file from the latest GitHub release and install it by opening it in the Archipelago program or moving it into your "custom worlds" folder. From there, it should work the same as any other custom GBA AP game. 

See the [setup file in the docs](https://github.com/VizCount467/Kirby-NIDL-AP/blob/master/kirbynidl/docs/setup_en.md) for complete details.
Also check out the [Poptracker by Blakel](https://github.com/blakelmenakle/KNiDL-Poptracker), if interested. 

## Features Currently Implemented

- Locations
    - All level clears
    - All world bosses
    - All in-level consumable items (Pep Drinks, 1ups, Candy, Maxim Tomatoes)
    - All Big Switches
    - All Arenas

- Items
    - Consumable Pickups (Pep Drinks, 1ups, Maxim Tomatoes, Invincibility Candy)
        - Health items are not awarded immediately, but added to a "Bank". HP is automatically restored from the bank as you take damage.
        - Consumable items are single-use. If you quit and re-open the same save file on the same saved game, you will not receive items received during the last session (the HP bank also resets)
    - Star Rod Pieces - unlocks world Boss and next world
    - Unlock Copy Abilities 
    - Unlock Minigames (Bomb Rally, Air Grind, Quick Draw) and other bonus doors (Arena, Museum, Warp Station) for each world
        - NOTE: Doors that are NOT locked behind big switches in the vanilla game, ie the World 1 Museum, start as locked. All possible doors are shuffled in!
    - Vitality (Max HP Upgrades) - currently fixed at 3 upgrades with 3 Max HP to start, configurable in the options
        - Vitality pieces also affect the amount of HP you get from consumables. 

- Options
    - Variable number of existing and required Star Rod Pieces
    - Variable starting health and number of health upgrades
    - Start with all Copy Abilities and/or bonus doors unlocked, if desired
    - Toggle obscure/difficult tricks in location logic
    - Skip Bosses with the Warp Star Station and play Worlds out of order
    - Death Link!

## Features Planned To be Implemented
- Enemy ability shuffle

## Speculative Features

- Locations
    - Win minigames in specific worlds
- Items
    - Unlock individual levels (complicates ability logic)
- Kirby Palette changer (implemented in other randomizers of the game)
- Level and/or World Shuffle (complicates ability logic)
- Option to play as Meta Knight (Kirby still plays the final boss? Stop at Dedede?)
- Trap items (Sleep Trap, Explosion Trap...)
- Energy Link Support
- On-Screen AP Text (via either the nightmare defeated story narration or the label that appears at the top of the screen in each overworld lobby) (maybe the credits too??)

## Known Bugs and Issues

- The game may crash at the GBA BIOS. Set Bizhawk to skip the BIOS if this is a problem for you.
- Getting grabbed by certain midbosses with invincibility active may still hurt Kirby (and can make the invincibility theme play until the next room)
- The interaction of savestates and the various client-dependent game interactions is completely unknown -- use save states at your own risk!

## Latest Updates (See Releases for Full Changelog)

- 10/7/26: 
    - Added Death Link!
    - Added Overworld door color manipulation to indicate completion (flashing red if a level has unchecked locations, yellow for full clear)
    - Items have their vanilla effects when collected a second time after a reset, to help with replaying levels. 
    - Added the "Kirby actionable" IWRAM flag to client and ASM actions (will help prevent crashes, probably)
    - Fixed the starting vitality option not working and defaulting to 3
- 10/8/26:
    - Fixed bug in hijacked healing routine where the Kirby "actionable" flag wasn't being reset
- 10/14/26:
    - Added client "starrod" and "abilities" command
    - Updated docs with BIOS crash note, poptracker links
    - Fixed client not receiving starting inventory
    - Added Warp Station skips to Options, Tests, and gen logic (no client yet though)
- 10/21/26
    - Updated Logic for Crash lighting fuses and 7-5 Cannon with Burning
    - Added additional "hp" and "doors" commands
    - Added Warp Station skips to client (tested)
    - Some function-based abstraction/reformatting of client.py
- 10/23/26
    - Final prep for 0.0.2 release
    - Fixed bug where "locked door names" was being initialized as a list and not a set
    - Fixed Warp Station Skips + Bonus Doors option putting (nearly) entire game in sphere 1 (probably)
- 11/2/26
    - Begin building enemy ability shuffle (rules need finalizing, no patching yet)
    - Fix UFO logic for 2-3 1up
    - Updated 7-5 Cannon logic again to require Fire AND Burning on normal logic (so the Player can use their preference)
- 11/30/26
    - Confirm AP 0.6.8 compatiblity 
    - Finish enemy ability shuffle rules, confirm stable generation
    - Add ability-less 4-4 wheel race to advanced logic
    - Add writing of randomized ability table to spoiler log
- 12/1/26
    - Begin Ability Shuffle Testing
    - Add Ability Plando Option for Ability Shuffle Testing
    - Fix Advanced Logic Test #4
- 12/2/26
    - Continue debugging Ability Shuffle and Ability Shuffle tests
- 12/3/26
    - Complete Debugging for Ability Shuffle Logic.
- 12/7/26
    - Add at-gen / at-patch token writing for ability shuffle. QA to follow. 


## Credits and Shout-Outs

- Thanks to the RetroAchievements community for getting me started with their RAM map documentation
- Thanks to aquova and their [KNDL-Rando Repo](https://github.com/Aquova/KNDL-Rando) for additional RAM mapping and initial draft of an ability-locking system. 
- Thanks to fellow GBA APWorld devs brodieberger ([Mega Man Zero 3](https://github.com/brodieberger/MMZero3Archipelago)) and lilDavid ([Wario Land 4](https://github.com/lilDavid/Archipelago-Wario-Land-4)). Many structures and concepts from their code were studied and utilized in this project.
- Thanks to the Kirby Wiki for listing out the enemies in each and every level, with KA vs KNiDL differences! 