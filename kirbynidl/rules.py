from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .world import KirbyNIDLWorld
#See locations for explanation of this boilerplate
from .locations import LOCATION_TABLE_READABLE
from .regions import WORLD_NAMES_INDEXED, ENEMY_LIST_RENEWABLE, ENEMY_LIST_INDEXED
from .client import ABILITY_LIST_INDEXED

from BaseClasses import CollectionState
from worlds.generic.Rules import add_rule, set_rule

import copy

#Table of abilities mapped to the earliest world they can be obtained in the vanilla game
# ABILITY_AVAILABILITY_TABLE = {
#     'Beam' : 1,
#     'Spark' : 1,
#     'Fire' : 1,
#     'Cutter' : 1,
#     'Burning' : 1,
#     'Sword' : 1,
#     'Freeze' : 1,
#     'Needle' : 1,
#     'Crash' : 1,
#     'Laser' : 2,
#     'Hi-Jump' : 2,
#     'Parasol' : 2,
#     'Stone' : 2,
#     'Tornado' : 2,
#     'Wheel' : 2,
#     'Backdrop' : 3,
#     'Hammer' : 3,
#     'Ice' : 3,
#     'Ball' : 4,
#     'Throw' : 4
# }

ABILITIES_IN_ALL_WORLDS = set(['Fire','Spark','Cutter','Sword','Burning','Beam','Crash'])
#If ability in ABILITIES_IN_ALL_WORLDS or ABILITY_AVAILABILITY_TABLE[ability] == 1

#List of abilities in each world, indexed to each world, ie 'Laser' in ABILITIES_IN_WORLD[1] -> True
ABILITIES_IN_WORLD = [
    set(['Fire','Spark','Cutter','Sword','Burning','Beam','Crash','Needle','Freeze']),
    set(['Fire','Spark','Cutter','Sword','Burning','Beam','Crash','Laser','Wheel','Parasol','Needle','Hi-Jump','Stone','Tornado']), #Also freeze, but only in the arena. A fact irrelevent unless we do world shuffle
    set(['Fire','Spark','Cutter','Sword','Burning','Beam','Crash','Laser','Wheel','Hammer','Parasol','Needle','Ice','Freeze','Hi-Jump','Stone']),
    set(['Fire','Spark','Cutter','Sword','Burning','Beam','Crash','Laser','Wheel','Parasol','Freeze','Stone','Tornado','Throw']),
    set(['Fire','Spark','Cutter','Sword','Burning','Beam','Crash','Parasol','Laser','Stone','Hammer','Wheel','Hi-Jump','Needle','Ice']),
    set(['Fire','Spark','Cutter','Sword','Burning','Beam','Crash','Parasol','Laser','Stone','Hammer','Hi-Jump','Needle','Ice','Freeze','Tornado','Throw']),
    set(['Fire','Spark','Cutter','Sword','Burning','Beam','Crash','Parasol','Laser','Stone','Hammer','Wheel','Freeze','Tornado','Throw'])
]

#Similar to above. Only relevant for Tornado (W5) and Wheel (W6) at this point
# ABILITIES_IN_MUSEUM = [
#     set(['Sword']),
#     set(['Laser','Fire']),
#     set(['Hi-Jump']),
#     set(['Sleep','Ball']),
#     set(['Stone','Tornado']),
#     set(['Wheel']),
#     set([])
# ]

ENEMIES_63 = ['Poppy Bros. Jr.','Sir Kibble','Sword Knight','Laser Ball','Hot Head']
MIDBOSS_PROJECTILES = ['Poppy Bros. Sr. Bomb','Mr. Frosty Ice Block','Drop Star','Grand Wheelie Wheelie','Bugzzy Ladybug','Bonkers Coconut','Phan Phan Apple','Mr. Tick-Tock Note']

# In order for AP to generate an item layout that is actually possible for the player to complete,
# we need to define rules for our Entrances and Locations.
# NOTE: Regions do not have rules, the Entrances connecting them do!
def set_all_rules(world: KirbyNIDLWorld) -> None:
    #Or, we would set entrance rules, if we didn't set them all (the door key rules) back in regions.py
    #If we were to define entrance rules, it would look like this:
    ## entrance = world.get_entrance("entrance_name")
    ## set_rule(entrance,some_function_callable_with_state)
    #set_all_entrance_rules(world)
    set_all_location_rules(world)
    set_completion_condition(world)

