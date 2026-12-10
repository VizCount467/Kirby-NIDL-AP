;KNDL_AP_v0.asm
;This patch applies custom code to do the following:
;Check for doors locked/unlocked
;Detect Items (1ups, tomatos and pep brews)
;Apply Items

.gba
.open "KNDL/KNDL_AP_v0.gba", 0x08000000

; ============================
;LABELS
; ============================

.definelabel FreeROM1, 0x087E4000
.definelabel Level_Map_Table, 0x087E8800

.definelabel DoorLockControlByte, 0x030078A0
.definelabel DoorLockSFXControl, 0x030078A3
.definelabel ItemAwardControlByte, 0x030078A8
.definelabel HealCounter, 0x030078A9
.definelabel LevelShuffleActive, 0x030078AA
.definelabel DoorLock_ControlPanel, 0x030078B0
.definelabel Mouthguard_ControlPanel, 0x030078C0

.definelabel ScreenModifier, 0x030023D8
.definelabel Max_Health_EW, 0x02005580
.definelabel Kirby_Health_EW, 0x02005588
.definelabel LifeCounter_EW, 0x02007D48
.definelabel KirbyActionableFlag, 0x03001F34

.definelabel Pos_Update_Hook_Start, 0x08026266
.definelabel Kirby_Xpos_IW, 0x030023CC
.definelabel Kirby_Ypos_IW, 0x03002388

.definelabel Life_Change_Hook_Start, 0x08009E6A
.definelabel Life_Change_Fun_End, 0x08009EAA

.definelabel Pickup_Handler_Skip_Start, 0x0806A16E
.definelabel Pickup_Handler_Skip_End, 0x0806A250

.definelabel Door_Handler_Hook, 0x08024E4C
.definelabel DoorHandlerEnd, 0x08025008 
.definelabel DoorHandlerStart, 0x08024E56 
.definelabel DoorID, 0x02000030

.definelabel WorldLevel_Modifier, 0x030023EC
.definelabel Room_Modifier, 0x03002468
.definelabel World_Modifier, 0x0300238C
.definelabel Music_Track, 0x03000490

.definelabel Mouth_Get_Hook, 0x0806BE0A
.definelabel Mouth_Get_End, 0x0806BE46
.definelabel Mouth_Get_Continue, 0x0806BE1A
.definelabel Mouth_ADR_IW, 0x0300217B

.definelabel Mix_Change_Hook, 0x080481A2
.definelabel Mix_Change_Continue, 0x080481B2

.definelabel Big_Switch_Exists_Check, 0x080B5242
.definelabel Current_World_Progression_Check, 0x08028500

.definelabel Level_Number_Load, 0x080250D0
.definelabel Resume_Level_Number_Load, 0x080250DC


;All functions below end with bx rN, so set lr before calling them
.definelabel Heal_Tomato_Start, 0x080B429C ;no input
.definelabel Heal_Tomato_Thunk_Fun, 0x080B42CE ;modify this function a little to skip a problematic step...
.definelabel Change_Lives_Start, 0x08009E60 ;r0 = lives to add (1). r1 = player number (0)
.definelabel Make_Invincible_Start, 0x0803E1B8 ;r0 = player value to alter? (5). r1, r2 uncertain use, but should be 0
.definelabel Change_Music_Start, 0x08003110 ;r0 = ID of music track (NOT the sound test Number)
.definelabel Play_SFX_Start, 0x080031B8 ;r0 = Number of SFX in Sound test + 100

; ============================
;ROM HEADER REPLACEMENT FOR VALIDATION
; ============================
.org 0x080000A0
.ascii "APR KIRBY DX"   ;APR - ArchiPelago Randomizer



; ============================
;HOOKS & OVERRIDES
; ============================

;Hook to all code that needs to run "every frame"
.org Pos_Update_Hook_Start
    ldr r2, =FreeROM_ClientCheck+1
    bx r2
    .pool 
;The function we are totally replacing starts with the X position to update in r0, Y in r1
;It has no push/pop usage except for a standard bx lr at the end, so keep track of lr

