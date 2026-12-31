"""Charles Bridge, the lamplighter they sent home (frame.md of the skill film-qc)."""
import json,sys
from pathlib import Path
import soundfile as sf
H=Path(__file__).resolve().parent;sys.path[:0]=['@SKILL@/qc/scripts'];import timing
FT=H.parent/'02_FOOTAGE';ST=[.6,1.05];SM=[1,1.12,.015];S2=[1.6,1.2,.02]
def new(file,src,source,source_in,size,group,job,info,drone=False,speed=1,crop=None,stab=None,push=0,**k):return dict(src=str(FT/src),source_in=source_in,speed=speed,stab=stab,push=push,crop=crop,file=file,size=size,group=group,job=job,info=info,source=source,drone=drone,**k)
px=lambda i,t,*a,f=None,**k:new(i,f or f'px/{i}.mp4',i.rstrip('bcd'),t,*a,**k)
yt=lambda n,f,i,t,*a,**k:new(n,f'yt/{f}.mp4','yt:'+i,t,*a,**k)
VID=dict(K='3JqJ1ABN6KU',P='7KjqHikTPQU',N='qVayPGWpP30',W='tDuRVZubItw',O='LN5SV_CGX7I',U='h_DrlGAIe7g',A='25rnDSsaDfo',X='MIKaXsWuofo',E='4D-DpjROiYs',D='dmHPfxhhaqs')
IN=dict(sky='K',pg7='P',nit='N',snow='W',sst='W',sup='W',slow='O',mus='U',aut_c='A',x_n2='X',x_ar='X',eve_c='E',dm='D')
ORIGIN=dict(sky=0,pg7=300,nit=580,snow=2380,sst=1226,sup=60,slow=0,mus=0,aut_c=400,x_n2=850,x_ar=612,eve_c=1150,dm=325)      # second of the whole video at which every section file starts
Y=lambda n,f,t,*a,**k:yt(n,f,VID[IN[f]],t,*a,**k)
C=[ # sentences on the picture, the picture
 (['01'],Y('a0','sky',262,'Toàn','cả cây cầu','Giới thiệu','Cả cây cầu đá, lâu đài trên đồi, tháp nước bên phải',drone=True,speed=.9,crop=[.04,.1,.88])),
 (['02'],px('35998794b',1,'Trung','đầu cầu và tháp','Đèn thắp bằng tay','Người đi kín mặt cầu dẫn tới chân tháp',drone=True,crop=[0,.25,1])),
 (['02', '03'],Y('a1','sky',278.2,'Toàn','cầu nhìn chéo','Câu hỏi','Cây cầu chéo qua sông trước mái nhà phố cổ',drone=True,speed=.6,crop=[.04,.1,.88])),
 (['04'],px('17629889',4,'Toàn','nhìn từ đỉnh tháp','Trông rất rộng','Mặt cầu nhìn từ đỉnh tháp, thuyền trên sông',speed=.8,crop=[0,.3,1])),
 (['04'],px('40895525',1,'Trung','vòm cầu','Mười sáu vòm','Những vòm đá nhìn từ mặt sông')),
 (['04'],Y('au6','aut_c',166.9,'Cận','đám đông','Chỉ rộng ba mươi feet','Người đi kín giữa hai thành cầu',speed=.38,crop=[.05,.1,.8],stab=ST)),
 (['04', '05'],Y('d18','dm',18,'Trung','cổng tháp','Vào từ phố cổ','Nhóm khách tụ lại dưới vòm tháp phố cổ',speed=.6,stab=ST)),
 (['05'],Y('mus','mus',105,'Trung','nhạc công','Có nhạc công','Ban nhạc chơi kèn và đàn bên thành cầu',crop=[.35,.3,.6],stab=ST)),
 (['05'],Y('xa2','x_ar',10,'Cận','giá tranh','Có họa sĩ','Giá tranh của họa sĩ, khách đi qua',speed=.35,crop=[0,.05,.9],stab=ST)),
 (['05', '06'],px('40966998',2,'Trung','tượng','Ba mươi tượng','Hai hàng tượng trên thành cầu nhìn xuống khách')),
 (['06'],Y('au','aut_c',279.2,'Toàn','hàng người chờ','Có một hàng người','Nhóm người đứng chờ dưới chân một bức tượng',speed=.6,crop=[.38,.07,.62],stab=ST)),
 (['06'],px('34914812',5.5,'Trung','bệ tượng','Tấm đồng dưới tượng','Bệ tượng với hai tấm đồng tối màu')),
 (['06'],Y('tou','x_n2',63.9,'Cận','tay chạm tấm đồng','Chỗ sáng như vàng','Một người đặt tay lên tấm đồng, chỗ chạm sáng vàng',speed=.5,crop=[0,.05,.66],stab=ST)),
 (['06', '07'],Y('la4','aut_c',248.5,'Trung','đèn trên đầu khách','Ngước lên','Một cột đèn đứng cao hơn đầu khách, lâu đài phía xa',speed=.4,crop=[0,0,.58],stab=ST)),
 (['07'],px('4192592',40,'Toàn','hai hàng đèn','Ba mươi bảy ngọn đèn','Đèn đứng hai bên mặt cầu ban ngày')),
 (['07'],Y('lx','x_n2',8.2,'Trung','đèn trên thành cầu','Không cầu nào có','Cột đèn trên thành cầu trước sông và lâu đài',speed=.4,crop=[0,0,.88],stab=ST)),
 (['07', '08'],px('pb83421',0,'Cận','lồng kính','Sáu ngọn lửa nhỏ','Bên trong lồng kính thấy rõ các đầu đốt',speed=.4,crop=[0,0,.5])),
 (['08'],px('34918624',4,'Cận','đèn trên tường tháp','Nhện và phù du','Chiếc đèn gắn trên tường đá cổng cầu',crop=[0,0,.5])),
 (['08'],px('5680014',2,'Trung','vòm cầu và chim nước','Con thiên nga','Chim nước bơi trước những vòm cầu',crop=[0,.25,.75])),
 (['08', '09'],px('39368454',.3,'Toàn','tháp cuối cầu','Khí đốt đã trở lại','Tháp cuối cầu và cột đèn trên thành cầu',crop=[0,.3,1])),
 (['09'],px('pb92414',4,'Toàn','bóng cây cầu','Đèn khí tắt năm 1985','Bóng cây cầu tối dần sau hoàng hôn')),
 (['09'],px('41326793',.4,'Trung','đèn lúc chạng vạng','Chọn đèn mới','Một ngọn đèn đã sáng trước lâu đài')),
 (['09'],px('41549697',2,'Toàn','lâu đài trên cao','Chấm từ lâu đài','Lâu đài sáng trên đồi, cây cầu phía dưới')),
 (['09', '10'],Y('e36','eve_c',362,'Toàn','hai hàng đèn sáng','Không ai phải thắp','Đèn đã sáng hai bên mặt cầu trống',stab=ST)),
 (['10'],Y('pg0','pg7',10.1,'Cận','lồng đèn sáng','Đèn tự sáng','Lồng đèn kính sáng trước tháp cầu',speed=.35,crop=[.2,0,.8])),
 (['10'],Y('ev4','eve_c',132.7,'Trung','đèn bên thành cầu','Chuyển sang thắp tay','Ngọn đèn sáng cao trên đầu khách',speed=.35,stab=ST)),
 (['10', '11'],Y('st','sst',.3,'Trung','bậc thang và đèn phố','Cách cầu vài con phố','Ngọn đèn vàng bên bậc thang phủ tuyết giữa hai bức tường',speed=.3,crop=[.34,.14,.6],stab=ST)),
 (['11'],Y('pgf','pg7',36.6,'Trung','người thắp đèn đi tới','Áo choàng đỏ, sào tre','Người thắp đèn áo choàng đỏ cầm sào dài đi trên phố ướt',speed=.38,crop=[.12,.02,.8])),
 (['11', '12'],Y('sst','sst',33.6,'Cận','đèn trên giá sắt','Chiếc vòng nhỏ','Đèn khí treo trên giá sắt của một ngôi nhà',speed=.6,crop=[.42,0,.55],stab=ST)),
 (['12'],Y('pgl','pg7',78.2,'Cận','đèn bật lên','Khí mở, đèn sáng','Trong lồng kính tối, ngọn đèn sáng dần lên',speed=.7,crop=[0,0,.75])),
 (['12'],Y('su1','sup',29,'Trung','lối đi có tuyết','Trời xấu thì chờ','Ngọn đèn bên lối đi phủ tuyết',speed=.32,crop=[.28,.05,.62],stab=ST)),
 (['12', '13'],Y('pgb','pg7',88.0,'Trung','người thắp đèn đi tiếp','Đi tới ngọn sau','Người thắp đèn vác sào đi giữa phố',speed=.48,crop=[.1,0,.8])),
 (['13'],Y('e14','eve_c',146,'Toàn','khách trên cầu','Nghề bị quên','Khách đi kín mặt cầu dưới ngọn đèn và hai pho tượng',speed=.8,crop=[0,.12,.8],stab=ST)),
 (['13'],Y('pg4','pg7',49.2,'Toàn','đứng xem người thắp đèn','Người ta tìm tới anh','Người thắp đèn đứng dưới cột đèn, có người đứng xem',speed=.8,crop=[.12,.02,.8])),
 (['13'],Y('e39','eve_c',396,'Trung','dòng người chen','Theo từng ngọn đèn','Lưng người đi kín mặt cầu về phía cổng tháp',crop=[.05,.3,.68],stab=ST)),
 (['13', '14'],Y('ni5','nit',54,'Cận','vòm cầu và tháp','Chỉ ba mươi feet','Cây cầu hẹp với những vòm sáng trên nước',speed=1.05,crop=[.44,.48,.52])),
 (['14'],Y('ev1','eve_c',57,'Trung','đèn và người đi bộ','Không có người thắp đèn','Một người đi về phía ngọn đèn đã sáng',speed=.9,stab=ST)),
 (['14'],Y('sn3','snow',197,'Toàn','cầu phủ tuyết','Ngày chín tháng một','Mặt cầu phủ tuyết rộng chỗ, hai hàng đèn sáng',speed=.9,crop=[0,0,.9],stab=ST)),
 (['14', '15'],Y('ni4','nit',14,'Toàn','cầu nhìn từ xa','Đèn không cần anh','Cây cầu sáng đèn nằm ngang trên sông đêm')),
 (['15'],Y('sn6','snow',561,'Trung','đèn cuối cầu','Có người hay không','Hai ngọn đèn sáng trên cầu tuyết, không có ai',crop=[.1,.1,.75],stab=ST)),
 (['15', '16'],Y('e26','eve_c',267.1,'Cận','điện thoại giơ lên','Chính ta muốn xem','Một chiếc điện thoại giơ lên quay giữa đám đông',speed=.36,crop=[0,.2,.75],stab=ST)),
 (['16'],px('41549694',3,'Cận','đèn trước tháp cầu','Câu trả lời','Ngọn đèn sáng, tháp cầu phía sau',crop=[.26,0,.44])),
 (['16'],Y('e30','eve_c',30.6,'Trung','đám đông trước tháp','Quá nhiều người hâm mộ','Đám đông tụ lại trước vòm tháp',speed=.8,stab=ST)),
 (['16'],Y('n11','nit',112,'Toàn','cả cây cầu ban đêm','Kết','Cả cây cầu sáng đèn soi xuống sông',speed=1.05,crop=[.3,.3,.6])),
]
AT={'05':2.3,'08':2.3,'11':3.8,'12':2.4,'13':.68,'14':1.3,'15':3.2,'16':.4};REST={}
if (H/'clock.json').exists():q=json.loads((H/'clock.json').read_text());AT,REST=q['at'],q['rest']
L=[dict(id=l['id'],text=l['text']) for l in json.loads((H/'03_STORY/script.json').read_text(encoding='utf8'))['lines']];vo={l['id']:sf.info(str(H/f"04_EDIT/voice/{l['id']}.wav")).duration for l in L}
T=timing.flow(L,vo,[c for c,_ in C],AT,REST);S=[{**s,'line':t['line'],'also':t['also'],'no':i} for i,((_,s),t) in enumerate(zip(C,T['shots']),1)]
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8');json.dump(dict(shots=S,lines=T['lines'],end=T['total']),open(H/'storyb.json','w',encoding='utf8'),ensure_ascii=False,indent=1);g=[b['t0']-a['t1'] for a,b in zip(T['lines'],T['lines'][1:])]
    print(len(S),'shots',T['total'],'s, first word',T['lines'][0]['t0'],'last word',T['lines'][-1]['t1'],'pauses',round(min(g),2),round(sum(g)/len(g),2),round(max(g),2));print([(l['id'],round(l['t0'],1),round(x,1)) for l,x in zip(T['lines'],g+[0])])
