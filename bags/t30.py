"""Gruppa 99 T30 (plain black original). Coordinates as if the texture were 1024 px. ids: numbers from parts.py t30 0 panels."""
C=dict(obj="BP_Gr99_T30_Drop_LOD0",angle=25,toward_front=(0,1,0),worn=["BP_Gr99_T30_Body_LOD0"],
 colors=["emr","atacs_fg","olive_drab","ranger_green","multicam_black","coyote"],
 materials=[dict(texture="item_equipment_backpack_gr99t30_black_d",normal="item_equipment_backpack_gr99t30_n",fabric_width=5.5,seed=1,
  shade=dict(fabric=dict(even=.35),web=dict(even=.35),pad=dict(even=.3)),
  ids=dict(fabric=[25,26,34,35],pad=[1],                                                # 1 = back: both halves of the bag share one half in the texture
   keep=[9,16,17,18,20,21,24,27,31,37,38,40,41,42,43,50,55,56,59,60,61,64,65,66,67,70,71,75,76,77,78,79,80,81,82,83,86,92,94,96,97,98,99,102,103,104,105,107,108,111,112,119,120,122,123,127,128,131,132,134,135,136,138,139,140]),
  draw=[("web",[(88,y0,345,y1) for y0,y1 in((423,452),(478,506),(533,561),(589,617))]+[(124,750,313,777),(124,847,313,874),[(112,950),(326,950),(355,974),(80,974)],(165,265,267,307)]),
   ("keep",[(50,138,374,165),(123,718,313,738),(281,618,299,634)]),                         # zippers, label
   ("web",[(444,y0,645,y1) for y0,y1 in((576,602),(631,659),(688,716),(743,772))]+[(674,y0,876,y1) for y0,y1 in((598,626),(653,682),(711,739),(767,795))]),
   ("web",[(384,108,896,138)])])])
