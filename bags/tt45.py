"""Tasmanian Tiger Modular Pack 45 Plus (MultiCam Black original, plain webbing, two materials). Coordinates as if the texture were 1024 px.
Tripod, hard case, tourniquet, buckles and cords keep their color. ids: numbers from parts.py tt45 0 panels, parts: numbers from parts.py tt45 1."""
S=dict(web=dict(even=.5),pad=dict(even=.3)); OLD=dict(soft=26,keep=.55,dark=.36,relief=.9)
WEB=[6,8,11,13,16,17,19,21,31,33,36,45,47,49,50,52,54,60,62,73,74,76,78,80,81,86,88,133]
C=dict(obj="BP_BD_TT_MODULAR_PACK_45_PLUS_Drop_LOD0",angle=25,toward_front=(0,1,0),worn=["BP_BD_TT_MODULAR_PACK_45_PLUS_Body_LOD0"],
 colors=["multicam","black","ranger_green","olive_drab","coyote","woodland"],
 materials=[dict(texture="item_equipment_backpack_BD_modular_pack_45_1_d",normal="item_equipment_backpack_BD_modular_pack_45_1_n",group=0,fabric_width=5.5,seed=1,old_camo=OLD,shade=S,
   logo=[(130,786,182,842)],
   ids=dict(fabric=[11,12,13,14,15,17,22,23,30,34,35,36,42,46],keep=[16,18,24,25,27,29,31,32,38,39,43,44,48,49,50,51,52,53]),
   draw=[
    ("web",[(95,519,197,564),(839,233,946,281)]),                                        # loop fields
    ("keep",[(20,[(316,478),(302,494),(290,512),(289,560),(290,597),(290,648),(294,734),(297,802),(300,922),(304,1022)]),(20,[(774,480),(783,512),(785,580),(782,648),(782,717),(785,785),(775,887),(768,1022)]),
      (13,[(388,68),(450,67),(520,69),(600,68),(690,65),(780,72),(850,75),(918,69)]),(464,450,509,469),(557,443,602,465),[(690,498),(695,489),(708,487),(722,495),(727,506),(722,512),(692,500)],(142,979,161,999)]),      # zippers, grommets, tab, snap
    ("pad",[[(862,550),(1006,550),(1006,830),(955,830),(938,604),(862,604)]]),                # middle of the back: both halves share one place in the texture
    ("pad",[[(867,604),(940,604),(959,812),(983,815),(1002,816),(1002,947),(968,945),(933,858),(886,812),(866,650)],(922,943,1002,985)]),("web",[(873,584,999,604)]),
    ("keep",[[(881,809),(933,858),(968,945),(921,943),(881,863)]])]),                       # white mesh on the back
  dict(texture="item_equipment_backpack_BD_modular_pack_45_2_d",normal="item_equipment_backpack_BD_modular_pack_45_2_n",group=1,fabric_width=5.5,seed=2,old_camo=OLD,shade=S,
   parts=dict(keep=[n for n in range(140) if n not in WEB+[0,1,4,24]],web=WEB),
   panels=dict(pad=[(77,714),(411,938)],web=[(515,620),(706,709)],keep=[(766,402),(232,205),(985,380),(597,120),(638,120)]),
   draw=[("fabric",[(22,940,94,1012)]),("web",[(180,525,212,966)]),("keep",[(180,968,212,1003),(594,573,624,662),(845,242,878,306)]),
    ("web",[[(362,716),(384,713),(405,770),(420,856),(391,856),(377,780)],(325,422,380,518),[(237,520),(303,524),(303,545),(237,540)],(232,573,304,600),[(400,528),(457,520),(459,540),(402,548)],(403,572,463,600),
      (22,[(290,436),(308,470),(314,530),(314,600),(312,700)]),(22,[(412,436),(398,470),(392,530),(392,600),(395,700)])])])])
