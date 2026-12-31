import json,html
d=json.load(open('script.json',encoding='utf8'));e=html.escape
H={'air':'1. Mở màn: nhìn từ trên trời','down':'2. Đỉnh tháp, rồi xuống chân tháp','enter':'3. Bước ra giữa cầu','inside':'4. Những ngọn đèn','out':'5. Chiều tối, gặp người thắp đèn','night':'6. Buổi tối, khép lại'}
C=[('appeal','Cuốn hút'),('originality','Mới lạ'),('story','Có chuyện'),('information','Chắc nguồn'),('narration','Hợp lời kể'),('length','Hợp 3–5 phút')]
AN=[('Người thắp đèn bị bảo về nhà','Có người thắp tay những ngọn đèn khí trên cầu. Người tới xem đông quá, thành phố phải dời lịch của ông sang tháng 1.'),
('Chỗ đồng vàng','Ai cũng xoa một tấm đồng dưới chân tượng thánh. Yếu vì các nguồn nói khác nhau về tục này. Đã dùng làm một đoạn ngắn.'),
('Ba mươi tượng, phần lớn là bản sao','Tượng gốc cất ở nơi khác. Yếu vì không nguồn nào thống nhất còn bao nhiêu tượng gốc.')]
o=['''<meta charset=utf8><style>@page{margin:12mm}body{font:10.5pt Segoe UI,Arial;color:#222;line-height:1.36}h1{margin:0;font-size:20pt}h2{margin:18px 0 5px;color:#1d6b5f;font-size:13.5pt;break-after:avoid}h3{margin:12px 0 2px;font-size:11pt;color:#666;break-after:avoid}
.r{display:flex;gap:16px;padding:5px 0;border-bottom:1px solid #ddd;break-inside:avoid}.r div{flex:1}.e{font-weight:600}table{border-collapse:collapse;width:100%;font-size:10pt;break-inside:avoid}td,th{border:1px solid #ccc;padding:4px 6px;text-align:left;vertical-align:top}th{background:#eef5f3}.p{color:#8a5a00}ul{margin:4px 0;padding-left:20px}p{margin:4px 0}img{width:40%;margin:3px 0}</style>
<h1>Người thắp đèn bị bảo về nhà</h1><p>Cầu Charles, Praha, Cộng hòa Séc. Nội dung viết theo khung V2.0, chờ bạn duyệt.</p>
<h2>Nơi này có gì riêng</h2><ul><li>37 ngọn đèn trên cầu cháy bằng khí gas. Thành phố nói không cây cầu nào khác trên thế giới còn như vậy.</li><li>Tháng 12 hằng năm có người mặc đồng phục xưa, cầm sào tre đi thắp từng ngọn.</li><li>Người xem đông tới mức cầu bị tắc. Tháng 11/2026 thành phố dời ông sang 9–31/1/2027. Chuyện đang diễn ra ngay mùa đông này.</li><li>Đèn vốn tự sáng. Không có ông, cầu vẫn sáng.</li></ul>
<h2>Cảnh miễn phí đã xem tận mắt</h2><img src="img/toan.jpg"> <img src="img/thap.jpg"><br><img src="img/dong.jpg"> <img src="img/ong.jpg"><br><img src="img/thap_den.jpg"> <img src="img/dem.jpg">
<h2>Ba hướng kể và điểm</h2><table><tr><th>Hướng</th>'''+''.join(f'<th>{v}</th>' for _,v in C)+'<th>Tổng /100</th></tr>']
for (t,x),a in zip(AN,d['angles']): o.append(f"<tr><td><b>{t}</b>{' (chọn)' if a.get('chosen') else ''}<br>{x}</td>"+''.join(f"<td>{a['marks'][k]}</td>" for k,_ in C)+f"<td><b>{a['score']}</b></td></tr>")
o.append('''</table><p><b>Vì sao chọn hướng 1:</b> chuyện mới, có người thật, có cảnh thật, và chính bề ngang của cây cầu là câu trả lời.</p>
<h2>Câu hỏi dẫn cả phim</h2><p>Vì sao một thành phố lại bảo người thắp đèn của mình về nhà?</p>
<h2>Dàn ý</h2><table><tr><th>Phần</th><th>Việc của nó</th><th>Người xem biết thêm</th></tr>
<tr><td>Mở màn</td><td>Tên, điều lạ, câu hỏi</td><td>Năm 2026 không có người thắp đèn</td></tr><tr><td>Nét riêng</td><td>Nhìn từ đỉnh tháp</td><td>Cầu dài hơn năm trăm mét mà chỉ rộng mười mét</td></tr><tr><td>Con người</td><td>Đi vào giữa đám đông</td><td>Hàng người chờ chạm tấm đồng cầu may</td></tr><tr><td>Câu chuyện</td><td>Nhìn lên đèn, rồi gặp ông</td><td>Đèn khí đã bỏ rồi quay lại; cách thắp một ngọn đèn</td></tr><tr><td>Bất ngờ</td><td>Đám đông đứng yên</td><td>Có lúc tắc tới bốn mươi phút</td></tr><tr><td>Khép lại</td><td>Cầu tuyết ban đêm</td><td>Đèn không cần ông, chính người ta muốn xem</td></tr></table>
<h2>Lời dẫn</h2><p>Trái: tiếng Việt. Phải: tiếng Anh sẽ đọc trong phim. <span class=p>Chữ nâu là phần nói về quá khứ.</span></p>''')
p=''
for l in d['lines']:
    if l['part']!=p:p=l['part'];o.append(f'<h3>{H[p]}</h3>')
    k=' p' if l['when']=='past' else '';o.append(f"<div class='r{k}'><div>{e(l['vi'])}</div><div class=e>{e(l['text'])}</div></div>")
