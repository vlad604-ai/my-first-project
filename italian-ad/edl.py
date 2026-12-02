# Edit decision list — output timeline in seconds (cuts on the music's beat grid: 0.14 + k*0.5)
FPS = 30
DUR = 20.0
PRE = 0.35   # handle before each cut (for dissolves)
# id, out_start, out_end, src_start, crop_center_x (0..1, for landscape sources), zoom_from, zoom_to, grade_extra
CLIPS = [
    ("4353",  0.00,  2.14, 4.0, 0.69, 1.00, 1.08, "eq=brightness=0.02:gamma=1.05"),  # Paris by night, Eiffel tower beacon
    ("4350",  2.14,  4.14, 1.6, 0.40, 1.10, 1.02, "eq=brightness=0.04:gamma=1.12"),  # warm evening terrace
    ("2433",  4.14,  5.39, 0.5, 0.50, 1.00, 1.08, ""),                      # pasta, cherry tomatoes, basil
    ("22746", 5.39,  6.14, 2.0, 0.50, 1.06, 1.00, ""),                      # wine, cheese, bread, grapes (vertical)
    ("52407", 6.14,  7.14, 4.0, 0.50, 1.00, 1.06, ""),                      # red wine pour on black
    ("44008", 7.14,  9.14, 0.6, 0.45, 1.00, 1.10, ""),                      # margherita fresh out of the oven
    ("42472", 9.14, 11.14, 1.6, 0.47, 1.04, 1.00, ""),                      # chef tossing pizza dough
    ("42478",11.14, 13.14, 3.6, 0.55, 1.00, 1.07, ""),                      # chef spreading mozzarella
    ("12171",13.14, 15.14, 0.6, 0.50, 1.00, 1.06, ""),                      # parmesan on spaghetti (vertical source)
    ("51653",15.14, 16.64, 0.6, 0.17, 1.06, 1.00, ""),                      # candle-lit table, red wine
    ("51643",16.64, 20.00, 7.0, 0.45, 1.00, 1.06, ""),                      # elegant couple toasting
]
# scene boundaries get a longer dissolve
SCENE_CUTS = {4.14, 9.14, 15.14}
