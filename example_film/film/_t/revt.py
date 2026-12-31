import re
T='''drone, whole building on the river, title readable
drone, front lies level with the dome in the middle as two of everything is said
drone, one end of the building near, roofs behind, as one half is named
drone, front against the light, both sides equal, as the fold in the middle is told
drone, dome in the middle and a tall roof with spires on each side, as named
drone, row of roofs from above as the chambers are named
drone, full length on the bend of the river as nine hundred feet is said
drone, side of the square, last flight as the words come down to the square
square with the rider statue, two people walk by, as the square is named
white stone front mirrored in the pool as the soft limestone is told
blocks of different shade around the windows, near, as the new stones are told
yellow tram in front of the building as the number two tram is named
people walk along the building as workers and visitors are named
two visitors on the steps of the main door as the visitors are counted
group on the red stairs, one takes a photo, as the tour begins
red carpet and gold walls from above as red carpet is named
painted ceiling straight up as everybody looks up
gold lamp foot and columns, near, on the way to the hall
two visitors climb the last steps on the way to the middle
sign with crossed-out camera before the dome hall as you can't film it is said
visitors in the lounge with the red seat as the tour turns north
tall wooden doors under a gold arch as the upper house is named
rows of seats as the seats of the noblemen are named
wall painting in a gold frame, near, while nobody had voted is said
gold arches and balconies as the twin chamber is told; it is the same chamber as before
carved ceiling and balconies while the lawmakers are counted; it is the upper house, the other one is not filmed
brass holders with numbers, near, as they are named
red vault of the corridor outside the chamber as the cigars stay outside
visitors by the windows listen as the number is remembered
doors open on the red corridor as people go back to the cigar
visitors walk along the stained glass as the story goes on
crystal lamp beside the red column, near, as the Havana is named
visitors listen under the arches as one house is told
empty chairs and desks, one man between them, as the chairs are named
group at the end of the corridor as people like you is said
column and arches as tour after tour is told
two men hold up phones in the chamber, near, as the phones are named
golden ceiling and tall windows on the way out as the ticket is named
person on the Buda hill looks over the river as the river is crossed
person at a coin telescope, near, as you can't tell is said
dome and spires, near, as the same spires are named
building above the river, a barge passes, as the architect is named
roofs and the building across the river as Steindl's death is told
river and unlit building from the air just before the lights
windows light up in the evening as the lights are named
two dark figures below the lit wall as the dark days are told
lit middle part, near, as the question comes back
corner of the lit building as the lost things are named
whole golden building and its light on the water as everybody else is named
lit building in the dark city from the air, wide, slow, fades out'''
t=open('rev.py',encoding='utf8').read();a=t.index("T='''");b=t.index("'''.split");t=t[:a]+"T='''"+T+t[b:];t=t.replace('brooklyn_1440p','charles_1440p');open('rev.py','w',encoding='utf8').write(t);print(len(T.split('\n')))