;Hook the pickup handler to skip all behaviour except setting the collection flag and unloading the entity (probably what the last function does...)
;This disables the usual behavior of all pickup items, including the Arena rewards. Hence, Arenas now MUST be checks
.org Pickup_Handler_Skip_Start
    b Pickup_Handler_Skip_End

;Hook the door handler function at the moment it changes 0x0200 0030 to 0xFF
.org Door_Handler_Hook
    ;Need to ldr and use bx because it's too far for b. Also +1 to keep the interpreter in thumb mode, or something
    ldr r2, =FreeROM_DoorLock+1 ;r2 should be doing nothing here
    bx r2
    .pool

;Hook the function that handles changing Kirby's Mouth value to filter abilities
.org Mouth_Get_Hook
    ldr r0, = FreeROM_Mouthguard+1
    bx r0
    .pool

;Hook the mix roulette incrementing routine to filter abilities there as well
.org Mix_Change_Hook
    ldr r1, = FreeROM_Mix_Screen+1
    bx r1
    .pool

;Override the "check if Big Switch should be loaded" variable load with a straight write of #0x0 (No switches are ever pressed always)
.org Big_Switch_Exists_Check
    mov r0, #0x0
    nop
    .pool

;Override the "check levels in world" progression load to always write 06 (all levels are always cleared, check their "switch pressed" flag)
.org Current_World_Progression_Check
    mov r0, #0x6
    nop
    .pool

;Override part of the heal tomato routine that seems to jump execution into the game object context to do nothing instead. Hope nothing bad happens
.org Heal_Tomato_Thunk_Fun
    nop
    nop
    .pool

;Hijack the routine that loads the level number to jump to custom code that replaces the level and world IW values, redirecting the destination. Assuming it override 4 lines
.org Level_Number_Load
    ldr r1, = FreeROM_DoorRedirect+1
    bx r1
    .pool


; ============================
; CUSTOM CODE
; ============================
.org FreeROM1
.area 0x4000 ;make it bigger if we need, I guess
FreeROM_ClientCheck:
    push {r0, r1, lr} ;Store these from the original position update function

    ;Manage the Door SFX control byte
    ldr r2, =DoorLockSFXControl
    ldrb r0,[r2]
    cmp r0, #0x0 ;If the value is 0, do nothing. Else, decrement the value by 1. The SFX will only play again once the value is 0
    beq @@Continue_Client_Check_1
    sub r0, r0, #1
    strb r0, [r2]

@@Continue_Client_Check_1:
    ;Check "kirby actionable" flag before anything else
    ldr r2, =KirbyActionableFlag
    ldrb r0,[r2]
    cmp r0, #0x0 ;0 = normal state
    bne @@MakeUp_and_Resume_OGFunction

    ;Check control byte for what item it is, then the Screen Modifier to see if now is a good time to award the item
    ;Note that "on a warp star" is screen mod 11, so no issues with trying to heal there
    ldr r2, =ScreenModifier
    ldrb r0,[r2]
    cmp r0, #0x8 ;Normal level or Boss
    beq @@Filter_Nightmare
    cmp r0, #0x13 ;Arena
    beq @@Continue_Client_Check_2
    b @@MakeUp_and_Resume_OGFunction ;Kirby is not in a level or arena, nothing happens

@@Filter_Nightmare: ;Nightmare fight is 08 (normal level), but it is impossible to heal during some parts. so, don't
    ldr r2, =World_Modifier
    ldrb r0, [r2]
    cmp r0, #0x7
    bne @@Continue_Client_Check_2 ;If world is not 7, we're not in the Nightmare fight. Continue procedure
    ldr r2, =Music_Track
    ldrb r0, [r2]
    cmp r0, #0x22
    beq @@Continue_Client_Check_2 ;;If music track is 22 (wizard fight start), continue procedure. Else do nothing
    b @@MakeUp_and_Resume_OGFunction

