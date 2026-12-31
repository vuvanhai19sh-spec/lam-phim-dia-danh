MASTER TASK — BUILD LOCATION DOCUMENTARY PRODUCTION ENGINE

1. PROJECT OBJECTIVE

Tôi muốn xây dựng một hệ thống sản xuất YouTube video theo phong cách Cinematic Location Documentary.

Nội dung: kể những câu chuyện về địa điểm thực tế trên thế giới, thành phố, đường phố, công trình, vùng đất, địa hình và những địa điểm có câu chuyện đặc biệt.

Phong cách hình ảnh:

* Footage thực tế là xương sống của video.
* Sử dụng drone, aerial, satellite, street-level, tracking shots và close-up.
* Camera thay đổi liên tục giữa góc cao, thấp, trái, phải, trên xuống và các hướng di chuyển.
* Kết hợp footage hiện đại với hình ảnh tư liệu lịch sử khi phù hợp.
* Bản đồ chỉ dùng để giải thích vị trí, địa hình và hành trình.
* Không biến video thành slideshow hoặc video hoạt hình bản đồ.

Mục tiêu mỗi video:

* Thời lượng cơ bản: 3–5 phút.
* Có thể dài hơn nếu câu chuyện và footage đủ tốt.
* Trung bình một shot khoảng 4–5 giây.
* Ưu tiên 4K, sau đó 2.7K và 1080p.
* Mục tiêu 36–60 shot cho video 3–5 phút, điều chỉnh theo nhịp kể chuyện.

2. FIRST ACTION — AUDIT EXISTING SYSTEM

Trước khi viết code:

1. Kiểm tra toàn bộ project hiện tại.
2. Kiểm tra các module đã có về Footage Hub, AI agents, video processing, FFmpeg, metadata, storage và rendering.
3. Kiểm tra khả năng tái sử dụng các module hiện tại.
4. Xác định phần nào đã hoạt động, phần nào còn thiếu và phần nào đang lỗi.
5. Không tạo module mới nếu module hiện có đã giải quyết được chức năng.
6. Không phá vỡ workflow đang hoạt động.
7. Tạo báo cáo kiến trúc và kế hoạch triển khai theo từng phase.

Không chỉ viết tài liệu. Sau khi audit, hãy triển khai trực tiếp.

3. LOCATION RESEARCH ENGINE

Khi nhận một địa điểm:

* Nghiên cứu vị trí địa lý.
* Lịch sử hình thành.
* Những câu chuyện đặc biệt liên quan đến địa điểm.
* Kiến trúc, địa hình và những yếu tố khiến địa điểm khác biệt.
* Những sự kiện hoặc chi tiết có thể tạo thành câu chuyện hấp dẫn.

Mỗi câu chuyện phải có:

* Main hook.
* Narrative question.
* Story progression.
* Key visual moments.
* Ending.

Không viết kịch bản chung chung chỉ để lấp thời lượng.

4. FOOTAGE DISCOVERY ENGINE

Tìm footage thực tế từ nhiều nguồn.

Các nhóm footage phải được tìm riêng:

A. Aerial:

* Drone wide shot.
* Top-down.
* Oblique aerial.
* High altitude.
* City skyline.

B. Drone movement:

* Forward movement.
* Descending.
* Rising.
* Orbit.
* Side movement.
* Fly-through.

C. Ground:

* Street-level.
* Walking POV.
* Tracking shot.
* Vehicle movement.
* People and daily life.

D. Architecture:

* Building exterior.
* Interior.
* Close-up details.
* Historical structures.
* Landmarks.

E. Historical:

* Archival footage.
* Historical photographs.
* Old maps.
* Previous versions of the location.

Ưu tiên chất lượng:

1. 4K.
2. 2.7K.
3. 1080p.

Không chọn footage chỉ vì tiêu đề hoặc metadata có chứa tên địa điểm. Phải kiểm tra nội dung hình ảnh thực tế.

5. VISUAL SHOT EXTRACTION ENGINE

Đây là thành phần cốt lõi.

