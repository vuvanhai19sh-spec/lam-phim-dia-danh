# lam-phim-dia-danh

Một skill duy nhất để làm phim địa danh 3 đến 5 phút từ cảnh quay miễn phí: chọn địa danh, viết lời dẫn, nghĩ cảnh, tìm cảnh, giọng đọc, dựng, kiểm lỗi, ảnh bìa, phụ đề, đăng video.

(English: one skill for Claude Code or Codex that makes 3 to 5 minute landmark films from free footage, with a strict quality gate of about 150 tests. Start with `SKILL.md`.)

Kho này không kèm cảnh quay và file âm thanh. Mỗi người tự tải và tự kiểm tra quyền dùng của từng cảnh.

# Cài đặt

## Cài vào Claude Code
Chạy trong thư mục skills: `git clone https://github.com/vuvanhai19sh-spec/lam-phim-dia-danh`. Hoặc chép cả thư mục `lam-phim-dia-danh` vào `C:\Users\<tên máy>\.claude\skills\`. Mở phiên mới, gõ `/lam-phim-dia-danh` hoặc nói "làm phim địa danh về ...".

## Cài vào Codex
Chép cả thư mục vào `C:\Users\<tên máy>\.codex\skills\` (hoặc `.agents\skills\` trong thư mục dự án). Nếu bản Codex của bạn không đọc skill, bảo nó: "Đọc file SKILL.md trong thư mục này và làm theo".

## Phần mềm cần có
1. Windows, Git Bash, Python 3.12 trở lên, FFmpeg và ffprobe trong PATH, card NVIDIA (bản đang chạy: RTX 3060 Ti 8 GB).
2. `pip install -r requirements.txt`
3. Python riêng có torch và open_clip để so hình (đường dẫn ghi trong `config.json`, mục `venv`).
4. Giọng đọc: Ming-3.0-tts 0.5B, xem `references/voice.md`.

## Bắt đầu
1. Chép `config.example.json` thành `config.json`, sửa đường dẫn cho đúng máy.
2. `python scripts/setup.py` ghi đường dẫn vào chỗ cần.
3. `python qc/scripts/test_gate.py`: dòng cuối phải là `OK`.
4. Làm theo `references/road.md`.