@@Continue_Client_Check_2:
    ldr r2, =ItemAwardControlByte
    ldrb r0,[r2]
    cmp r0, #0x0
    beq @@MakeUp_and_Resume_OGFunction ;Control byte 0, do nothing

    ;Clear the control byte
    mov r1, #0x0
    strb r1, [r2]

    ;Switch block for each item case
    cmp r0, #0x1
    beq @@Finally_Call_Heal;Control byte 1 = 1 HP Segment
    cmp r0, #0x2
    beq @@Set_Heal_SFX ;Control byte 2 = Healing Item (added to bank, play SFX only)
    cmp r0, #0x3
    beq @@Change_Lives ;Control byte 3 = 1up
    cmp r0, #0x4
    beq @@Make_Invincible ;Control byte 4 = Candy
    cmp r0, #0x5
    beq @@Set_Star_Rod_SFX ;Control byte 5 = Star Rod
    cmp r0, #0x6
    beq @@Set_Ability_SFX ;Control byte 6 = Copy Ability Unlock
    cmp r0, #0x7
    beq @@Set_Vitality_SFX ;Control byte 7 = Vitality Unlock
    cmp r0, #0x8
    beq @@Set_DoorUnlock_SFX ;Control byte 8 = Door Key Unlock

@@Finally_Call_Heal:
    mov r0, #0x1
    ;Assign custom code location to the lr to get correct jumpback (quasi-bl). Though, I'm not entirely sure this callback ever gets called back
    ldr r1, =@@Reset_Actionable_Flag+1 ;Return to this function's epilogue after calling the healing function
    mov lr, r1
    ldr r3, =Heal_Tomato_Start+1 
    bx r3

@@Set_Heal_SFX:
    ;Assign custom code location to the lr to get correct jumpback (quasi-bl)
    ldr r1, =@@MakeUp_and_Resume_OGFunction+1
    mov lr, r1
    ;Set r0 to correct SFX value
    mov r0, #0x79
    ;Call SFX function
    b @@Call_Play_SFX

@@Set_Star_Rod_SFX:
    ;Assign custom code location to the lr to get correct jumpback (quasi-bl)
    ldr r1, =@@MakeUp_and_Resume_OGFunction+1
    mov lr, r1
    ;Set r0 to correct SFX value
    mov r0, #0x87
    ;Call SFX function
    b @@Call_Play_SFX

@@Set_Ability_SFX:
    ;Assign custom code location to the lr to get correct jumpback (quasi-bl)
    ldr r1, =@@MakeUp_and_Resume_OGFunction+1
    mov lr, r1
    ;Set r0 to correct SFX value
    mov r0, #0x08
    ;Call SFX function
    b @@Call_Play_SFX

@@Set_Vitality_SFX:
    ;Assign custom code location to the lr to get correct jumpback (quasi-bl)
    ldr r1, =@@MakeUp_and_Resume_OGFunction+1
    mov lr, r1
    ;Set r0 to correct SFX value
    mov r0, #0x84
    ;Call SFX function
    b @@Call_Play_SFX

@@Set_DoorUnlock_SFX:
    ;Assign custom code location to the lr to get correct jumpback (quasi-bl)
    ldr r1, =@@MakeUp_and_Resume_OGFunction+1
    mov lr, r1
    ;Set r0 to correct SFX value
    mov r0, #0x7A
    ;Call SFX function
    b @@Call_Play_SFX

@@Call_Play_SFX:
    add r0, #0x64
    ldr r3, =Play_SFX_Start+1 
    bx r3

@@Change_Lives:
    ;Assign custom code location to the lr to get correct jumpback (quasi-bl)
    ;Note that because we are going to actually modify the life counter, this is not the same as other "pure SFX" items
    ldr r1, =@@Change_Lives_Post_LifeSFX+1
    mov lr, r1
    ;Call SFX function with the 1up SFX
    mov r0, #0x78
    b @@Call_Play_SFX

@@Change_Lives_Post_LifeSFX:
    ;Put lr on the stack again because the last function "used up" our callback
    ldr r1, =@@MakeUp_and_Resume_OGFunction+1
    mov lr, r1
    ;prep and do the change lives function
    mov r0, #0x1 ;lives to add = 1
    mov r1, #0x0 ;player number = 0 (player 1)
    ldr r3, =Change_Lives_Start+1 
    bx r3 
    b @@MakeUp_and_Resume_OGFunction

