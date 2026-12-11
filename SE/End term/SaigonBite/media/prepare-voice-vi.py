"""Prepare isolated Vietnamese voiceover beats for SaigonBite_Demo.mp4.

Takes the raw recording (`Bamos Coffee & Tea 9.m4a`) or an already-denoised
48 kHz mono WAV (`--clean-wav`), suppresses background cafe noise via RNNoise
+ vocal EQ, slices the 9 demo beats cleanly to remove retakes/pauses, applies
EBU R128 loudness normalization (`-16 LUFS` at 48 kHz mono), and writes WAV
files + `media/raw/audio/segments.json` consumed by `record-demo.mjs` and
`mux-demo.py`.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import shutil
import struct
import subprocess
import tempfile
import wave

HERE = pathlib.Path(__file__).resolve().parent
RAW_AUDIO_DIR = HERE / "raw" / "audio"
DEFAULT_M4A = pathlib.Path.home() / "Downloads" / "Bamos Coffee & Tea 9.m4a"
TARGET_SR = 48000


BEATS: list[dict] = [
    {
        "id": "01_vi_intro",
        "file": "01_vi_intro.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [(0.50, 25.18, 0, 0.0)],
        "text": (
            "Em xin chào thầy Phạm Thái Kỳ Trung. Em là Ngô Lâm Tiến, đại diện Team G4 "
            "gồm em, Thành và Phú, sẽ trình bày demo sản phẩm SaigonBite — nền tảng đặt "
            "đồ ăn bếp tập trung cho TP.HCM, xây dựng trên ASP.NET Core MVC .NET 8, "
            "EF Core và Bootstrap 5, hỗ trợ song ngữ Anh–Việt cho khách nội địa và du lịch."
        ),
    },
    {
        "id": "02_vi_hubs_ucb",
        "file": "02_vi_hubs_ucb.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [(25.96, 44.88, 0, 0.0)],
        "text": (
            "Tại màn hình Hubs, mức tải bếp được tính trực tiếp từ tổng đơn Confirmed và "
            "Preparing chia cho công suất tối đa. Hub tải dưới 30% tự động giảm giá 10% "
            "Quiet Kitchen theo BR7; từ 90% trở lên hệ thống từ chối nhận đơn mới theo BR8."
        ),
    },
    {
        "id": "03_vi_admin_crud_uca",
        "file": "03_vi_admin_crud_uca.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [(45.14, 49.58, 0, 0.0)],
        "text": "Admin sẽ có toàn quyền CRUD thương hiệu, thực đơn, hub và xóa mềm.",
    },
    {
        "id": "04_vi_local_ucd",
        "file": "04_vi_local_ucd.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [(50.25, 64.82, 0, 0.25), (65.52, 73.14, 0, 0.0)],
        "text": (
            "Khách nội địa Lan Nguyễn đăng nhập bằng số điện thoại, chọn bếp trung tâm và "
            "thêm món vào giỏ. Trang Checkout tính phí ship theo Distance Engine từng km và "
            "chỉ cho chọn 1 voucher theo BR11; theo BR13 khách nội địa có đủ MoMo, VNPay, ZaloPay và COD."
        ),
    },
    {
        "id": "05_vi_place_edit_br17",
        "file": "05_vi_place_edit_br17.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [
            (73.54, 77.72, 0, 0.20),
            (78.82, 81.70, 0, 0.35),
            (84.22, 89.46, 0, 0.0),
            (89.65, 95.02, 10, 0.0),
        ],
        "text": (
            "Khi đặt đơn, hệ thống lưu lại snapshot thời điểm đặt tại bếp và mưa lớn theo BR7. "
            "BR17: trong lúc đơn còn ở trạng thái Placed, khách vẫn có thể chỉnh số lượng món "
            "và tính lại tổng tiền dựa đúng trên snapshot đã lưu."
        ),
    },
    {
        "id": "06_vi_deliveries_ucf",
        "file": "06_vi_deliveries_ucf.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [
            (96.88, 107.40, 0, 0.24),
            (108.36, 110.12, 0, 0.24),
            (110.70, 112.24, 0, 0.24),
            (112.86, 115.20, 0, 0.0),
        ],
        "text": (
            "Nhân viên bếp xác nhận đơn qua các bước Confirmed, Preparing và Ready; mọi chuyển "
            "trạng thái hợp lệ đều ghi nhận bản ghi kiểm toán. Sau đó Admin/Delivery nhận đơn, "
            "chuyển sang Đang giao, xác nhận đã thu tiền mặt COD theo BR14 và hoàn tất giao thành công."
        ),
    },
    {
        "id": "07_vi_tourist_br13",
        "file": "07_vi_tourist_br13.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [
            (116.32, 121.00, 0, 0.03),
            (121.84, 125.60, 0, 0.10),
            (126.00, 129.06, 0, 0.0),
        ],
        "text": (
            "Với luồng khách du lịch, Emmanuel Wilson đăng nhập bằng hộ chiếu và email. "
            "Tại trang Checkout, khách nhập tên khách sạn và số phòng; quy tắc BR13 lập tức "
            "lọc phương thức thanh toán, chỉ còn Apple Pay, PayPal và COD."
        ),
    },
    {
        "id": "08_vi_admin_reports_br5",
        "file": "08_vi_admin_reports_br5.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [
            (130.06, 140.25, 0, 0.09),
            (140.66, 146.36, 0, 0.0),
        ],
        "text": (
            "Trong trang quản trị Admin, nhóm kiểm chứng đủ 2 báo cáo: R1 doanh thu theo danh mục "
            "món và phương thức thanh toán (loại trừ đơn hủy/thất bại) cùng R2 hiệu ứng Hub "
            "kết hợp biểu đồ Chart.js trực quan và nút bật/tắt phụ phí mưa lớn BR5 (+10.000đ)."
        ),
    },
    {
        "id": "09_vi_qa_close",
        "file": "09_vi_qa_close.wav",
        "speaker": "Ngô Lâm Tiến (524H0195)",
        "voice": "real-voice-isolated",
        "pieces": [(146.72, 163.76, 0, 0.0)],
        "text": (
            "Cuối cùng là toàn bộ 142 automated tests của hệ thống gồm 134 unit tests và "
            "8 integration tests, cùng với 11 kịch bản Playwright E2E đạt 100% không lỗi, "
            "xác minh trọn vẹn 18 Business Rules và 53 User Stories. Cảm ơn thầy đã theo dõi."
        ),
    },
]


def denoise_m4a_to_clean_wav(m4a_path: pathlib.Path, out_wav: pathlib.Path) -> None:
    """Decode m4a -> 48kHz mono WAV -> RNNoise -> vocal EQ."""
    import pyrnnoise  # type: ignore

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = pathlib.Path(tmpdir)
        raw_wav = tmp / "raw_48k.wav"
        rnn_wav = tmp / "rnn_48k.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(m4a_path),
                "-ar",
                str(TARGET_SR),
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(raw_wav),
            ],
            check=True,
        )
        denoiser = pyrnnoise.RNNoise(sample_rate=TARGET_SR)
        for _ in denoiser.denoise_wav(str(raw_wav), str(rnn_wav)):
            pass
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(rnn_wav),
                "-af",
                "highpass=f=90,equalizer=f=220:width_type=o:width=1.2:g=-2,"
                "equalizer=f=3200:width_type=o:width=1.5:g=2.5",
                "-ar",
                str(TARGET_SR),
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(out_wav),
            ],
            check=True,
        )


def splice_beat(
    samples: list[int],
    sr: int,
    pieces: list[tuple[float, float, int, float]],
    out_wav: pathlib.Path,
) -> int:
    """Assemble splice segments with raised-cosine fades, then loudnorm to -16 LUFS at 48kHz."""
    buf: list[int] = [0] * int(0.06 * sr)
    for t0, t1, xfade_ms, pause_s in pieces:
        i0 = max(0, int(t0 * sr))
        i1 = min(len(samples), int(t1 * sr))
        seg = list(samples[i0:i1])
        fade = min(int(0.012 * sr), max(1, len(seg) // 4))
        for k in range(fade):
            w = 0.5 * (1.0 - math.cos(math.pi * k / fade))
            seg[k] = int(round(seg[k] * w))
            seg[len(seg) - 1 - k] = int(round(seg[len(seg) - 1 - k] * w))
        if xfade_ms > 0 and len(buf) >= int(xfade_ms * sr / 1000):
            xf = int(xfade_ms * sr / 1000)
            for k in range(xf):
                w = k / xf
                buf[len(buf) - xf + k] = int(
                    round(buf[len(buf) - xf + k] * (1.0 - w) + seg[k] * w)
                )
            buf.extend(seg[xf:])
        else:
            buf.extend(seg)
        if pause_s > 0:
            buf.extend([0] * int(pause_s * sr))
    buf.extend([0] * int(0.10 * sr))

    tmp_wav = out_wav.with_name(f".tmp_{out_wav.name}")
    with wave.open(str(tmp_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(struct.pack(f"<{len(buf)}h", *buf))

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(tmp_wav),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=7",
            "-ar",
            str(TARGET_SR),
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ],
        check=True,
    )
    tmp_wav.unlink(missing_ok=True)
    with wave.open(str(out_wav), "rb") as wf:
        return int(round(wf.getnframes() / wf.getframerate() * 1000))


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare clean VI voiceover beats")
    parser.add_argument("--m4a", type=pathlib.Path, default=DEFAULT_M4A)
    parser.add_argument("--clean-wav", type=pathlib.Path, default=None)
    parser.add_argument("--out-dir", type=pathlib.Path, default=RAW_AUDIO_DIR)
    args = parser.parse_args()

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    # Remove any legacy audio files before regenerating the 9 beats
    for old in out_dir.iterdir():
        if old.is_file() and (old.suffix in {".wav", ".mp3"} or old.name == "segments.json"):
            old.unlink()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = pathlib.Path(tmpdir)
        clean_wav = args.clean_wav
        if clean_wav is None:
            if not args.m4a.exists():
                raise SystemExit(f"Missing input recording: {args.m4a}")
            clean_wav = tmp / "clean_48k.wav"
            print(f"Denoising {args.m4a} with RNNoise + vocal EQ...")
            denoise_m4a_to_clean_wav(args.m4a, clean_wav)

        with wave.open(str(clean_wav), "rb") as wf:
            sr = wf.getframerate()
            assert sr == TARGET_SR, f"Expected {TARGET_SR} Hz WAV, got {sr}"
            raw = wf.readframes(wf.getnframes())
        samples = list(struct.unpack(f"<{len(raw) // 2}h", raw))

        manifest: list[dict] = []
        total_ms = 0
        for beat in BEATS:
            out_wav = out_dir / beat["file"]
            dur_ms = splice_beat(samples, sr, beat["pieces"], out_wav)
            total_ms += dur_ms
            manifest.append(
                {
                    "id": beat["id"],
                    "speaker": beat["speaker"],
                    "voice": beat["voice"],
                    "file": beat["file"],
                    "durationMs": dur_ms,
                    "text": beat["text"],
                }
            )
            print(f"  {beat['file']:28s} {dur_ms:6d} ms ({dur_ms / 1000:.2f}s)")

        (out_dir / "segments.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"Wrote {len(manifest)} beats ({total_ms / 1000:.2f}s narration) -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