n=sum(len(l['text'].split()) for l in d['lines']);q=sum(len(l['text'].split()) for l in d['lines'] if l['when']=='past')
M=[('Mở đầu',10,9),('Kể chuyện',20,18),('Gắn với con người',15,13),('Tò mò',15,13),('Thông tin',15,13),('Cảm xúc',10,8),('Chất lượng biên tập',15,13)]
o.append(f"<p>{n} từ, khoảng 3 phút 50 đến 4 phút 20 giây. Quá khứ chiếm {round(q/n*100)}%.</p><h2>Tự chấm</h2><table><tr><th>Mục</th><th>Tối đa</th><th>Điểm</th></tr>"+''.join(f'<tr><td>{a}</td><td>{b}</td><td>{x}</td></tr>' for a,b,x in M)+f"<tr><th>Tổng</th><th>100</th><th>{sum(m[2] for m in M)}</th></tr></table>")
o.append('''<h2>Chỗ còn yếu</h2><ul><li><b>Người thắp đèn không được quay ngay trên cầu.</b> Phim miễn phí của Tòa thị chính Praha quay ông ở quảng trường Uhelný trh, trong Phố Cổ. Lời dẫn nói thẳng là cách cầu vài con phố.</li><li><b>Phim của Tòa thị chính có phụ đề ở mép dưới.</b> Tôi chỉ lấy phần khung hình phía trên phụ đề, và ghi tên tác giả.</li><li><b>Cảnh từ trên không miễn phí ít.</b> Đủ cho 15 giây mở đầu. Sau đó phim nhìn từ đỉnh tháp.</li><li>Một số phim lấy từ YouTube có nhãn Creative Commons. Nhãn do người đăng tự gắn, tôi chưa xác minh riêng với họ. Sẽ ghi công đầy đủ.</li><li>“Cây cầu duy nhất trên thế giới” là lời của thành phố, nên lời dẫn nói “thành phố nói”.</li><li>Chuyện con thiên nga là lời người thắp đèn kể trên đài phát thanh Séc. Con số bốn mươi phút là lời một ủy viên hội đồng thành phố. Lời dẫn nói rõ ai kể.</li><li>Cảnh có tuyết trên cầu là phim quay từ trước, không phải tháng 1/2027.</li></ul>''')
open('loi_dan.html','w',encoding='utf8').write(''.join(o))
