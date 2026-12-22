from .bases import KNIDLTestBase

class Test_Level_Lock(KNIDLTestBase):
    options = {
        'pieces_in_pool': 7,
        'req_pieces_num' : 7,
        'req_pieces_prc' : 0,
        'advanced_logic' : False,
        'lock_levels' : True
    }

    def test_locked_level(self) -> None:
        with self.subTest('Test that a level cannot be accessed until the key is found.'):
            loc = self.world.get_location("Ice Cream Island 1 - Pep Drink (Cave)")
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Star Rod Piece')) #Unlock W2
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Ice Cream Island 1 Key'))
            self.assertTrue(loc.can_reach(self.multiworld.state))

        with self.subTest('Test that an ability cannot be used until the key to find it in a level is found.'):
            loc = self.world.get_location("Grape Garden 6 - 1up (Stake Room)")
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Star Rod Piece')) 
            self.collect(self.get_item_by_name('Star Rod Piece')) #Unlock W4
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Hammer')) #Unlock Hammer to pound the stake
            self.collect(self.get_item_by_name('Grape Garden 6 Key')) #And the level itself
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Butter Building 5 Key')) #Unlock 3-5 to fight Bonkers
            self.assertTrue(loc.can_reach(self.multiworld.state))



class Test_Level_Shuffle(KNIDLTestBase):
    options = {
        'pieces_in_pool': 7,
        'req_pieces_num' : 7,
        'req_pieces_prc' : 0,
        'advanced_logic' : False,
        'lock_levels' : False,
        'level_shuffle' : True,
        'level_plando' : {'1-1' : '7-6', #subtest 1
                          '2-1' : '3-5', #subtest 2, get hammer
                          '1-3' : '4-6', #subtest 2, level to use hammer in
                          '1-2' : '1-1', #ensure no other levels in W1 or W2 contain Bonkers for hammer
                          '1-4' : '1-2',
                          '2-2' : '2-2',
                          '2-3' : '2-3',
                          '2-4' : '2-4',
                          '2-5' : '2-5'
                            }
    }
    def test_level_shuffle(self) -> None:
        with self.subTest("Test that a shuffled level's locations are in the right place."):
            loc = self.world.get_location("Rainbow Resort 6 - 1up (Moon Room 2)")
            self.assertTrue(loc.can_reach(self.multiworld.state))

        with self.subTest("Test that an ability can be obtained from a shuffled level."):
            loc = self.world.get_location("Grape Garden 6 - 1up (Stake Room)")
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Hammer')) #Unlock Hammer to pound the stake, but not accessible yet
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Star Rod Piece')) #Unlock W2
            self.assertTrue(loc.can_reach(self.multiworld.state)) #now can fight bonkers and get hammer



class Test_Level_Shuffle_Lock(KNIDLTestBase):
    options = {
        'pieces_in_pool': 7,
        'req_pieces_num' : 7,
        'req_pieces_prc' : 0,
        'advanced_logic' : False,
        'lock_levels' : True,
        'level_shuffle' : True,
        'level_plando' : {'1-1' : '7-6', #subtest 1
                          '2-1' : '3-5', #subtest 2, get hammer
                          '1-3' : '4-6', #subtest 2, level to use hammer in
                          '1-2' : '1-1', #ensure no other levels in W1 or W2 contain Bonkers for hammer
                          '1-4' : '1-2',
                          '2-2' : '2-2',
                          '2-3' : '2-3',
                          '2-4' : '2-4',
                          '2-5' : '2-5'
                            }
    }
    def test_level_shuffle_lock(self) -> None:
        with self.subTest("Test that an ability can be obtained from a shuffled level ONLY with the door key."):
            loc = self.world.get_location("Grape Garden 6 - 1up (Stake Room)")
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Hammer')) #Unlock Hammer to pound the stake and the level, but not accessible yet
            self.collect(self.get_item_by_name('Vegetable Valley 3 Key'))
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Star Rod Piece')) #Unlock W2, but can't unlock the level yet
            self.assertFalse(loc.can_reach(self.multiworld.state))
            self.collect(self.get_item_by_name('Ice Cream Island 1 Key')) #Unlock the key for Bonkers' level
            self.assertTrue(loc.can_reach(self.multiworld.state)) #now can fight bonkers and get hammer
