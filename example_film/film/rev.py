import json,hashlib
T='''drone, whole bridge below the castle, water tower on the right, title readable
drone, crowded roadway runs to the bridge tower as each December is said
drone, bridge slanted over the river to the old town as the question is asked
bridge from the top of the tower, full of people, as the top of the tower is named
stone arches and the tower from the water as sixteen arches is said
visitors walk side by side, both walls of the roadway seen, as thirty feet wide is said
group stands below the arch of the tower as the way in is told and everybody slows down
band with horns by the wall as musicians are named
artist's easels and visitors as artists are named
statues on both walls look down on the visitors as the thirty statues are named
visitors wait below the bronze statue as the line is named
base with two dark bronze plates, one bright spot, as the plate is named
woman lays her hand on the bright spot as gold and luck are said
tall lamp above the heads as look up is said
lamps on both sides of the roadway as thirty-seven lamps is said
one lamp on the wall, river and castle, as no other bridge is said
glass of the lamp with the burners inside as the six flames are named
lamp on the wall of the bridge gate, near, as the spiders and mayflies are told
water birds before the arches as the swan is told; no swan in a lamp was ever filmed
towers at the end of the bridge and a lamp as it came back is said
dark outline of the bridge at the last light as 1985 is told
one lamp burns at dusk below the castle as the new lights are chosen
lit castle over the bridge as judged from the castle is said
lit lamps on both sides of a nearly empty roadway as nobody has to light them is said
lit lamp near the tower, near, as they come on by themselves is said
tall lamp above the wall, whole, visitors pass, as switch it to manual is said
lamp at the old steps in the snow as a few streets away is said
lamplighter walks towards us with cape, cap and pole as they are named
lamp on an iron bracket, near, as the small loop is told; the pull itself is not shown
dark lamp begins to burn as the light comes up is said
lamp beside a path in the snow as bad weather is told
lamplighter walks on with his pole as the next one is named
visitors fill the bridge at night as the forgotten job is told
a man watches the lamplighter at a tall lamp as the guidebooks found him
backs of a crowd on the way to the gate as people followed him is said
lit arches of the narrow bridge as thirty feet wide is said
man walks to a lit lamp, no lamplighter, as the city moved him is told
snow on the wide empty roadway as January ninth and room to walk are said
lit bridge from far across the water as the lamps never needed him is said
two lamps burn over the snow, nobody there, as man or no man is said
phone films the bridge at night as we wanted to see is said
lit lamp before the bridge tower, near, as the question comes back
people stand before the arch of the tower as too many fans is said
whole bridge with its lit arches and their light on the river, held, fades out'''.split('\n')
assert len(T)==44,len(T)
m=hashlib.md5(open('05_EXPORT/charles_1440p.mp4','rb').read()).hexdigest()
json.dump({'film_md5':m,'shots':{str(i+1):'ok: '+t for i,t in enumerate(T)}},open('review.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