def set_all_location_rules(world: KirbyNIDLWorld) -> None:
    #Location rules will be run thousands or millions of time in a gen, so this is the ONE part of the code that
    #should be as optimized as possible. This means, put as little logic in the rule itself as possible (mainly, this means
    #evaluating conditions involving player options OUTSIDE the rule)
    # Using lambdas with boolean logic combos of state.has and state.has_all is standard
    #you can also AND rules together via add_rule(location,rule) once one rule is set, but this is actually slower and not recommended

    #If enemy ability shuffle is ON, grab the enemy ability map from the world object and randomize it
    if world.options.ability_shuffle:
        #to start, set every ability in the map to "Unassigned"
        for e in world.enemy_ability_map:
             world.enemy_ability_map[e][0] = 'Unassigned'

        #Rule 0: Cool Spook will always be Light
        world.enemy_ability_map['Cool Spook'][0] = 'Light'

        #Rule 1: For the sake of the 6-3 big switch, at least one of the following enemies must have Laser OR UFO assigned.
        #If one of the enemies has been plando'd already to either ability, skip this step.
        ability_63 = 'Unassigned'
        enemy_63 = None
        enemy_63_satisfied = False 
        for enemy in ENEMIES_63:
             if enemy in world.options.ability_plando.keys() and (world.options.ability_plando[enemy] == 'Laser' or world.options.ability_plando[enemy] == 'UFO'):
                  enemy_63 = enemy
                  ability_63 = world.options.ability_plando[enemy]
                  enemy_63_satisfied = True
                  break
        if not enemy_63_satisfied:
                #If any of the enemies have been plando'd to something else, skip them.
                enemies_63_free = copy.copy(ENEMIES_63)
                for enemy in ENEMIES_63:
                        if enemy in world.options.ability_plando.keys():
                                enemies_63_free.remove(enemy)
                #Pick one available enemy to assingn Laser or UFO
                if enemies_63_free:
                        ability_63 = world.random.choice(['Laser','UFO'])
                        enemy_63 = world.random.choice(enemies_63_free)
                        world.enemy_ability_map[enemy_63][0] = ability_63

        #Rule -1: Since the 5-5 Cannon is possible with Burning alone, you can always bring burning to the room. No restrictions
        #Rule 2: Every ability, including None, must appear at least once in the renewable sources
        renewable_abilities_remaining = copy.copy(ABILITY_LIST_INDEXED)
        renewable_enemies = copy.copy(ENEMY_LIST_RENEWABLE)
        renewable_abilities_remaining.remove('Light') #Rule 0
        ##renewable_abilities.remove('UFO') #UFO may not be a renewable ability, but it should still show up somewhere
        if ability_63 == 'Laser':
             renewable_abilities_remaining.remove('Laser') #All enemies in the 6-3 choice were themselves renewable, so Laser is already assigned
        elif ability_63 == 'UFO':
             renewable_abilities_remaining.remove('UFO') #Ditto for UFO
        if enemy_63:
                renewable_enemies.remove(enemy_63) #Already assigned to the enemy chosen for 6-3
        #Also remove any renewable enemies or abilities involved in the ability plando, which comes later
        for (enemy, ability) in world.options.ability_plando.items():
                if enemy in renewable_enemies:
                        renewable_enemies.remove(enemy)
                if ability in renewable_abilities_remaining and enemy in ENEMY_LIST_RENEWABLE:
                        renewable_abilities_remaining.remove(ability)

        #Rando done HERE
        if len(renewable_abilities_remaining) > len(renewable_enemies):
              raise Exception('No remaining renewable enemy slots to Assign abilities in KNiDL!\nIs the Plando too restrictive?') 
        init_renewable_enemies =  world.random.sample(renewable_enemies,k=len(renewable_abilities_remaining)) #Pick one enemy for each remaining ability
        for e,a in zip(init_renewable_enemies,renewable_abilities_remaining):
             world.enemy_ability_map[e][0] = a
        #EXCEPTION: Crash is not renewable if it's on a Midboss projectile. If it was assigned to midboss projectile, pick something else and swap
        for e in world.enemy_ability_map.keys():
                if world.enemy_ability_map[e][0] == 'Crash' and e in MIDBOSS_PROJECTILES:
                        crash_replacement_enemy = world.random.choice(init_renewable_enemies)
                        while crash_replacement_enemy in MIDBOSS_PROJECTILES:
                                crash_replacement_enemy = world.random.choice(init_renewable_enemies)
                        replaced_crash_ability = world.enemy_ability_map[crash_replacement_enemy][0]
                        world.enemy_ability_map[crash_replacement_enemy][0] = 'Crash'
                        world.enemy_ability_map[e][0] = replaced_crash_ability
                
        #Now, with each ability guaranteed to exist once, find all the remaining unassigned slots and pick something random for them (that's not Lihjy). This includes non-renewable Boss stuff
        rando_abilities = copy.copy(ABILITY_LIST_INDEXED)
        rando_abilities.remove('Light')
        for e in world.enemy_ability_map:
             if world.enemy_ability_map[e][0] == 'Unassigned':
                world.enemy_ability_map[e][0] = world.random.choice(rando_abilities)

        #Regardless if shuffle was on, perform the Ability Plando
        if world.options.ability_plando:
                #Do the Plando
                for (enemy, ability) in world.options.ability_plando.items():
                        if enemy == 'Cool Spook':
                                raise Exception(f"Enemy {enemy} cannot be Plando'd in KNiDL!")
                        if not enemy in ENEMY_LIST_INDEXED:
                                raise Exception(f'Enemy "{enemy}" is not a valid KNiDL enemy name!')
                        if not ability in ABILITY_LIST_INDEXED:
                                raise Exception(f'Ability "{ability}" is not a valid KNiDL ability name!')
                        if ability == 'Light':
                                raise Exception("The Light Ability cannot be Plando'd in KNiDL!")
                        world.enemy_ability_map[enemy][0] = ability
                        # if enemy == 'Bonkers' and ability == 'Burning':
                        #       raise Exception(f'DEBUG: EAM {world.enemy_ability_map['Bonkers']}')

        #Finally, the entity/identity clause: certain enemy objects are the same enemy "character" and must share an ability to seem logical for the player
        world.enemy_ability_map['Poppy Bros. Jr. Roller (Apple)'][0] = world.enemy_ability_map['Poppy Bros. Jr.'][0]
        world.enemy_ability_map['Poppy Bros. Jr. Roller (Tomato)'][0] = world.enemy_ability_map['Poppy Bros. Jr.'][0]
        world.enemy_ability_map['Parasol Waddle Dee'][0] = world.enemy_ability_map['Parasol'][0]
        world.enemy_ability_map['Parasol Waddle Doo'][0] = world.enemy_ability_map['Parasol'][0]
        world.enemy_ability_map['Kracko Starman'][0] = world.enemy_ability_map['Starman'][0]

        #Check to see if the final config satisfies logical requirement for 6-3
        enemy_63_satisfied = False
        for enemy in ENEMIES_63:
                if world.enemy_ability_map[enemy][0] == 'Laser' or world.enemy_ability_map[enemy][0] == 'UFO':
                        enemy_63_satisfied = True
        if not enemy_63_satisfied:
                raise Exception('''
        Ability Plando logic requirements not satisfied!
        At least one of the following enemies must have Laser OR UFO:
        Poppy Bros. Jr., Sir Kibble, Sword Knight, Laser Ball, Hot Head
        ''')
        #Check to see if every ability appears once
        unfound_abilities = ['Fire', 'Spark','Cutter','Sword','Burning','Laser','Mike','Wheel','Hammer','Parasol','Sleep','Needle','Ice','Freeze','Hi-Jump',
                                'Beam','Stone','Ball','Tornado','Crash','Backdrop','Throw','UFO','None']
        for enemy in ENEMY_LIST_RENEWABLE:
                if world.enemy_ability_map[enemy][0] in unfound_abilities:
                        unfound_abilities.remove(world.enemy_ability_map[enemy][0])
        if not bool(unfound_abilities) == False: #Must be empty
                raise Exception(f'''
        Ability Plando accessibility requirement not satisfied!
        Every ability must appear from a renewable enemy at least once!
        DEBUG: Could not find abilities: {unfound_abilities}
        DEBUG: Final remaining renewable abilities to assign were {renewable_abilities_remaining}
        DEBUG: {world.enemy_ability_map}
                ''')


    #Regardless of whether it was shuffled, now create a dictionary of sets to help with the assignment, ie ability_enemy_map['Fire'] = set('Hot Head','Flamer')
    #This dictionary will still not contain non-renewable enemies (no ability_enemy_map['Fire'] -> Whispy Woods Apple)
    world.ability_enemy_map = dict()
    for ability in ABILITY_LIST_INDEXED:
        world.ability_enemy_map[ability] = set()
    for e in world.enemy_ability_map:
        if e in ENEMY_LIST_RENEWABLE:
                world.ability_enemy_map[world.enemy_ability_map[e][0]].add(e)


    #Some helper functions for abilities. Needed since you can have an ability unlocked, but not be able to reach a world where you can access it
    def can_use_ability(state, world, ability):
        #Short-circuit not having the ability unlocked
        if not state.has(ability, world.player):
                return False
        #For UFO, just check if it's unlocked
        if ability == 'UFO':
             return state.has('UFO',world.player)
        #Otherwise, true if you can reach any enemy, represented by a region, that has the ability
        return any([state.can_reach_region(e, world.player) for e in world.ability_enemy_map[ability]])
        
        # if ABILITY_AVAILABILITY_TABLE[ability] == 1 or ability in ABILITIES_IN_ALL_WORLDS:
        #         #W1 abilities are always available if unlocked. For abilities in all worlds, we can also short-circuit the logic
        #         return True
        # else:
        #         #Check if player has access to any world with ability
        #         can_access_world = False
        #         for i in range(7):
        #             if state.can_reach_region(WORLD_NAMES_INDEXED[i],world.player) and ability in ABILITIES_IN_WORLD[i]:
        #                 can_access_world = True
        #                 break
        #         if can_access_world:
        #                 return True
        #         #Check the niche cases of W5 Tornado and W6 Wheel via Museum. W2 Freeze via Arena would also be here, but that's a W1 ability
        #         if ability == 'Tornado' and state.has('Yogurt Yard Museum Key') and state.can_reach_region('Yogurt Yard'):
        #                 return True
        #         if ability == 'Wheel' and state.has('Orange Ocean Museum Key') and state.can_reach_region('Orange Ocean'):
        #                 return True

    def can_use_any_ability(state,world,ability_list):
        return any([can_use_ability(state,world,ability) for ability in ability_list])

    def can_pound_stake(state,world):
        return can_use_any_ability(state,world,('Stone','Hammer'))

    if world.options.advanced_logic:
        def can_light_fuse(state,world):
                return can_use_any_ability(state,world,('Fire','Burning','Laser','Crash'))
    else:
        def can_light_fuse(state,world):
                return can_use_any_ability(state,world,('Fire','Burning','Laser'))

    def can_destroy_metal_side(state,world):
        return can_use_any_ability(state, world,  ('Burning','Wheel','Hammer'))
    
    #Now, since the entrance rules handle all Star Rod Pieces, all we need to set is the logic for ability use
    #And also the boss checks, since those take place in world X, but require X Star Rod pieces
    #These follow a pattern, so we can do them systematically
    #Calculate the number of required pieces
    if world.options.req_pieces_prc == 0:
        req_pieces = world.options.req_pieces_num
    else:
        req_pieces = int(world.options.req_pieces_prc/100 * world.options.pieces_in_pool)
    if req_pieces > world.options.pieces_in_pool:
        raise Exception('Error in Star Rod Piece Options: number of required pieces cannot be greater than amount in pool')
    if req_pieces < 7:
        raise Exception('Error in Received Star Rod Piece Options: number of required pieces is less than 7 (percent set too low)')
    #Calculate the required pieces for each boss
    req_pieces_per_boss = int(req_pieces/7)
    for i, world_name in enumerate(WORLD_NAMES_INDEXED[:-1]):
        for loc_name in LOCATION_TABLE_READABLE.keys():
            if 'Boss' in loc_name and world_name in loc_name:
                req_pieces_i = req_pieces_per_boss*(i+1)
                set_rule(world.get_location(loc_name),
                        lambda state, rp=req_pieces_i: state.has("Star Rod Piece", world.player, rp) #see regions.py for explanation of the "rp" variable
                        )
                break
    #For all other location rules, there are no real patterns. So, everything will just be manual, I guess
    ### ###LEVEL PICKUP LOGIC

    ##WORLD 2
    set_rule(world.get_location("Ice Cream Island 3 - Tomato (UFO Room)"),
             lambda state, : can_use_any_ability(state, world,  (
                 'Beam','Spark','Burning','Sword','Freeze','Needle','Hi-Jump','Parasol','Hammer'
             )))

    ##2-3 CAVE CEILING
    if world.options.advanced_logic and not world.options.ability_shuffle: #Break ceiling. Can use UFO or Throw
        set_rule(world.get_location("Ice Cream Island 3 - 1up (Cave Ceiling Passage)"),
                        lambda state, : can_use_any_ability(state, world,  (
                                'Beam','Spark','Burning','Sword','Freeze','Needle','Hi-Jump','Parasol','Hammer','Wheel'
                        )) 
                        or state.has('UFO',world.player) and state.can_reach_location("Ice Cream Island 3 - Tomato (UFO Room)", world.player)
                        or can_use_ability(state, world, 'Throw')
                        )
    if not world.options.advanced_logic and not world.options.ability_shuffle: #Basic Logic Removes Throw as an option
        set_rule(world.get_location("Ice Cream Island 3 - 1up (Cave Ceiling Passage)"),
                        lambda state, : can_use_any_ability(state, world,  (
                                'Beam','Spark','Burning','Sword','Freeze','Needle','Hi-Jump','Parasol','Hammer','Wheel'
                        )) 
                        or state.has('UFO',world.player) and state.can_reach_location("Ice Cream Island 3 - Tomato (UFO Room)", world.player)
                        )
    if world.options.advanced_logic and world.options.ability_shuffle: #With ability shuffle, UFO is not garaunteed. Remove it
        set_rule(world.get_location("Ice Cream Island 3 - 1up (Cave Ceiling Passage)"),
                        lambda state, : can_use_any_ability(state, world,  (
                                'Beam','Spark','Burning','Sword','Freeze','Needle','Hi-Jump','Parasol','Hammer','Wheel'
                        )) 
                        or can_use_ability(state, world, 'Throw') 
                        )
    if not world.options.advanced_logic and world.options.ability_shuffle: #No UFO, No Throw
        set_rule(world.get_location("Ice Cream Island 3 - 1up (Cave Ceiling Passage)"),
                        lambda state, : can_use_any_ability(state, world,  (
                                'Beam','Spark','Burning','Sword','Freeze','Needle','Hi-Jump','Parasol','Hammer','Wheel'
                        ))
                        )               

    ##2-4 LASER ROOM
    if world.options.advanced_logic:    
        set_rule(world.get_location("Ice Cream Island 4 - Pep Drink (Laser Room 1)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Beam','Spark','Fire','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Ice','Throw'
                ))
                or can_use_ability(state,world,'Cutter')
                )
        set_rule(world.get_location("Ice Cream Island 4 - Pep Drink (Laser Room 2)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Beam','Spark','Fire','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Ice','Throw'
                ))
                or can_use_ability(state,world,'Cutter')
        )
        set_rule(world.get_location("Ice Cream Island 4 - Pep Drink (Laser Room 3)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Beam','Spark','Fire','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Ice','Throw'
                ))
                or can_use_ability(state,world,'Cutter')
                )
    else:
        set_rule(world.get_location("Ice Cream Island 4 - Pep Drink (Laser Room 1)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Beam','Spark','Fire','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Ice','Throw'
                )))
        set_rule(world.get_location("Ice Cream Island 4 - Pep Drink (Laser Room 2)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Beam','Spark','Fire','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Ice','Throw'
                )))
        set_rule(world.get_location("Ice Cream Island 4 - Pep Drink (Laser Room 3)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Beam','Spark','Fire','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Ice','Throw'
                )))
    set_rule(world.get_location("Ice Cream Island 4 - 1up (Laser Room 4)"),
            lambda state, : can_use_any_ability(state, world,  (
                'Beam','Spark','Fire','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Ice','Throw','Wheel'
            )))

    ##2-5 Metal Block Room
    if not world.options.advanced_logic: #following checks can be obtained with no abilities by use of double star. So, rules for basic logic only
        set_rule(world.get_location("Ice Cream Island 5 - 1up (Metal Blocks 1)"),
                lambda state, : can_destroy_metal_side(state,world)
                or can_use_ability(state,world,'Throw')
                )
        set_rule(world.get_location("Ice Cream Island 5 - 1up (Metal Blocks 2)"),
                lambda state, : can_destroy_metal_side(state,world)
                or can_use_ability(state,world,'Throw')
                )
    if world.options.advanced_logic:
        set_rule(world.get_location("Ice Cream Island 5 - 1up (Gordo Guarded)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Burning','Tornado','Wheel'
                )))
    else:
        set_rule(world.get_location("Ice Cream Island 5 - 1up (Gordo Guarded)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Burning','Tornado'
                )))

    ###WORLD 3
    set_rule(world.get_location("Butter Building 5 - Tomato (Stake Room 1)"),
            lambda state, : can_pound_stake(state,world))
    set_rule(world.get_location("Butter Building 5 - 1up (Stake Room 2)"),
            lambda state, : can_pound_stake(state,world))

    ###WORLD 4
    set_rule(world.get_location("Grape Garden 3 - 1up (Cannon Reward)"),
            lambda state, : can_light_fuse(state,world))
    if not world.options.advanced_logic: #You can not blow up the bomb and get it by inhaling. However, this is unintuitive. 
        set_rule(world.get_location("Grape Garden 4 - 1up (Wheel Race)"),
                lambda state, : can_use_ability(state, world,  'Wheel'))
    set_rule(world.get_location("Grape Garden 5 - 1up (Burning Room Bottom)"),
            lambda state, : can_use_ability(state, world,  'Burning'))
    set_rule(world.get_location("Grape Garden 6 - 1up (Stake Room)"),
            lambda state, : can_pound_stake(state,world))

    ###WORLD 5
    set_rule(world.get_location("Yogurt Yard 3 - Tomato (Stake Room Left)"),
            lambda state, : can_pound_stake(state,world))
    set_rule(world.get_location("Yogurt Yard 3 - 1up (Stake Room Right)"),
            lambda state, : can_pound_stake(state,world))

    ##5-4 Spike Tunnel. Advanced Logic adds Tornado
    if world.options.advanced_logic:
        set_rule(world.get_location("Yogurt Yard 4 - 1up (Spike Tunnel)"),
                lambda state, : can_use_any_ability(state, world,  ('Burning','Tornado')))
    else:
        set_rule(world.get_location("Yogurt Yard 4 - 1up (Spike Tunnel)"),
                lambda state, : can_use_ability(state, world,  'Burning'))
        
    set_rule(world.get_location("Yogurt Yard 6 - 1up (Big Switch Room Left)"),
            lambda state, : can_use_ability(state, world,  'Hammer'))

    ###WORLD 6
    set_rule(world.get_location("Orange Ocean 1 - 1up (Metal Blocks)"),
            lambda state, : can_destroy_metal_side(state,world)
            or can_use_ability(state,world,'Throw')
            )

    ##6-3 Big Switch Area
    if not world.options.advanced_logic: #Double Star to break the metal blocks on Advanced Logic makes these all free without abilities
        set_rule(world.get_location("Orange Ocean 3 - Pep Drink (Bonkers Room)"),
                lambda state, : can_destroy_metal_side(state,world)
                or can_use_ability(state,world,'Throw')
                )
        set_rule(world.get_location("Orange Ocean 3 - 1up (Man Overboard!)"),
                lambda state, : can_destroy_metal_side(state,world)
                or can_use_ability(state,world,'Throw')
                )
        set_rule(world.get_location("Orange Ocean 3 - Tomato (Laser Ball Room)"),
                lambda state, : can_destroy_metal_side(state,world)
                or can_use_ability(state,world,'Throw')
                )
        
    set_rule(world.get_location("Orange Ocean 4 - 1up (Beam Bomb Block 1)"),
            lambda state, : can_use_ability(state, world,  'Beam'))
    set_rule(world.get_location("Orange Ocean 4 - 1up (Beam Bomb Block 2)"),
            lambda state, : can_use_ability(state, world,  'Beam'))
    set_rule(world.get_location("Orange Ocean 4 - 1up (Beam Bomb Block 3)"),
            lambda state, : can_use_ability(state, world,  'Beam'))

    ##6-6 Metal Blocks
    if not world.options.advanced_logic and not world.options.ability_shuffle: #On advanced logic, double star to break the metal blocks, free with no abilities
        set_rule(world.get_location("Orange Ocean 6 - 1up (Upper Path Metal Blocks)"),
                lambda state, : can_destroy_metal_side(state,world)
                or state.has('UFO',world.player)
                )
    if not world.options.advanced_logic and world.options.ability_shuffle: #Ability shuffle removes option to use UFO
        set_rule(world.get_location("Orange Ocean 6 - 1up (Upper Path Metal Blocks)"),
                lambda state, : can_destroy_metal_side(state,world)
                )

    ###WORLD 7

    ##7-1 Laser Room
    if world.options.advanced_logic: #advanced logic enables cutter and wheel
        set_rule(world.get_location("Rainbow Resort 1 - 1up (Laser Room)"),
                lambda state, : can_use_any_ability(state, world,  (
                        'Beam','Spark','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Throw','Cutter','Wheel'
                )))
    else:
        set_rule(world.get_location("Rainbow Resort 1 - 1up (Laser Room)"),
                   lambda state, : can_use_any_ability(state, world,  (
                           'Beam','Spark','Burning','Sword','Freeze','Needle','Laser','Hi-Jump','Parasol','Hammer','Throw'
                   )))
        
    ##7-5 Cannon:  
    if not world.options.advanced_logic: #On base logic, Fire AND Burning; player can use whichever they're best at.
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 1)"),
                lambda state, : can_use_ability(state, world,  'Fire') and can_use_ability(state, world,  'Burning'))
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 2)"),
                lambda state, : can_use_ability(state, world,  'Fire') and can_use_ability(state, world,  'Burning'))
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 3)"),
                lambda state, : can_use_ability(state, world,  'Fire') and can_use_ability(state, world,  'Burning'))
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 4)"),
                lambda state, : can_use_ability(state, world,  'Fire') and can_use_ability(state, world,  'Burning'))
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 5)"),
                lambda state, : can_use_ability(state, world,  'Fire') and can_use_ability(state, world,  'Burning'))
    else: #On Advanced, assumed to be able to use fire OR Burning, or even Crash
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 1)"),
                lambda state, : can_use_any_ability(state, world, ('Fire','Crash','Burning')))
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 2)"),
                lambda state, : can_use_any_ability(state, world, ('Fire','Crash','Burning')))
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 3)"),
                lambda state, : can_use_any_ability(state, world, ('Fire','Crash','Burning')))
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 4)"),
                lambda state, : can_use_any_ability(state, world, ('Fire','Crash','Burning')))
        set_rule(world.get_location("Rainbow Resort 5 - 1up (Cannon Reward 5)"),
                lambda state, : can_use_any_ability(state, world, ('Fire','Crash','Burning')))




    ### ###BIG SWITCH LOGIC

    ###WORLD 4
    #Light is never shuffled, this rule is always true
    set_rule(world.get_location("Grape Garden 6 - Big Switch"),
        lambda state, : state.has("Light", world.player)
        )

    ###WORLD 5
    ##5-5 Cannon
    if world.options.advanced_logic and not world.options.ability_shuffle:
        set_rule(world.get_location("Yogurt Yard 5 - Big Switch"),
                lambda state, : 
                #Condition 1: any fuse lighter (that's not Crash) and Hi-Jump
                (can_use_any_ability(state, world, ('Fire','Laser')) and can_use_ability(state, world, 'Hi-Jump')
                ) or
                #Condition 2: Burning
                (can_use_ability(state, world, 'Burning')
                ) or
                #Condition 3: Any of a set of abilities that can break the blocks and Fire. Advanced allows parasol, which is fairly tricky
                (can_use_ability(state,world,'Fire') and can_use_any_ability(state,world,(
                        'Spark','Sword','Freeze','Needle','Hammer','Throw','Parasol'
                ))
                )
        )
    elif not world.options.advanced_logic and not world.options.ability_shuffle: #Basic Logic removes Parasol to break the blocks
        set_rule(world.get_location("Yogurt Yard 5 - Big Switch"),
                lambda state, : 
                (can_use_any_ability(state, world, ('Fire','Laser')) and can_use_ability(state, world, 'Hi-Jump')
                ) or
                (can_use_ability(state, world, 'Burning')
                ) or
                (can_use_ability(state,world,'Fire') and can_use_any_ability(state,world,(
                        'Spark','Sword','Freeze','Needle','Hammer','Throw'
                ))
                )
        )
    elif world.options.ability_shuffle:
        if not world.options.advanced_logic:
                #Case 1. A fuse lighter is on the Hot Head. Bring in a block breaker, clear the blocks, then use the Hot Head's ability. Note that in ALL cases, burning access is a valid rule
                if world.enemy_ability_map['Hot Head'][0] in ('Fire','Laser','UFO'):
                        set_rule(world.get_location("Yogurt Yard 5 - Big Switch"),
                                lambda state, : 
                                (can_use_ability(state, world, 'Burning')
                                ) or
                                (can_use_ability(state,world,world.enemy_ability_map['Hot Head'][0]) and can_use_any_ability(state,world,(
                                        'Spark','Sword','Freeze','Needle','Hammer','Throw'
                                ))
                                )
                        )
                #Case 2. Hi-Jump is in the room. Use a fuse lighter and then Hi-Jump to quickly get to the cannon
                elif world.enemy_ability_map['Hot Head'][0] == 'Hi-Jump' or world.enemy_ability_map['Starman'][0] == 'Hi-Jump':
                        set_rule(world.get_location("Yogurt Yard 5 - Big Switch"),
                                lambda state, : 
                                (can_use_ability(state, world, 'Burning')
                                ) or
                                (can_use_ability(state,world,'Hi-Jump') and can_use_any_ability(state,world,(
                                        'Fire','Laser'
                                ))
                                )
                        )
                #Case 3. Neither a fuse lighter nor Hi-Jump in the room; you must use burning
                else:
                     set_rule(world.get_location("Yogurt Yard 5 - Big Switch"), lambda state, : can_use_ability(state, world,  'Burning'))
                     
        if world.options.advanced_logic: #Advanced Logic adds Parasol as a Block Breaker, Crash as fuse lighter
                if world.enemy_ability_map['Hot Head'][0] in ('Fire','Laser','Crash','UFO'):
                        set_rule(world.get_location("Yogurt Yard 5 - Big Switch"),
                                lambda state, : 
                                (can_use_ability(state, world, 'Burning')
                                ) or
                                (can_use_ability(state,world,world.enemy_ability_map['Hot Head'][0]) and can_use_any_ability(state,world,(
                                        'Spark','Sword','Freeze','Needle','Hammer','Throw','Parasol'
                                ))
                                )
                        )
                elif world.enemy_ability_map['Hot Head'][0] == 'Hi-Jump' or world.enemy_ability_map['Starman'][0] == 'Hi-Jump':
                        set_rule(world.get_location("Yogurt Yard 5 - Big Switch"),
                                lambda state, : 
                                (can_use_ability(state, world, 'Burning')
                                ) or
                                (can_use_ability(state,world,'Hi-Jump') and can_use_any_ability(state,world,(
                                        'Fire','Laser'
                                ))
                                )
                        )
                else:
                     set_rule(world.get_location("Yogurt Yard 5 - Big Switch"), lambda state, : can_use_ability(state, world,  'Burning'))

    ##5-6 Big Switch. 
    #Can use UFO OR Hammer if ability shuffle is on and UFO is in the level
    if world.options.ability_shuffle and world.ability_enemy_map['UFO'].intersection(set(['Waddle Dee','Wheelie','Rocky','Blade Knight'])):
        set_rule(world.get_location("Yogurt Yard 6 - Big Switch"),
                lambda state, : can_use_any_ability(state, world,  ('Hammer','UFO')))      
    else:
        set_rule(world.get_location("Yogurt Yard 6 - Big Switch"),
                lambda state, : can_use_ability(state, world,  'Hammer'))

    ###WORLD 6
    if not world.options.advanced_logic:
        set_rule(world.get_location("Orange Ocean 1 - Big Switch"), #Break metal block below
                lambda state, : can_use_any_ability(state, world,  ('Wheel','Hammer','Stone')))
    else:
        set_rule(world.get_location("Orange Ocean 1 - Big Switch"), #Advanced logic adds Throw
                lambda state, : can_use_any_ability(state, world,  ('Wheel','Hammer','Stone','Throw')))
        
    set_rule(world.get_location("Orange Ocean 2 - Big Switch"),
        lambda state, : can_pound_stake(state,world))

    ##6-3 Laser Room.
    if not world.options.ability_shuffle:
        if world.options.advanced_logic:
                set_rule(world.get_location("Orange Ocean 3 - Big Switch"),
                        lambda state, : can_use_ability(state, world,  'Laser'))
        else:
                set_rule(world.get_location("Orange Ocean 3 - Big Switch"),
                        lambda state, : can_use_ability(state, world,  'Laser') 
                        and (
                                can_destroy_metal_side(state,world)
                                or can_use_ability(state,world,'Throw')
                        ))
    else:
        if world.options.advanced_logic: #simpler case: UFO from anywhere in the level (ish) or Laser from inside the metal blocks
                can_find_ufo_63 = bool(world.ability_enemy_map['UFO'].intersection(
                     set(['Sparky','Flamer','Waddle Dee','Bonkers','Bonkers Coconut','Drop Star','Poppy Bros. Jr.','Slippy','Coner','Kabu','Glunk','Sir Kibble','Sword Knight','Hot Head','Laser Ball'])
                ))
                can_find_laser_63 = bool(world.ability_enemy_map['Laser'].intersection(
                     set(['Poppy Bros. Jr.','Sir Kibble','Sword Knight','Hot Head','Laser Ball'])
                ))
                set_rule(world.get_location("Orange Ocean 3 - Big Switch"),
                        lambda state, : can_find_laser_63 and can_use_ability(state, world, 'Laser') 
                        or can_find_ufo_63 and can_use_ability(state,world,'UFO'))
        else: #harder case: UFO from outside the metal block area, OR metal side/throw to open it, then Laser from the inside
                can_find_ufo_63_outside = bool(world.ability_enemy_map['UFO'].intersection(
                     set(['Sparky','Flamer','Waddle Dee','Bonkers','Bonkers Coconut','Drop Star','Poppy Bros. Jr.','Slippy','Coner','Kabu','Glunk'])
                ))
                can_find_laser_63_inside = bool(world.ability_enemy_map['Laser'].intersection(
                     set(['Poppy Bros. Jr.','Sir Kibble','Sword Knight','Hot Head','Laser Ball'])
                ))
                can_find_ufo_63_inside = bool(world.ability_enemy_map['UFO'].intersection(
                     set(['Poppy Bros. Jr.','Sir Kibble','Sword Knight','Hot Head','Laser Ball'])
                ))
                set_rule(world.get_location("Orange Ocean 3 - Big Switch"),
                        lambda state, : can_find_ufo_63_outside and can_use_ability(state, world, 'UFO') 
                        or (can_destroy_metal_side(state,world) or can_use_ability(state,world,'Throw')) and (
                             can_find_ufo_63_inside and can_use_ability(state, world, 'UFO') or
                             can_find_laser_63_inside and can_use_ability(state, world, 'Laser')
                        )
                )
         
         
    set_rule(world.get_location("Orange Ocean 5 - Big Switch"),
                lambda state, : can_light_fuse(state,world))

    ##6-6 Metal Blocks. Can use UFO if UFO is in the level
    if not world.options.ability_shuffle:
        if world.options.advanced_logic:
                set_rule(world.get_location("Orange Ocean 6 - Big Switch"), #Break metal block over gap
                                lambda state, : can_use_any_ability(state,world,('Burning','Wheel','Hammer'))
                                or state.has("UFO", world.player)
                        )
        else:
                set_rule(world.get_location("Orange Ocean 6 - Big Switch"), 
                                lambda state, : can_use_ability(state,world,'Burning')
                                or state.has("UFO", world.player)
                        )
    else: 
        can_find_ufo_66 = bool(world.ability_enemy_map['UFO'].intersection(
                     set(['Waddle Dee','Waddle Doo','Sparky','Pengy','Blade Knight','UFO','Cappy Cap','Capless Cappy'])
                ))
        if world.options.advanced_logic:
                set_rule(world.get_location("Orange Ocean 6 - Big Switch"), 
                        lambda state, : can_use_any_ability(state,world,('Burning','Wheel','Hammer'))
                        or (can_find_ufo_66 and state.has("UFO", world.player))
                )
        else:
                set_rule(world.get_location("Orange Ocean 6 - Big Switch"), 
                        lambda state, : can_use_ability(state,world,'Burning')
                        or (can_find_ufo_66 and state.has("UFO", world.player))
                )
              
    
    set_rule(world.get_location("Rainbow Resort 1 - Big Switch"), #Break rock blocks on ceiling, THEN side metal in same room.
                lambda state, : can_use_ability(state,world,'Hammer') or can_use_ability(state,world,'Burning'))


    ##Arenas Logic
    for w in WORLD_NAMES_INDEXED[1:-1]: #only worlds 2-6 have Arenas
        set_rule(world.get_location(f"{w} - Arena Clear"),
                lambda state, wn=w: state.has(f'{wn} Arena Key', world.player))

    
    #Also set the rule for the victory event
    set_rule(world.get_location("The Fountain of Dreams - Nightmare"),
              lambda state, rp=req_pieces: state.has("Star Rod Piece", world.player, rp)
              )

# Finally, we need to set a completion condition for our world, defining what the player needs to win the game.
# This would be the minimum requirements to beat the final boss, but it's a little cleaner to use a "victory event"
def set_completion_condition(world: KirbyNIDLWorld) -> None:
    world.multiworld.completion_condition[world.player] = lambda state: state.has("Victory", world.player)