Quy tắc biên tập:

* Mỗi shot có thời lượng mục tiêu khoảng 4–5 giây.
* Không lấy liên tục các đoạn từ cùng một video nguồn.
* Luân phiên footage từ nhiều nguồn.
* Ưu tiên thay đổi góc nhìn.
* Tránh các shot gần như giống nhau.
* Không sử dụng shot chỉ để lấp thời lượng.

Tạo hệ thống phân loại:

camera_angle:

* aerial
* top_down
* oblique
* left_angle
* right_angle
* low_angle
* ground_level
* close_up
* pov

camera_movement:

* static
* forward
* backward
* ascending
* descending
* orbit
* pan_left
* pan_right
* tracking
* tilt

visual_subject:

* landscape
* city
* street
* building
* architecture
* people
* transport
* landmark
* terrain
* historical_object

Mỗi shot phải có:

* source_id
* shot_id
* start_time
* end_time
* duration
* resolution
* camera_angle
* camera_movement
* visual_subject
* location_match
* visual_quality_score
* duplicate_similarity
* source_reference
* usage_status

6. VISUAL RHYTHM ENGINE

Tạo một hệ thống chọn shot có tư duy đạo diễn.

Ví dụ chuỗi:

1. Aerial wide.
2. Top-down.
3. Oblique aerial.
4. Street-level.
5. Low angle.
6. Side tracking.
7. Architecture close-up.
8. Forward drone.
9. Ground-level people.
10. Aerial reveal.

Đây chỉ là mẫu. Không áp dụng máy móc cho mọi video.

Quy tắc:

* Không lặp góc máy quá nhiều.
* Không lặp cùng một địa điểm trong các shot liền nhau nếu không có lý do.
* Không sử dụng liên tiếp nhiều cảnh có bố cục giống nhau.
* Tạo sự chuyển đổi từ toàn cảnh đến chi tiết.
* Shot phải liên quan đến câu narration tại thời điểm xuất hiện.
* Ưu tiên visual storytelling thay vì chỉ thay cảnh ngẫu nhiên.

Tạo Visual Similarity Detection để nhận diện các cảnh gần giống nhau.

Có thể sử dụng:

* FFmpeg.
* OpenCV.
* Perceptual hashing.
* CLIP hoặc mô hình vision đang có.
* Scene detection.

Ưu tiên tận dụng các mô hình đã cài đặt trong hệ thống.

7. FOOTAGE QUALITY CONTROL

Kiểm tra:

* Độ phân giải thực.
* Frame rate.
* Bitrate.
* Motion blur.
* Noise.
* Camera shake.
* Compression artifacts.
* Watermarks.
* Black frames.
* Duplicate frames.
* Visual relevance.

Không được đánh giá một video là 4K chỉ vì metadata ghi 3840x2160 nếu hình ảnh thực chất là upscale hoặc chất lượng thấp.

8. STORY-DRIVEN FOOTAGE SELECTION

Không được tìm 50 shot ngẫu nhiên rồi ghép thành video.

Mỗi shot phải có nhiệm vụ trong câu chuyện:

* Establishing shot.
* Location introduction.
* Geographic context.
* Historical context.
* Visual evidence.
* Detail reveal.
* Transition.
* Ending shot.

Ví dụ: câu chuyện Broadway.

Khi narration nói về Manhattan, dùng aerial toàn cảnh.

Khi nói về vị trí Broadway, dùng bản đồ và góc quay từ trên cao.

Khi nói về lịch sử con phố, dùng archival footage và ảnh lịch sử.

Khi nói về cuộc sống hiện tại, dùng street-level footage.

Khi nói về kiến trúc, dùng close-up.

Footage phải minh họa đúng địa điểm, đúng thời kỳ và đúng nội dung lời dẫn.

9. SCRIPT ENGINE

Viết kịch bản sau khi đã khảo sát footage.

Cấu trúc đề xuất:

