"""Hazard 4 Pillbox hard shell backpack (Black). Coordinates as if each texture were 1024 px, numbers from parts.py pillbox; B, P turn pixels of the 1900 px map into them. Panels 4 and 5 are the molded shell. The metal side frame stays black, the yellow rings stay."""
k=1024/1900; B=lambda *v:tuple(q*k for q in v); P=lambda *v:[(x*k,y*k) for x,y in v]
C=dict(angle=25,
 untouched=[],
 textures={
  'Backpac_Pillbox_d':dict(fabric_width=5,soft=True,
   ids=dict(fabric=[1,2,3,4,5,6,9],pad=[0,7,8,10,11,25,26,31,55],web=[16,17,18,19,20,21,22,23,24,27,30,32,33,34,35,38,39,40,41,42,43,53,54,57,58,65,67,69],
    keep=[12,13,14,15,36,37,49,50,51,52,70,71,72,73,48,60,61,68,140,141,111,112,178,170,188,116,205,198],
    hard=[28,29,44,45,46,47,56,59,106,104,98,100,82,83,99,103,108,109,110,113,114,115,151,166,163,174,91]),
   draw=[("web",[P((50,1150),(410,1150),(408,1365),(46,1365)),B(46,1384,414,1420)],[2]),("keep",[P((229,1448),(268,1487),(229,1526),(190,1487)),B(42,944,68,1010)],[2]),
    ("web",[B(0,1624,1622,1688),B(0,1858,1303,1892)],[1]),("web",[B(630,1346,1127,1380),B(630,1549,1424,1614)],[3])]),
 })
