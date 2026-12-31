Đúng. Vấn đề ở đây không chỉ là Claude chọn footage sai, mà là cách nó phân bổ hình ảnh theo lời dẫn đang quá máy móc.
Ví dụ:
Lời nhắc đến nhà thờ → cả đoạn chỉ toàn nhà thờ.
Lời nhắc đến dòng sông → kéo dài liên tiếp các cảnh sông.
Lời nhắc đến đường phố → cả đoạn chỉ có đường phố.
Lời nhắc đến cây cầu → liên tục đổi góc quay cây cầu nhưng thực chất vẫn là một ý hình ảnh.
Đó là kiểu dựng minh họa từng câu, không phải kể chuyện bằng hình ảnh. Người xem sẽ thấy lặp, đơn điệu và mất cảm giác đang khám phá một thành phố.
Cách sửa là tách hình ảnh khỏi từ khóa trong lời dẫn. Một câu có thể mở ra nhiều lớp hình ảnh, miễn là chúng cùng phục vụ một ý nghĩa và nối được với nhau.
Mình đã xem bản thử 5. Video dài khoảng 3 phút 43 giây. Có thể thấy vấn đề khá rõ:
70–75s: Hai cảnh liên tiếp đều tập trung vào thuyền trên sông.
100–115s: Ba cảnh liên tiếp đều là cầu Dom Luís I, dù có thay đổi góc máy.
115–125s: Lại quay về nhiều cảnh sông và thuyền.
140–145s: Tiếp tục thêm cảnh thuyền và mặt sông.
50–65s: Gạch azulejos và các bức tranh gạch được khai thác khá sát nhau.
Không phải tất cả những đoạn này đều sai. Vấn đề là chúng chưa tạo được đủ tiến triển về mặt hình ảnh. Đổi góc máy không đồng nghĩa với đổi nội dung hình ảnh.
Cách dựng mình muốn áp dụng
Mình đề xuất nguyên tắc Visual Storytelling – kể chuyện bằng chuỗi hình ảnh, thay vì minh họa từng câu.
Ví dụ, với đoạn:
“Port wine takes its name from Porto. But the grapes grow far up the Douro Valley, and the barrels traditionally rested over here, in Gaia.”
Không nên dựng toàn cảnh sông, thuyền và hầm rượu liên tục. Có thể triển khai:
1. Toàn cảnh Porto
Đặt người xem vào thành phố mang tên loại rượu.
Establishing shot
2. Vườn nho Douro Valley
Mở rộng không gian ra nơi sản xuất nho.
Geographical context
3. Thuyền rabelo
Cho thấy cách rượu được vận chuyển.
Historical action
4. Hầm rượu Gaia
Đi vào nơi lưu trữ và ủ rượu.
Destination detail
5. Chi tiết bên trong hầm
Kết thúc bằng con người và hoạt động thực tế.
Human detail
Đây là một chuỗi hình ảnh có liên kết, nhưng mỗi cảnh bổ sung một thông tin mới.
Bộ quy tắc phải áp dụng cho Claude
Mình muốn Claude tuân theo 6 nguyên tắc:
Không dựng theo từ khóa: Nhắc đến nhà thờ không có nghĩa là phải chiếu nhà thờ suốt đoạn.
Một ý lớn có nhiều lớp hình ảnh: Toàn cảnh, kiến trúc, chi tiết, con người, hoạt động và bối cảnh.
Không lặp nội dung chỉ để đổi góc quay: Nếu hai cảnh truyền tải cùng một thông tin thì phải cân nhắc bỏ một cảnh.
Không trộn hình ảnh vô nghĩa: Cảnh khác chủ thể vẫn phải bổ sung cho câu chuyện đang kể.
Mỗi cảnh phải có nhiệm vụ: Giới thiệu, giải thích, chứng minh, tạo cảm xúc hoặc chuyển tiếp.
Xem cả chuỗi trước khi duyệt: Đánh giá sự đa dạng và tiến triển của toàn đoạn, không chỉ đánh giá từng footage riêng lẻ.
Một điểm mình muốn nhấn mạnh: Không nên ép mỗi câu phải có một chủ thể hình ảnh khác nhau. Có những lúc cần giữ cùng một chủ thể qua 2–3 cảnh để người xem hiểu rõ hơn. Nhưng mỗi cảnh phải đưa thêm thông tin hoặc góc nhìn mới.
Theo mình, chưa cần viết lại toàn bộ narration Porto. Lời dẫn hiện tại vẫn có thể giữ. Phải sửa hệ thống chuyển lời dẫn thành chuỗi hình ảnh trước, sau đó mới quyết định câu nào thực sự cần sửa để hỗ trợ hình ảnh.
Mình có thể viết một MASTER PROMPT cho Claude để tái cấu trúc toàn bộ video Porto theo nguyên tắc này, yêu cầu nó phân tích timeline hiện tại, phát hiện cảnh trùng ý, rồi đề xuất timeline mới trước khi tự ý thay footage.