* 0–15 giây: Hook bằng hình ảnh mạnh và câu hỏi hấp dẫn.
* 15–45 giây: Giới thiệu địa điểm và bối cảnh.
* 45–120 giây: Phát triển câu chuyện.
* 120–210 giây: Những chi tiết bất ngờ hoặc góc nhìn ít người biết.
* Phần cuối: Kết luận và hình ảnh kết thúc đáng nhớ.

Đây là cấu trúc tham khảo, không phải khuôn cứng.

Yêu cầu:

* Natural English narration cho khán giả Mỹ.
* Không viết kiểu AI essay.
* Không lặp ý.
* Không bịa sự kiện.
* Không nói những điều hình ảnh không thể chứng minh.
* Kiểm tra thông tin từ nhiều nguồn.

10. AUTOMATIC ROUGH CUT

Sau khi chọn shot và hoàn thành narration:

1. Tạo timeline.
2. Đồng bộ từng shot với narration.
3. Chọn điểm cắt phù hợp.
4. Tránh shot không liên quan.
5. Tạo transitions có kiểm soát.
6. Thêm ambient sound.
7. Thêm music.
8. Cân bằng âm lượng.
9. Tạo subtitle.
10. Export rough cut để kiểm tra.

Sử dụng FFmpeg hoặc hệ thống rendering hiện tại.

Nếu project đang sử dụng Remotion, hãy tận dụng thay vì xây một renderer mới.

11. COPYRIGHT AND SOURCE MANAGEMENT

Không được coi shot dưới 5 giây là tự động được phép sử dụng.

Mỗi asset cần lưu nguồn gốc, chủ sở hữu và điều kiện sử dụng khi có thông tin.

Không thiết kế hệ thống dựa trên việc né Content ID.

Ưu tiên các nguồn có điều khoản sử dụng rõ ràng, public-domain thực sự hoặc giấy phép phù hợp.

12. FINAL QUALITY CONTROL

Trước khi xuất video, chạy kiểm tra:

* Story coherence.
* Footage relevance.
* Visual diversity.
* Resolution.
* Duplicate shots.
* Audio quality.
* Narration synchronization.
* Subtitle synchronization.
* Factual accuracy.
* Source metadata.

Nếu video thiếu footage tốt, phải báo thiếu và đề xuất tìm thêm. Không tự động lấp chỗ trống bằng những cảnh không liên quan.

13. REQUIRED DELIVERABLES

Hãy triển khai thành một workflow có thể chạy thực tế.

Đầu ra mỗi video:

01_RESEARCH/

* Location research.
* Story outline.
* Fact references.

02_FOOTAGE/

* Source metadata.
* Downloaded assets.
* Extracted shots.
* Shot thumbnails.

03_STORY/

* Final script.
* Narration.
* Shot-to-narration mapping.

04_EDIT/

* Timeline.
* Rough cut.
* Subtitle.
* Audio.

05_EXPORT/

* Final video.
* QC report.
* Asset manifest.

14. EXECUTION RULES

* Làm việc trực tiếp trên project hiện tại.
* Ưu tiên hoàn thành từng phase.
* Không dừng lại sau khi viết kế hoạch.
* Sau mỗi phase, chạy test và báo kết quả.
* Không báo hoàn thành khi chưa chạy thử thực tế.
* Không tạo dữ liệu giả để chứng minh hệ thống hoạt động.
* Khi có lỗi, tìm nguyên nhân và sửa.
* Không xây dựng quá phức tạp nếu một giải pháp đơn giản đáp ứng tốt hơn.

MỤC TIÊU CUỐI CÙNG:

Tôi chỉ cần nhập tên một địa điểm hoặc chủ đề.

Hệ thống phải có khả năng nghiên cứu, xác định câu chuyện phù hợp, tìm footage thực tế, phân tích các góc quay, chọn shot, xây dựng timeline, viết narration và tạo video documentary 3–5 phút.

Hãy bắt đầu bằng việc audit project hiện tại, sau đó triển khai phiên bản MVP hoàn chỉnh bằng một địa điểm thử nghiệm. Chọn địa điểm có nguồn footage phong phú để kiểm tra toàn bộ pipeline.