@@Make_Invincible:
    ;Assign custom code location to the lr to get correct jumpback (quasi-bl)
    ldr r1, =@@Make_Invincible_Post_Music+1
    mov lr, r1
    ;Before calling the make invincible function, call the music change function to trigger the invincibility theme
    mov r0, #0x13 ;Move ID of invincibility theme to r0
    ldr r3, =Change_Music_Start+1 
    bx r3
@@Make_Invincible_Post_Music:
    ;Put lr on the stack again because the last function "used up" our callback
    ldr r1, =@@MakeUp_and_Resume_OGFunction+1
    mov lr, r1
    ;Prep and Do the Make Invincible Call 
    mov r0, #0x5 ;which sub-function to call (5 as determined by debugging)
    mov r1, #0x0 ;no clue 1 
    mov r2, #0x0 ;...and no clue 2
    ldr r3, =Make_Invincible_Start+1 
    bx r3 
    b @@MakeUp_and_Resume_OGFunction

@@Reset_Actionable_Flag:
    ldr r0, =KirbyActionableFlag ;Write 0 (normal state) to the kirby actionable variable because healing was messing it up?
    mov r1, #0x0
    strb r1, [r0] ;normal function epilogue follows this

@@MakeUp_and_Resume_OGFunction:
    pop {r0, r1} ;Get these back from the stack storage earlier
    ;Update kirby X and Y position in IW from r0/r1 exactly how the OG function did it
    ldr r2, =Kirby_Xpos_IW
    strh r0, [r2]
    ldr r0, =Kirby_Ypos_IW
    strh r1, [r0]
    pop {r0} ;this is the original lr. Note that you can't pop {lr}; this is an invalid instruction.
    mov lr, r0
    bx lr ;jump back to whatever called the OG function    

.pool ;pretty sure each block needs its own .pool

