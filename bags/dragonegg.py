"""Direct Action Dragon Egg Mark II (plain black original). Coordinates as if the texture were 1024 px. ids: numbers from parts.py dragonegg 0 panels."""
C=dict(obj="BP_Dragon_Egg_MK_II_Drop_lod0",angle=25,toward_front=(0,1,0),worn=["BP_Dragon_Egg_MK_II_Body_lod0"],
 colors=["multicam","ranger_green","olive_drab","multicam_black","woodland","coyote"],
 materials=[dict(texture="backpack_dragon_egg_mk_ii_d",normal="backpack_dragon_egg_mk_ii_n",fabric_width=5.5,seed=1,
  shade=dict(fabric=dict(even=.35),web=dict(even=.35),pad=dict(even=.3)),
  ids=dict(fabric=[14,16,17,18,19,20,21,27,28,31,44,45,50],
   pad=[0,3],                                                                           # back (both halves share one place in the texture) and the mesh under the straps
   keep=[7,42,62,119,158,125,130, 26,69,129,154,160,199,205, 12,37,41,53,61,64,128,                # bottle, light sticks, paracord
    23,24,34,38,46,54,55,57,66,67,68,71,75,78,79,81,82,83,84,88,89,90,91,92,94,104,106,113,114,115,116,121,122,123,126,134,143,144,146,150,152,155,157,171,184,191,192,194,195,203,213,218,262,268,269,270,271,272,273,274,275]),       # buckles, carabiners
  draw=[("web",[(66,604,162,655),(856,426,911,478),(733,540,813,603),(494,884,558,914),(638,884,700,914),(492,968,559,1000),(638,968,700,1000),(655,1000,687,1023),(500,1000,541,1023),(203,368,232,512),(64,833,94,932),(958,756,986,1016)]),
   ("keep",[(13,[(2,538),(60,521),(115,514),(170,519),(230,538)]),(13,[(38,562),(70,551),(115,546),(160,551),(196,570)]),                       # zippers
    (14,[(430,244),(415,300),(402,350),(392,400),(390,460),(384,512),(379,560),(379,640),(381,700),(386,760),(394,830),(400,880),(412,950),(430,1022)]),
    (12,[(31,195),(31,280),(31,400),(34,500)]),(12,[(733,290),(733,400),(733,500)]),(13,[(1000,430),(995,560),(995,660),(1000,740)]),(5,[(880,580),(882,700),(882,1000)]),
    (588,930,606,948)])])])
