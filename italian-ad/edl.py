# Edit decision list — output timeline in seconds (cuts on the music's beat grid: 0.14 + k*0.5)
FPS = 30
DUR = 20.0
PRE = 0.35   # handle before each cut (for dissolves)
# id, out_start, out_end, src_start, crop_center_x (0..1, for landscape sources), zoom_from, zoom_to, grade_extra
CLIPS = [
    ("4352",  0.00,  2.14, 2.0, 0.47, 1.00, 1.09, ""),                      # Paris, Haussmann corner w/ red awning
    ("4350",  2.14,  4.14, 1.6, 0.40, 1.10, 1.02, "eq=brightness=0.04:gamma=1.12"),  # warm evening terrace
    ("2436",  4.14,  5.64, 0.6, 0.30, 1.02, 1.12, ""),                      # fresh fettuccine macro w/ sage
    ("3800",  5.64,  6.64, 1.2, 0.25, 1.06, 1.00, ""),                      # Italian ingredients
    ("42481", 6.64,  7.64, 3.7, 0.24, 1.00, 1.06, "eq=brightness=0.03:gamma=1.08"),  # pizza on the peel at the oven
    ("42484", 7.64,  9.14, 2.6, 0.50, 1.00, 1.10, ""),                      # hot pizza out of the oven
    ("42469", 9.14, 11.14, 1.5, 0.56, 1.10, 1.02, ""),                      # chef shaping dough
    ("43055",11.14, 13.14, 2.5, 0.47, 1.00, 1.07, ""),                      # chef chopping garlic
    ("12171",13.14, 15.14, 0.6, 0.50, 1.00, 1.06, ""),                      # parmesan on spaghetti (vertical source)
    ("12166",15.14, 17.14, 1.0, 0.50, 1.08, 1.00, ""),                      # table set, plate placed (vertical)
    ("51644",17.14, 20.00, 1.0, 0.47, 1.00, 1.07, ""),                      # candle-lit dinner
]
# scene boundaries get a longer dissolve
SCENE_CUTS = {4.14, 9.14, 15.14}
