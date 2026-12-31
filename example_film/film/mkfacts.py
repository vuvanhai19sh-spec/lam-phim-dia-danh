"""facts.json: what every clip shows, written after looking at it.  file|stage|light|subject|side|height|w|time|view|proof|shows"""
import json,storyb
T='landmark: Charles Bridge in Prague, Gothic bridge tower at the Old Town end, stone arches, rows of statues on the walls'
C='landmark: Prague Castle and St Vitus Cathedral on the hill above the river, statues of the Charles Bridge on both sides'
N='landmark: Charles Bridge in Prague by night, statues on the walls, lamps between them, castle or the Lesser Town towers ahead; title of the clip says so'
G='source: film of the City of Prague (Hlavni mesto Praha) about the lamplighter, filmed in the streets of the Old Town; the city shows him under his real name'
S='source: Bohemia Street View, winter walk through Prague; title and labels of the clip name the place'
B='landmark: arches and lamps of the Charles Bridge above the Vltava'
W=f"""a0||||||w|day|air, whole bridge from the Old Town side, castle on the hill, water tower on the right|{T}|bridge,river,arches,castle,city
35998794b|||||||day|air, near, crowded roadway leads to the bridge tower|{T}|bridge,people,tower,river
a1||||||w|day|air, whole bridge from the Lesser Town side, slanted, roofs of the Old Town behind|{T}|bridge,river,arches,tower,city
17629889|the tower view|none|the bridge from end to end|top|elevated||day|from the top of the Old Town tower, bridge full of people, a boat, castle hill|{T}|bridge,view from the tower,people,river
40895525|the tower view|none|the bridge from end to end|left|eye||day|from a boat, stone arches and the tower|{T}|bridge,arches,tower,river
au6|the tower view|none|the bridge from end to end|front|eye||day|near, visitors walk side by side, both walls of the bridge in the picture, statues|{C}|bridge,people,crowd,statues
d18|the Old Town end|none|the way in|back|eye||day|group of visitors gathers below the arch of the Old Town tower|{T}|bridge,tower,arch,people
mus|the Old Town end|none|the way in|front|eye||day|band with horns and a guitar by the wall of the bridge|landmark: stone wall of the Charles Bridge above the Vltava, band of the bridge; title names the bridge|bridge,musicians
xa2|the Old Town end|none|the way in|left|eye||day|close, rack of pictures of an artist, visitors pass|{C}|bridge,artists,pictures,people
40966998|the Old Town end|none|the way in|right|eye||day|statues on both walls, visitors, tower behind|{T}|bridge,statues,people
au|the bronze plate|none|the statue of Saint John of Nepomuk|back|eye||day|group of people waits below the statue|landmark: bronze statue of St John of Nepomuk on the Charles Bridge, castle behind|bridge,statue,line,people
34914812|the bronze plate|none|the statue of Saint John of Nepomuk|front|eye||day|stone base with two bronze plates, visitors pass|landmark: base of the statue of St John of Nepomuk with its two reliefs, Charles Bridge|bridge,bronze plate,people
tou|the bronze plate|none|the statue of Saint John of Nepomuk|left|eye||day|close, a woman lays her hand on the plate, the touched spot shines|landmark: base of the statue of St John of Nepomuk; label of the clip names it|bridge,bronze plate,hand,gold,people
la4|the lamps by day|none|the lamps|right|eye||day|a tall lamp on the wall above the heads of the visitors, wooded hill behind|{C}|bridge,lamps,people
4192592|the lamps by day|none|the lamps|front|eye||day|lamps and statues on both sides of the cobbles, few people|{C}|bridge,lamps,statues
lx|the lamps by day|none|the lamps|left|eye||day|a tall lamp on the wall above the river, visitors, castle|{C}|bridge,lamps,river,castle,people
pb83421|the lamps by day|none|the lamps|low|ground||day|close, the glass of a lamp against a grey sky, burners inside, spires of the castle behind|landmark: gas lamp of the Charles Bridge, towers of St Vitus Cathedral behind; tag of the clip names the bridge|bridge,lamps,glass
34918624|the river side|none|around the lamps|right|ground||day|close, a lamp on an iron arm at the stone wall of the bridge gate|landmark: gate of the bridge tower in the Lesser Town, street name on the wall|bridge,lamps,glass,wall
5680014|the river side|none|around the lamps|left|ground||day|water birds on the river before the arches of the bridge|{T}|bridge,arches,river,birds
39368454|the river side|none|around the lamps|front|eye||day|towers at the end of the bridge and a lamp on the wall|landmark: two towers at the Lesser Town end of the Charles Bridge|bridge,tower,lamps
pb92414|the lamps at dusk|dusk|the light goes|left|ground||dusk|dark outline of the bridge and its tower before the last light|{T}|bridge,river,tower
41326793|the lamps at dusk|dusk|the light goes|right|eye||dusk|a lamp burns under a grey evening sky, castle, heads of visitors|{C}|bridge,lamps,lit lamp,castle
41549697|the lamps at night|night|the lit lamps|top|ground||night|lit castle on the hill, bridge below it, river|landmark: Prague Castle above the Vltava, arches of the Charles Bridge below|bridge,castle,river
e36|the lamps at night|night|the lit lamps|front|eye||night|lit lamps on both sides of the almost empty roadway, lit towers at the end|{N}|bridge,lamps,lit lamp,tower
pg0|the lamps at night|night|the lit lamps|low|ground||night|close, looking up at a lit lamp before the bridge tower|{T}; film of the City of Prague|bridge,lamps,lit lamp,glass,tower
ev4|the lamps at night|night|the lit lamps|right|eye||night|lamp above the wall, people below|{N}|bridge,lamps,lit lamp,people
st|a few streets away|night|the lamplighter at work|low|ground||night|lamp at old steps between two walls, snow, statue|{S}|lamps,lit lamp,street,snow
pgf|a few streets away|night|the lamplighter at work|front|eye||night|the lamplighter in cape and cap walks towards us with his pole, wet street|{G}|lamplighter,cape,cap,pole,street
sst|a few streets away|night|the lamplighter at work|right|ground||night|close, lit lamp on an iron bracket at a house|{S}|lamps,lit lamp,glass,street
pgl|a few streets away|night|the lamplighter at work|right|elevated||night|close, dark lamp behind glass begins to burn|{G}|lamps,gas flame,light comes up
su1|a few streets away|night|the lamplighter at work|back|eye||night|lamp beside a path in the snow|{S}|lamps,lit lamp,snow,street
pgb|a few streets away|night|the lamplighter at work|left|eye||night|the lamplighter walks down a street with the pole on his shoulder|{G}|lamplighter,cape,pole,street
e14|the crowd|night|the crowd on the bridge|back|eye||night|visitors fill the roadway below a lamp and two statues|{N}|bridge,people,crowd,lamps
pg4|the crowd|night|the crowd on the bridge|left|eye||night|a man watches the lamplighter at a tall lamp|{G}|lamplighter,people,lamps,watching
e39|the crowd|night|the crowd on the bridge|right|eye||night|backs of a crowd that moves to the gate of the Lesser Town towers|landmark: two lit towers at the Lesser Town end of the Charles Bridge, statue on the wall|bridge,people,crowd,tower
ni5|the crowd|night|the crowd on the bridge|top|ground||night|near, lit arches of the narrow bridge above the water|{T}|bridge,arches,river
ev1|the crowd|night|the crowd on the bridge|front|eye||night|a man walks towards a lit lamp, no lamplighter|{N}|bridge,lamps,lit lamp,people
sn3|the empty bridge|night|winter on the bridge|front|eye||night|snow on the roadway, a few people far away, two rows of lit lamps|{S}; label Karluv most|bridge,snow,empty,lamps,room
ni4|the empty bridge|night|winter on the bridge|left|ground||night|narrow bridge with its lit arches from far across the water|{T}|bridge,arches,lamps,lit lamp,river
sn6|the empty bridge|night|winter on the bridge|right|eye||night|two lit lamps above the snow, nobody on the roadway, gate of the Lesser Town ahead|{S}; label Karluv most|bridge,lamps,lit lamp,snow,empty
e26|the empty bridge|night|winter on the bridge|back|eye||night|close, a phone films the crowd on the bridge|{N}|bridge,phone,people,crowd
41549694|the last look|night|the answer|low|ground||night|close, lit lamp, bridge tower behind|landmark: street that leads to the Lesser Town tower of the Charles Bridge|bridge,lamps,lit lamp,tower
e30|the last look|night|the answer|back|eye||night|crowd before the arch of the Old Town tower|{T}|bridge,people,crowd,tower
n11|the last look|night|the answer|left|ground|w|night|whole bridge with its lit arches and their light on the river|{T}|bridge,arches,river,lights"""
AWAY=('st','pgf','sst','pgl','su1','pgb','pg4')
LOGO={'yt/sky':dict(name='SkySquid',boxes=[[.42,0,.58,.07],[.934,.885,1,1]]),**{f'yt/{k}':dict(name='Bohemia Street View',boxes=[[.84,.92,1,.98],[0,.92,.07,.98]]) for k in ('snow','sst','sup')}}
K='zone light set side height whole'.split();cl={};Z={}
F={a[0]:a[1:] for a in (l.split('|') for l in W.splitlines())};ROUTE=[];OP=3
for s in storyb.S:
    a=F[s['file']];cl[s['file']]=dict(place='city' if s['file'] in AWAY else 'bridge',time=a[6],view=a[7],proof=a[8],shows=a[9].split(','),inside=False)
    k=s['src'].replace(chr(92),'/').split('/')
    if k[-2]=='yt':cl[s['file']]['origin']=storyb.ORIGIN[k[-1][:-4]]
    if (lg:=LOGO.get('/'.join(k[-2:])[:-4])):cl[s['file']]['logo']=lg
    if s['no']>OP:
        Z[s['no']]=dict(zip(K,a[:6]));Z[s['no']]['whole']=bool(a[5])
        if a[0] not in ROUTE:ROUTE.append(a[0])
M={'01':['bridge'],'02':['people'],'03':['bridge'],'04':['view from the tower','arches','crowd'],'05':['tower','musicians','artists','statues'],'06':['line','bronze plate','gold','hand'],'07':['lamps','glass'],'08':['glass'],'09':['castle'],'10':['lit lamp'],'11':['lamplighter','cape','cap','pole'],'12':['light comes up','snow','lamplighter'],'13':['crowd','lamplighter'],'14':['snow','room'],'15':['lit lamp','phone'],'16':['crowd','bridge']}
json.dump(dict(note='Written after looking at every clip.',landmark='bridge',route=ROUTE,shots=Z,opening=OP,need={'*':['bridge'],**{k:['bridge','city'] for k in ('11','12','13')}},elsewhere=dict(words='a few streets away',lines=['11','12','13']),limits={},scenes={},rest={},must=M,clips=cl),open('facts.json','w',encoding='utf8'),ensure_ascii=False,indent=1);print(len(cl))