FreeROM_Mouthguard:
    ;Assuming r1-r3 are also scratch 
    ;Get the value to be written to the mouth address from EW (ADR currently in r5) into r0
    ldrb r0, [r5]
    ;Find the bit value of the corresponding bit in the control panel
    ldr r2, =Mouthguard_ControlPanel
    ldr r1, [r2] ;entire bitarray fits in one 4-byte word
    mov r3, r0 ;copy ability ID to r3; we'll need the value later
    ;Following code to test 1 bit given by AI
    mov r2, #0x1
    cmp r0, #0x0
    beq @@GoTo_Mouth_Get_End ;If ability ID in r0 is 0, end OG function (should be impossible, the routine doesn't run for ability = 0 = no ability)
@@mouth_shift_loop: ; loop lsl r2 "r0 times", since lsl with a register as the shift amount is invalid
    lsl r2, r2, #0x1
    sub r0, #0x1
    cmp r0, #0x0
    bne @@mouth_shift_loop

    ;Test the bit value
    tst r1, r2 ;does a bitwise AND, True/False if any bit is 1, apparently
    beq @@Makeup_Mouth_Change ; Bit is 0, ability is UNLOCKED, makeup for the OG function and continue
@@GoTo_Mouth_Get_End: ;bit is 1, ability is LOCKED. Go to the end of the OG function
    ldr r1, =Mouth_Get_End+1
    bx r1
@@Makeup_Mouth_Change:
    ldr r0, =Mouth_ADR_IW
    strb r3, [r0]
    mov r3, r0 ;The ability ID must be in r0 before jumpback
    ldr r1, =Mouth_Get_Continue+1
    bx r1

.pool

FreeROM_Mix_Screen:
    push {r5}
    ;Get the mouth address value into r0 like the OG function, just more directly
    ldr r1, =Mouth_ADR_IW
    ldrb r0, [r1]
    mov r5, r0 ;store current value to check if loop went all the way around
    add r0, #0x1 ;Next value of mouth in r0. Must be tested against the control panel array
    ;Code below copy-pasted from Mouth Guard Custom code
    ldr r2, =Mouthguard_ControlPanel
    ldr r1, [r2] ;entire bitarray fits in one 4-byte word
@@test_ability_value: ;; ability in r0
    mov r3, r0 ;;Store the ability value because the process of checking the bit is destructive
    ;Following code to test 1 bit given by AI
    cmp r0, #0x0
    beq @@Try_Next_AbilityID ;If next ability ID is 0 (impossible), just continue to the next value
    cmp r0, #0x18
    beq @@Overflow_AbilityID ;Ability ID of 18 is impossible, loop around and keep going
    cmp r0, r5 ;Ability is the same as the original mouth ID. We must have looped around. Set the starting ability ID as the result (fine since it must have been unlocked to start the mix)
    beq @@Set_Default_AbilityID
    mov r2, #0x1
@@mix_shift_loop: ; loop lsl r2 "r0 times", since lsl with a register as the shift amount is invalid
    lsl r2, r2, #0x1
    sub r0, #0x1
    cmp r0, #0x0
    bne @@mix_shift_loop

    ;Test the bit value
    tst r1, r2 ;does a bitwise AND, True/False if any bit is 1, apparently
    beq @@Makeup_Mix_Change ; Bit is 0, ability is UNLOCKED, makeup for the OG function and send back the value in r3
@@Try_Next_AbilityID: ;bit is 1, ability is LOCKED. increment the value and go back through the loop again
    mov r0, r3
    add r0, #0x1
    b @@test_ability_value
@@Overflow_AbilityID: ;Ability value overflowed, reset it to 1 and continue the loop
    mov r0, #0x1
    b @@test_ability_value
@@Set_Default_AbilityID: ;Looped all the way around with all abilities locked. Send back the original ability ID
    mov r3, r5
    b @@Makeup_Mix_Change
@@Makeup_Mix_Change: ;r3 is set as an unlocked mouth address value
    ldr r1, =Mouth_ADR_IW
    strb r3, [r1]
    mov r0, r3 ;final ability ID must be in r0
    lsl r0, r0, #0x18 ;;Pure superstition, but the OG function does it
    asr r0, r0, #0x18
    pop {r5}
    ldr r1, =Mix_Change_Continue+1
    bx r1

.pool

FreeROM_DoorRedirect:
;DO NOT touch r5 or any higher registers; r5 contains the ROM address for some level data

    ;Check if level shuffle is active. If not, fulfill the OG procedure and jump back
    ldr r1, =LevelShuffleActive
    ldrb r0, [r1]
    cmp r0, #0x0
    beq @@Fulfill_OG_Sequence_Loads

    ;Level shuffle IS active. Find the source level -- world from WL modifier, Level from the r5 ROM value +8, and combine into a halfword in r2
    ldr r0, = WorldLevel_Modifier
    ldrb r1, [r0]
    lsl r1, #0x8
    ldrh r0, [r5, #0x8]
    add r2, r0, r1

    ;Now set r3 to the Level Map Table ADR, and put the table value, ie 0103 in r1.
    ldr r3, = Level_Map_Table
    ldrh r1, [r3]

    ;If r1 and r2 match, copy the Level Map Table destination value to r2. If not, increment pointer r3 by 4
@@Level_Table_Search_Loop: 
    cmp r1, r2
    beq @@Found_Source_Level
    add r3, #0x4
    ldrh r1, [r3] ;load new value from pointer r3
    b @@Level_Table_Search_Loop
@@Found_Source_Level:
    ldrh r2, [r3, #0x2] ;destination level, ie 0102, is right next to the source level

    ;Destination Level/World value is now in r2. Extract the individual Level and World numbers to r0 and r1
    lsr r1, r2, #0x8 ;World byte in r1
    lsl r0, r2, #0x18
    lsr r0, #0x18 ;A little overkill, but thorough (AI Assisted lines). Level byte in r0

    ;Perform a modified version of the load assignments from the OG sequence
    ldr r2, = World_Modifier
    strb r1, [r2] ;World to the World Modifier
    ldr r2, = WorldLevel_Modifier
    strb r0, [r2] ;Level to the WL modifer

    ;Clean r3 and jump back
    mov r3, #0x0
    ldr r0, = Resume_Level_Number_Load+1
    bx r0

@@Fulfill_OG_Sequence_Loads: 
    ;Fulfill original sequence of copying the WL modifier value to the World modifier IW ADR
    ldr r2, = World_Modifier
    ldr r1, = WorldLevel_Modifier
    ldrb r0, [r1]
    strb r0, [r2]
    ;And also the level data value from the r5 ROM ADR (+8) to the WL modifier IW ADR
    ldrh r0, [r5, #0x8]
    strb r0, [r1]
    ldr r0, = Resume_Level_Number_Load+1
    bx r0
.pool





FreeROM_DoorLock:
    ;Fulfill the OG function: move r0 > r5 and r1 > r6
    add r5,r0,#0x0
    add r6,r1,#0x0

    ;fulfill the OG function: write 0xFF to the door id address
    ldr r1, =DoorID
    mov r0, #0xFF
    strb r0,[r1]

    push {r4} ;Will need one more free register here for the door logic calculation

    ;Check if kirby is in the OW. If not, do nothing and return (only OW doors are ever locked!)
    ldr r1, =ScreenModifier
    ldrb r0, [r1]
    cmp r0, #0x5
    bne @@GoToDoorHandlerStart

    ;Read Kirby's coordinates, floor round to nearest block, and combine in a single halfword
    ldr r1, =Kirby_Xpos_IW
    ldrh r0, [r1]
    lsr r2, r0, 4
    ldr r1, =Kirby_Ypos_IW
    ldrh r0, [r1]
    lsr r0, r0, 4
    lsl r3, r0, 8
    add r3, r2, r3 ;halfword code for kirby's current coords now set at r3

    ;Set index pointer r2 to the correct spot in the coordinate table based on the world number
    ;This table is 1 halfword for each door, each world taking up 32 (0x20) bytes
    ldr r1, =WorldLevel_Modifier
    ldrb r0, [r1]
    lsl r0, r0, 5 ;
    ldr r1, =@@Door_XY_Table
    add r2, r1, r0

    ;Iterate counter r1 through the entire world's door coords, stopping when we get a match
    mov r1, #0x0
@@Door_Coord_Loop:
    ;The value in the table is the LEFT block of the door. We must check it and 7 other surrounding blocks to handle all edge cases
    ldrh r0, [r2, r1]
    cmp r0, r3
    beq @@Door_Index_Found ;left side block in table
    sub r0, r0, #0x1
    cmp r0, r3
    beq @@Door_Index_Found ; far left, bottom row
    add r0, r0, #0x2
    cmp r0, r3
    beq @@Door_Index_Found ; right side of door, bottom row
    add r0, r0, #0x1
    cmp r0, r3
    beq @@Door_Index_Found ; far right, bottom row
    mov r4, #0xFF
    sub r0, r0, r4
    sub r0, r0, #0x1 ;subtract by 0x100 (256) total to move "up" 1 y block
    cmp r0, r3
    beq @@Door_Index_Found ;far right, top row
    sub r0, r0, #0x1
    cmp r0, r3
    beq @@Door_Index_Found ;right side, top row
    sub r0, r0, #0x1
    cmp r0, r3
    beq @@Door_Index_Found ;left side, top row
    sub r0, r0, #0x1
    cmp r0, r3
    beq @@Door_Index_Found ;far left, top row

    add r1, r1, #0x2 ;inc counter by 2 (halfword byte size)
    cmp r1, #0x20 ;check if overflow (32 bytes / 16 halfwords)
    bhi @@GoToDoorHandlerStart ;overflowed table without finding a match; just let kirby through the door by default
    b @@Door_Coord_Loop

    ;Read the bit corresponding to the located door from the correct control panel address
    ;In this control panel, each world gets 16 bits (2 bytes)
@@Door_Index_Found:
    lsr r1, #0x1 ; divide r1 by 2 since we were counting by 2 before (087E41CC)
    ldr r3, =WorldLevel_Modifier
    ldrb r2, [r3]
    lsl r2, r2, 1
    ldr r3, =DoorLock_ControlPanel
    ldrh r2, [r3, r2] ;relavent bitarray halfword for the world now in r2
    ;Following code to test 1 bit given by AI
    mov r0, #0x1
    cmp r1, #0x0
    beq @@door_bit_set
@@door_shift_loop: ; loop lsl r0 "r1 times", since lsl with a register as the shift amount is invalid
    lsl r0, r0, #0x1
    sub r1, #0x1
    cmp r1, #0x0
    bne @@door_shift_loop
@@door_bit_set:
    tst r2, r0 ;does a bitwise AND, True/False if any bit is 1, apparently (087E41E6)
    beq @@GoToDoorHandlerStart ; Bit is 0, door is UNLOCKED. Play out the function as normal
    ;Otherwise, check the Lock SFX

    ;Check the Door Lock Control Panel Var so that the SFX doesn't play EVERY FRAME
    ldr r1, =DoorLockSFXControl
    ldrb r0,[r1]
    cmp r0, #0x0 ;If the SFX byte is anything other than zero, skip playing the SFX
    bne @@Continue_Post_LockSFX
    mov r0, #0x1E ;Set the refresh timer now that the SFX will be played 30 frames = 1/2 second
    strb r0, [r1]

    ;Play a SFX if the door is locked to cue the player
    ldr r1, =@@Continue_Post_LockSFX+1
    mov lr, r1
    ;Call SFX function with a certain SFX that sounds like banging on a door (the stone ability "thump")
    mov r0, #0x89
    add r0, #0x64
    ldr r3, =Play_SFX_Start+1 
    bx r3

@@Continue_Post_LockSFX:
    pop {r4} ;we used r4 in the door loop
    mov r2,#0x0 ;fulfill the OG function: set r2 to 0 just in case
    mov r0,#0x0 ;If 1, set r0 to 0 (door handler output) and jump to the end of the door handler function
    ldr r1, =DoorHandlerEnd+1 ;+1, see note above
    bx r1

@@GoToDoorHandlerStart:
    pop {r4} ;(087E420C)
    mov r2,#0x0 ;fulfill the OG function: set r2 to 0 just in case
    ldr r1, =DoorHandlerStart+1
    bx r1

@@Door_XY_Table:
    ;;Because of little-endian-ness, These are written as YYXX (since we made Y the higher digits)
    ;;World 1
    .halfword 0x0000 ;0=prev
    .halfword 0x1006 ;1=level 1
    .halfword 0x120E ;2=level 2
    .halfword 0x0C13 ;3=level 3
    .halfword 0x0F18 ;4=level 4
    .halfword 0x0000 ;5=level 5
    .halfword 0x0000 ;6=level 6
    .halfword 0x0D0A ;7=Bomb Rally
    .halfword 0x0000 ;8=Air Grind
    .halfword 0x0000 ;9=Quick Draw
    .halfword 0x0000 ;A=Arena
    .halfword 0x090E ;B=Museum
    .halfword 0x0000 ;C=None
    .halfword 0x0000 ;D=None
    .halfword 0x031B ;E=Warp Station
    .halfword 0x071B ;F=Boss/next

    ;;World 2
    .halfword 0x0C02 ;0=prev
    .halfword 0x0000 ;1=level 1
    .halfword 0x0000 ;2=level 2
    .halfword 0x0000 ;3=level 3
    .halfword 0x0000 ;4=level 4
    .halfword 0x0000 ;5=level 5
    .halfword 0x0000 ;6=level 6
    .halfword 0x0E15 ;7=Bomb Rally
    .halfword 0x0606 ;8=Air Grind
    .halfword 0x0000 ;9=Quick Draw
    .halfword 0x061E ;A=Arena
    .halfword 0x0417 ;B=Museum
    .halfword 0x0000 ;C=None
    .halfword 0x0000 ;D=None
    .halfword 0x0D28 ;E=Warp Station
    .halfword 0x062B ;F=Boss/next

    ;;World 3
    .halfword 0x2602 ;0=prev
    .halfword 0x0000 ;1=level 1
    .halfword 0x0000 ;2=level 2
    .halfword 0x0000 ;3=level 3
    .halfword 0x0000 ;4=level 4
    .halfword 0x0000 ;5=level 5
    .halfword 0x0000 ;6=level 6
    .halfword 0x0000 ;7=Bomb Rally
    .halfword 0x0D02 ;8=Air Grind
    .halfword 0x120C ;9=Quick Draw
    .halfword 0x280C ;A=Arena
    .halfword 0x1B02 ;B=Museum
    .halfword 0x0000 ;C=None
    .halfword 0x0000 ;D=None
    .halfword 0x090C ;E=Warp Station
    .halfword 0x0607 ;F=Boss/next

    ;;World 4
    .halfword 0x1302 ;0=prev
    .halfword 0x0000 ;1=level 1
    .halfword 0x0000 ;2=level 2
    .halfword 0x0000 ;3=level 3
    .halfword 0x0000 ;4=level 4
    .halfword 0x0000 ;5=level 5
    .halfword 0x0000 ;6=level 6
    .halfword 0x0803 ;7=Bomb Rally
    .halfword 0x0000 ;8=Air Grind
    .halfword 0x030C ;9=Quick Draw
    .halfword 0x0F1C ;A=Arena
    .halfword 0x0E11 ;B=Museum
    .halfword 0x0000 ;C=None
    .halfword 0x0000 ;D=None
    .halfword 0x082B ;E=Warp Station
    .halfword 0x042B ;F=Boss/next

    ;;World 5
    .halfword 0x0302 ;0=prev
    .halfword 0x0000 ;1=level 1
    .halfword 0x0000 ;2=level 2
    .halfword 0x0000 ;3=level 3
    .halfword 0x0000 ;4=level 4
    .halfword 0x0000 ;5=level 5
    .halfword 0x0000 ;6=level 6
    .halfword 0x0C02 ;7=Bomb Rally
    .halfword 0x100A ;8=Air Grind
    .halfword 0x0424 ;9=Quick Draw
    .halfword 0x0E1A ;A=Arena
    .halfword 0x0415 ;B=Museum
    .halfword 0x0000 ;C=None
    .halfword 0x0000 ;D=None
    .halfword 0x0D2B ;E=Warp Station
    .halfword 0x082A ;F=Boss/next

    ;;World 6
    .halfword 0x0902 ;0=prev
    .halfword 0x0000 ;1=level 1
    .halfword 0x0000 ;2=level 2
    .halfword 0x0000 ;3=level 3
    .halfword 0x0000 ;4=level 4
    .halfword 0x0000 ;5=level 5
    .halfword 0x0000 ;6=level 6
    .halfword 0x1412 ;7=Bomb Rally
    .halfword 0x0616 ;8=Air Grind
    .halfword 0x1024 ;9=Quick Draw
    .halfword 0x030D ;A=Arena
    .halfword 0x0B07 ;B=Museum
    .halfword 0x0000 ;C=None
    .halfword 0x0000 ;D=None
    .halfword 0x0326 ;E=Warp Station
    .halfword 0x082C ;F=Boss/next

    ;;World 7
    .halfword 0x0B02 ;0=prev
    .halfword 0x0000 ;1=level 1
    .halfword 0x0000 ;2=level 2
    .halfword 0x0000 ;3=level 3
    .halfword 0x0000 ;4=level 4
    .halfword 0x0000 ;5=level 5
    .halfword 0x0000 ;6=level 6
    .halfword 0x0605 ;7=Bomb Rally
    .halfword 0x0000 ;8=Air Grind
    .halfword 0x0000 ;9=Quick Draw
    .halfword 0x0000 ;A=Arena
    .halfword 0x0000 ;B=Museum
    .halfword 0x0000 ;C=None
    .halfword 0x0000 ;D=None
    .halfword 0x031B ;E=Warp Station
    .halfword 0x050F ;F=Boss/next

    ;this .pool instruction is required to correctly parse the ldr instructions when the value is 32 bits 
    ;(normally instructions are 16 bits)
.pool 

.endarea

.org Level_Map_Table ;Reserved space for level map table in use during level shuffle. Actual needed size is 4 bytes * 27 levels = 108 bytes.
;Format Source, Destination. If 1-4 maps to 6-3, the table entry should be 0003 0502 (technically 0300 0205 due to little-endianness)
;Note that if the bytes end up getting reversed in the custom code due to little-endianness, enter the whole table in "reverse" (Level-World) order into ROM
;Actually, little-endian loading will probably correct for it automatically
;Also note that to match the in-RAM notation, World 1 is 0 (00) and Level 1 is 0 (00). Meaning that as a failsafe, the system will send you to 1-1
.area 0x400
.endarea


.close