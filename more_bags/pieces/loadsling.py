"""Mystery Ranch NICE Frame Load Sling: green hard case on a black frame. Coordinates as if each texture were 1024 px, numbers from parts.py loadsling.
787 panels: the small ones go by their color (by_panel), the big ones by number."""
def q(*p): return [(404.2+x*.3185,463.5+y*.3185) for x,y in p]                                                   # measured on a crop
def b(x0,y0,x1,y1): return (404.2+x0*.3185,463.5+y0*.3185,404.2+x1*.3185,463.5+y1*.3185)
# Frame, straps and cloth stay plain: olive drab on green camos, ranger green and MultiCam, black on the others and on olive drab.
GREEN=("woodland","emr","flora","atacs_fg","multicam"); DARK=("olive_drab","black","multicam_black","coyote","wolf_gray","ranger_green")
def two(od,black): return {**{c:od for c in GREEN},**{c:black for c in DARK}}
C=dict(angle=25,
 untouched=[],
 textures={
  'item_equipment_backpack_bd_mystery_ranch_nice_load_d':dict(fabric_width=99,soft=True,web_to=two("3e4029","272727"),pad_to=two("383a26","242425"),hard_to=two("353724","222223"),
   by_panel=[("fabric",(56,59,44)),("fabric",(35,34,26)),("fabric",(66,70,51)),("web",(36,32,31)),("web",(28,25,24)),("web",(10,9,8)),("hard",(44,44,44)),
    ("keep",(183,68,45)),("keep",(110,40,26)),("keep",(95,30,20)),("keep",(40,12,7)),("keep",(98,85,46)),("keep",(56,47,24)),("keep",(31,26,12))],
   ids=dict(fabric=[0,7,18,26,37,38,206,207,208,233],pad=[2,8,9,10,13],hard=[15,21,40,45,46,121,98,97,93,222,268,367],keep=[31,34,36,41,43,182,188,242,186,198,200,236,245,380,392,427,439,534,536,586,590],
    web=[1,6,11,14,16,22,32,3,4,5,12,48,17,19,20,24,30,33,47,52,54,62,64,68,70,72,74,76,87,90,91,99,101,106,109,117,118,120,122,123,124,125,126,127,128,129,130,131,133,134,136,137,138,140,143,144,145,150,154,158,159,168,180,181,184,187,191,196,202,203,205]),
   draw=[
    ("web",[(663,800,681,1030),(704,800,725,1030),(745,800,766,1030),(786,800,808,1030),(827.5,800,848.5,1030),(868,800,890,1030)],[1]),
    ("web",[q((70,487),(380,487),(570,490),(650,492),(760,507),(950,503),(1145,483),(1310,500),(1460,498),(1460,566),(1300,556),(1150,547),(940,570),(750,574),(600,551),(380,553),(70,551)),b(1340,385,1396,665)],[6]),
    ("hard",[q((576,442),(640,442),(645,475),(630,480),(630,545),(610,568),(578,560),(575,520),(585,480))],[6]),
    ("web",[b(415,90,795,153),b(415,221,795,289)],[11]),("web",[b(893,20,946,380),b(1004,20,1071,380)],[14]),
    ("keep",[[(489,848),(514,864.5),(514.5,869),(512,888),(516.5,915),(511,908),(505,901.5),(503.5,900),(502.5,905),(500,903),(498,899.5),(497,908.5),(493,909),(484,904)]],[0])]),
 })
