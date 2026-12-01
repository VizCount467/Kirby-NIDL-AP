from .bases import KNIDLTestBase
from ..regions import ENEMY_LIST_RENEWABLE, ENEMY_LIST_INDEXED

class Test_Ability_Shuffle(KNIDLTestBase):
    #Inside of a Test Class, we can set whatever world options. Options unspecified will use their default values
    options = {
        'pieces_in_pool': 7,
        'req_pieces_num' : 7,
        'req_pieces_prc' : 0,
        'advanced_logic' : False,
        'enemy_ability_shuffle' : True
    }

    def test_basic_abilities(self) -> None:
        with self.subTest('Test using abilities to access locations with shuffle on'):
            for _ in range(7):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock all worlds
            loc = self.world.get_location("Grape Garden 5 - 1up (Burning Room Bottom)")
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Burning'))
            self.assertTrue(loc.can_reach(self.multiworld.state))

    def test_ufo_logic(self) -> None:
        with self.subTest('Test using UFO if UFO is accessible in a given stage (for certain locations)'):
            for _ in range(7):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock all worlds
            loc = self.world.get_location("Orange Ocean 6 - Big Switch")
            self.world.enemy_ability_map['Pengy'][0] = 'UFO' #Force UFO to be on the Pengy
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('UFO'))
            self.assertTrue(loc.can_reach(self.multiworld.state))

    def test_55_cannon_0(self) -> None:
        with self.subTest('Test 5-5 Cannon Logic. Option 0 : Use Burning alone'):
            for _ in range(7):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock all worlds
            loc = self.world.get_location("Yogurt Yard 5 - Big Switch")
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Burning'))
            self.assertTrue(loc.can_reach(self.multiworld.state))

    def test_55_cannon_1(self) -> None:
        with self.subTest('Test 5-5 Cannon Logic. Option 1 : Break the blocks, then use the Hot Head ability to light the fuse'):
            for _ in range(7):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock all worlds
            loc = self.world.get_location("Yogurt Yard 5 - Big Switch")
            self.world.enemy_ability_map['Hot Head'][0] = 'Laser' #Force Laser on the Hot Head
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Laser'))
            self.collect(self.get_item_by_name('Spark'))
            self.assertTrue(loc.can_reach(self.multiworld.state))

    def test_55_cannon_2(self) -> None:
        with self.subTest('Test 5-5 Cannon Logic. Option 2 : Light the fuse, then use Hi-Jump in the room for the blocks'):
            for _ in range(7):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock all worlds
            loc = self.world.get_location("Yogurt Yard 5 - Big Switch")
            self.world.enemy_ability_map['Hot Head'][0] = 'Hi-Jump' #Force Hi-Jump on the Hot Head
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Hi-Jump'))
            self.collect(self.get_item_by_name('Fire'))
            self.assertTrue(loc.can_reach(self.multiworld.state))

    def test_63_cannon_0(self) -> None:
        with self.subTest('Test 6-3 Cannon Logic. Option 0: Use UFO from an enemy outside'):
            for _ in range(7):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock all worlds
            loc = self.world.get_location("Orange Ocean 6 - Big Switch")
            self.world.enemy_ability_map['Glunk'][0] = 'UFO' #Force UFO on Glunk
            for e in ('Poppy Bros. Jr.','Sir Kibble','Sword Knight','Hot Head','Laser Ball'):
                self.world.enemy_ability_map[e][0] = 'None' #Ensure no other possibilities
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('UFO'))
            self.assertTrue(loc.can_reach(self.multiworld.state))

    def test_63_cannon_1a(self) -> None:
        with self.subTest('Test 6-3 Cannon Logic. Option 1a: Use Laser from an enemy inside'):
            for _ in range(7):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock all worlds
            loc = self.world.get_location("Orange Ocean 6 - Big Switch")
            self.world.enemy_ability_map['Sir Kibble'][0] = 'Laser' #Force Laser on Kibble
            for e in ('Poppy Bros. Jr.','Sword Knight','Hot Head','Laser Ball'):
                self.world.enemy_ability_map[e][0] = 'None' #Ensure no other possibilities
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Laser'))
            self.collect(self.get_item_by_name('Hammer')) #to get through the blocks
            self.assertTrue(loc.can_reach(self.multiworld.state))

    def test_63_cannon_1b(self) -> None:
        with self.subTest('Test 6-3 Cannon Logic. Option 1b: Use UFO from an enemy inside'):
            for _ in range(7):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock all worlds
            loc = self.world.get_location("Orange Ocean 6 - Big Switch")
            self.world.enemy_ability_map['Sir Kibble'][0] = 'UFO' #Force Laser on Kibble
            for e in ('Poppy Bros. Jr.','Sword Knight','Hot Head','Laser Ball'):
                self.world.enemy_ability_map[e][0] = 'None' #Ensure no other possibilities
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('UFO'))
            self.collect(self.get_item_by_name('Hammer')) #to get through the blocks
            self.assertTrue(loc.can_reach(self.multiworld.state))

    def test_all_abilities_assigned(self) -> None:
        with self.subTest('Test that every ability is assigned to a renewable enemy at least once, including None (but not Light)'):
            unfound_abilities = ['Fire', 'Spark','Cutter','Sword','Burning','Laser','Mike','Wheel','Hammer','Parasol','Sleep','Needle','Ice','Freeze','Hi-Jump',
                             'Beam','Stone','Ball','Tornado','Crash','Backdrop','Throw','UFO','None']
            for e in ENEMY_LIST_RENEWABLE:
                if self.world.enemy_ability_map[e][0] in unfound_abilities:
                    unfound_abilities.remove(self.world.enemy_ability_map[e][0])
            self.assertFalse(bool(unfound_abilities))

        with self.subTest('Test that Light is on Cool Spook, and nowhere else'):
            for e in ENEMY_LIST_INDEXED:
                if e == 'Cool Spook':
                    self.assertTrue(self.world.enemy_ability_map[e][0] == 'Light')
                else:
                    self.assertFalse(self.world.enemy_ability_map[e][0] == 'Light')

    def test_inaccessible_enemy(self) -> None:
        with self.subTest('Test that if an ability is not accessible because its enemy is late-game, it cannot be obtained and used'):
            for _ in range(1):
                self.collect(self.get_item_by_name('Star Rod Piece')) ##unlock W2
            for e in ENEMY_LIST_INDEXED:
                self.world.enemy_ability_map[e][0] = 'None' #Ensure no other possibilities
            self.world.enemy_ability_map['Bonkers'][0] = 'Burning' #Burning on Bonkers

            loc = self.world.get_location("Ice Cream Island 5 - 1up (Metal Blocks 1)")
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Burning'))
            self.assertFalse(loc.can_reach(self.multiworld.state)) #Even though we have Burning, can't reach Bonkers yet
            self.collect(self.get_item_by_name('Star Rod Piece')) #Unlock W3
            self.assertTrue(loc.can_reach(self.multiworld.state)) #now we can reach Bonkers and get it


            


