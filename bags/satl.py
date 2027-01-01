"""Mystery Ranch SATL Bridger (foliage original; rolled mat, axe and bottle keep their color). Coordinates as if the texture were 1024 px. ids: numbers from parts.py satl 0 panels."""
C=dict(obj="BP_Mystery_Ranch_SATL_Drop_lod0",angle=25,toward_front=(0,1,0),
 colors=["multicam","black","ranger_green","olive_drab","woodland","coyote"],
 materials=[dict(texture="Backpack_Mystery_Ranch_SATL_Bridger_Assault_d",normal="Backpack_Mystery_Ranch_SATL_Bridger_Assault_n",fabric_width=5.5,seed=1,
  shade=dict(fabric=dict(even=.35),web=dict(even=.35),pad=dict(even=.3)),
  ids=dict(fabric=[42,45,47,50,56,61,67,92,93],web=[65],
   pad=[2,7,8,14,18,36,39],                                                                   # mesh, and the back with its pad: both halves of the bag share one half in the texture
   keep=[1,13,16,23,24,82,116,149,152,176,182, 21,22,33,34, 11,41,55,71,78,79,104,113,114,115,117,123,126,129,146,153,205,          # mat with its bands, axe, bottle and blue tape
    20,27,29,49,69,80,83,84,86,89,100,118,119,120,122,124,127,131,136,140,142,143,144,148,150,159,160,167,168,169,170,171,177,179,186,187,189,190,191,192,193,194,197,199,200]),     # buckles
  draw=[("web",[(613,375,635,502),(10,391,75,410),(61,362,84,438),(255,391,440,410),(362,428,382,600),(399,428,419,600),(437,428,457,600),(757,424,920,447),(754,462,920,484),(752,500,919,524),(886,359,921,380),[(848,560),(914,566),(912,588),(850,580)],
    [(19,746),(107,750),(108,841),(21,848)],[(257,1003),(395,985),(445,1003),(257,1023)]]),
   ("keep",[(733,559,770,580),(149,567,209,588)])])])
