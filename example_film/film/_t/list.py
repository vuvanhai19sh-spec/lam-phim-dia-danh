import storyb as S
for (_,s) in S.C:
    p=s['src'].replace('\\','/').split('02_FOOTAGE/')[1][:-4].replace('px/','');print('|'.join([s['file'],p,str(s['source_in']),str(s['speed']),str(s['crop'] or ''),str(s['stab'] or '')]))
