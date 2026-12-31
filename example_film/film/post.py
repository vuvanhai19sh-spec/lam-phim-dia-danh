"""text file for the upload, from packaging.json and credits.txt: python post.py out.txt"""
import json,sys,re
D=json.load(open('packaging.json',encoding='utf8'));C=open('05_EXPORT/credits.txt',encoding='utf8').read().split('\n',1)[1]
T={l['id']:l for l in json.load(open('03_STORY/plan.json',encoding='utf8'))['lines']};S=json.load(open('03_STORY/plan.json',encoding='utf8'))['shots'];st={}
for s in S:
    for l in(s['line'],*s['also']):st.setdefault(l,[s['t0'],0]);st[l][1]=s['t1']
f=lambda t:'%d:%02d'%divmod(int(t),60)
o=['1. TIÊU ĐỀ (chép dòng dưới)','',D['title'],'','2. MÔ TẢ (chép hết đến dòng có dấu #)','',D['description'],'','CHAPTERS',*[f'{a} {b}' for a,b in D['chapters']],'','#CharlesBridge #Prague #CzechRepublic','','3. THẺ (chép vào ô Thẻ)','',', '.join(D['tags']),'','4. TIÊU ĐỀ DỰ PHÒNG (đổi nếu ít người bấm)','','Why Prague Sent Its Lamplighter Home','The Bridge That Still Burns Gas Every Night','','5. BÌNH LUẬN GHIM (chép cả file "Ghi công (bắt buộc khi đăng).txt" vào bình luận đầu tiên rồi ghim)','','6. GỢI Ý CẮT SHORTS','',*[f"- {f(st[x['from']][0])} đến {f(st[x['to']][1])} | chữ trên hình: {x['screen']} | câu mở đầu: {x['first_line']}" for x in D['shorts']]]
t='\n'.join(o);open(sys.argv[1],'w',encoding='utf-8').write(t);print(len(t.split('2. MÔ TẢ')[1].split('3. THẺ')[0]),'characters description');print(o[-3:])
