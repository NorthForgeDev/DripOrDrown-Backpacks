"""Mystery Ranch 2 Day Assault Pack (plain black original, two materials). Coordinates as if the texture were 1024 px."""
S=dict(fabric=dict(even=.35),pad=dict(even=.3),web=dict(even=.35))
C=dict(obj="BP_BD_Mystery_Ranch_2Day_Drop_LOD0",angle=25,toward_front=(0,1,0),worn=["BP_BD_Mystery_Ranch_2day_base_LOD0"],
 colors=["multicam","ranger_green","olive_drab","woodland","multicam_black","coyote","wolf_gray"],
 materials=[dict(texture="item_equipment_backpack_bd_mystery_ranch_2day_d",normal="item_equipment_backpack_bd_mystery_ranch_2day_n",group=0,fabric_width=5.5,seed=1,shade=S,
   parts=dict(keep=[6,11,12,13,14,15,16,20,21,27,28,30,31,32,33,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,56,57]),
   panels=dict(fabric=[(640,205),(944,345),(952,675),(812,798),(821,719),(32,804),(43,897),(448,172),(925,208),(640,355)],pad=[(519,825),(592,824),(366,422)],keep=[(200,1010),(1003,222)]),
   draw=[
    ("web",[(x0,a,x1,b) for a,b in((299,326),(353,380),(407,435),(461,488),(488,514),(514,541)) for x0,x1 in((44,168),(186,320))]),("keep",[(167,298,187,639)]),
    ("web",[(500,427,697,457),(498,481,697,510),(498,510,697,533),(503,533,697,560),(706,449,912,475),(706,498,912,524),(700,547,912,576),(705,870,972,895),(705,962,974,988),(160,281,497,296),(683,276,980,292)]),
    ("web",[(128,797,205,841)]),("keep",[(134,904,197,946),(562,630,590,651)]),
    ("keep",[(12,[(60,694),(110,683),(170,680),(230,683),(288,694)]),(15,[(73,762),(120,756),(170,754),(220,756),(258,762)])]),
    ("keep",[(950,500,970,850)]),
    ("pad",[[(322,470),(352,470),(347,560),(346,640),(352,700),(363,760),(364,830),(360,900),(364,1000),(335,1000),(322,700)],[(406,470),(450,470),(450,1000),(407,1000),(409,930),(420,870),(428,800),(426,745),(411,680),(404,600)]]),
    ("web",[(368,588,397,1000),(373,470,397,512)]),
   ]),
  dict(texture="item_equipment_backpack_bd_mystery_ranch_2day_1_d",normal="item_equipment_backpack_bd_mystery_ranch_2day_1_n",group=1,fabric_width=5.5,seed=1,shade=S,
   parts=dict(keep=[0,2,3,4,6,7,8,10,15,16,20,21]+list(range(24,46))),                      # stuff sack, bottle, light sticks, shears, buckles
   panels=dict(fabric=[(120,470)],web=[(387,587)],keep=[(122,21)]),
   draw=[("web",[(158,385,240,730),[(58,490),(142,505),(142,530),(58,522)],[(58,560),(145,565),(145,596),(58,596)],[(262,505),(338,490),(338,518),(262,540)],[(262,565),(338,560),(338,602),(262,597)]])])])
