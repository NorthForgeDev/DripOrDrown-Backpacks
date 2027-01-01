"""LBT-2670 Slim Field Med Pack (Black). Coordinates as if each texture were 1024 px, numbers from parts.py lbt2670; B turns pixels of the 1900 px map into them. The white cross patch stays."""
k=1024/1900; B=lambda *v:tuple(q*k for q in v)
C=dict(angle=25,
 untouched=[],
 textures={
  'bp_medpack_d':dict(fabric_width=5,soft=True,seed=3,
   ids=dict(fabric=[1,2,3,4,5,7,8,9,22,24],pad=[0,6],web=[10,11,12,13,14,15,16,17,18,19,20,21,23,25,26,27,28,29,30],
    hard=[36,37,39,195,40,41,97,100,205,207,208,210,59,61,62,63,71,78,66,82,85,87,90,92,102,119,125,45,83,103,108,148,121,180,178]),
   draw=[("keep",[B(299,1629,461,1786)],[1]),
    ("web",[B(147,1222,611,1282),B(147,1330,611,1390),B(155,1438,604,1498)],[1]),
    ("web",[B(1243,y,1357,y+h) for y,h in((1193,60),(1297,60),(1407,60),(1510,60),(1621,60),(1721,60),(1830,62))],[4]),
    ("web",[B(1413,y,1526,y+h) for y,h in((1152,60),(1264,60),(1365,57),(1473,60),(1576,60),(1685,60),(1791,60))],[5]),
    ("hard",[B(14,452,120,526)],[10])]),
 })
