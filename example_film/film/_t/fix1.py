import re
p='_t/plan.py';t=open(p,encoding='utf8').read()
def line(k,new):
    global t
    q=[l for l in t.split('\n') if l.startswith(" (") and f"'{k}'" in l];assert len(q)==1,(k,len(q));t=t.replace(q[0],' '+new)
line('a1',"(['01'],Y('a0','sky',262,'Toàn','cả cây cầu','Giới thiệu','Cả cây cầu đá, lâu đài trên đồi, tháp nước bên phải',drone=True,speed=.9,crop=[.04,.1,.88])),")
line('a3',"(['02', '03'],Y('a1','sky',278.2,'Toàn','cầu nhìn chéo','Câu hỏi','Cây cầu chéo qua sông trước mái nhà phố cổ',drone=True,speed=.6,crop=[.04,.1,.88])),")
t=t.replace("Y('au','aut_c',279.6","Y('au','aut_c',280.3").replace("bức tượng',speed=.9,stab","bức tượng',speed=.8,stab")
t=t.replace("Y('lau','aut_c',295.6","Y('lau','aut_c',296.9").replace("lâu đài phía xa',speed=.65,stab=ST","lâu đài phía xa',speed=.5,crop=[.2,0,.75],stab=ST")
t=t.replace("tháp cầu',speed=.5,crop=[.2,0,.8]","tháp cầu',speed=.35,crop=[.2,0,.8]").replace("phủ tuyết',crop=[.28","phủ tuyết',speed=.7,crop=[.28")
line('e28',"(['13'],Y('e14','eve_c',146,'Toàn','khách trên cầu','Nghề bị quên','Khách đi kín mặt cầu dưới ngọn đèn và hai pho tượng',speed=.8,stab=ST)),")
line('41549695',"(['14', '15'],Y('ni4','nit',14,'Toàn','cầu nhìn từ xa','Đèn không cần anh','Cây cầu sáng đèn nằm ngang trên sông đêm')),")
line('ev1',"(['15'],Y('sn1','snow',64,'Cận','một ngọn đèn','Có người hay không','Một ngọn đèn sáng trên thành cầu, không có ai bên cạnh',speed=.6,crop=[.3,.02,.6],stab=ST)),")
t=t.replace("Y('e26','eve_c',267.2","Y('e26','eve_c',267.1").replace("đám đông',speed=.38,crop","đám đông',speed=.36,crop")
open(p,'w',encoding='utf8').write(t)
p='mkfacts.py';t=open(p,encoding='utf8').read()
def f(k,new):
    global t
    q=[l for l in t.split('\n') if l.startswith(k+'|') or l.startswith('W=f"""'+k+'|')];assert len(q)==1,k;t=t.replace(q[0],('W=f"""' if q[0].startswith('W=') else '')+new)
f('a1',"a0||||||w|day|air, whole bridge from the Old Town side, castle on the hill, water tower on the right|{T}|bridge,river,arches,castle,city")
f('a3',"a1||||||w|day|air, whole bridge from the Lesser Town side, slanted, roofs of the Old Town behind|{T}|bridge,river,arches,tower,city")
f('e28',"e14|the crowd|night|the crowd on the bridge|back|eye||night|visitors fill the roadway below a lamp and two statues|{N}|bridge,people,crowd,lamps")
f('41549695',"ni4|the empty bridge|night|winter on the bridge|left|ground||night|narrow bridge with its lit arches from far across the water|{T}|bridge,arches,lamps,lit lamp,river")
f('ev1',"sn1|the empty bridge|night|winter on the bridge|low|eye||night|close, one lit lamp above the wall, nobody beside it|{S}; label Karluv most|bridge,lamps,lit lamp")
t=t.replace("'07':['lamps','lit lamp']","'07':['lamps','glass']")
open(p,'w',encoding='utf8').write(t)
