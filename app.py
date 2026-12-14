import io
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="ClipFive — Video Splitter",
    page_icon="✂",
    layout="wide",
    initial_sidebar_state="expanded",
)

MAX_UPLOAD_MB = 2048
SEGMENT_SECONDS = 5 * 60


def format_duration(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def run_command(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, check=False)


def probe_duration(path: Path) -> float:
    result = run_command(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ]
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "FFprobe could not read this file.")
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise RuntimeError("The video duration could not be detected.") from exc


def split_video(source: Path, output_dir: Path, duration: float, progress_bar, status_box):
    parts = []
    total_parts = max(1, (int(duration) + SEGMENT_SECONDS - 1) // SEGMENT_SECONDS)
    stem = source.stem

    for index, start in enumerate(range(0, int(duration), SEGMENT_SECONDS), start=1):
        end = min(start + SEGMENT_SECONDS, duration)
        output = output_dir / f"{stem}_part_{index:02d}.mp4"
        status_box.info(f"Processing part {index} of {total_parts} · {format_duration(start)} → {format_duration(end)}")
        result = run_command(
            [
                "ffmpeg", "-y", "-ss", str(start), "-i", str(source),
                "-t", str(end - start), "-map", "0", "-c", "copy",
                "-avoid_negative_ts", "make_zero", str(output),
            ]
        )
        if result.returncode != 0:
            # A keyframe-safe fallback handles files where stream-copy seeking fails.
            result = run_command(
                [
                    "ffmpeg", "-y", "-ss", str(start), "-i", str(source),
                    "-t", str(end - start), "-map", "0", "-c:v", "libx264",
                    "-preset", "veryfast", "-c:a", "aac", str(output),
                ]
            )
        if result.returncode != 0 or not output.exists():
            error = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "Unknown FFmpeg error"
            raise RuntimeError(error)
        parts.append(output)
        progress_bar.progress(min(index / total_parts, 1.0))

    status_box.success(f"Completed · {len(parts)} parts ready")
    return parts


def build_zip(parts: list[Path]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for part in parts:
            archive.write(part, arcname=part.name)
    return buffer.getvalue()


st.markdown(
    """
    <style>
    :root { color-scheme: dark; }
    .stApp { background: #0b1020; }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { background: #11182b; border-right: 1px solid #24304a; }
    .hero { padding: 2.3rem 0 1.4rem; }
    .eyebrow { color: #8fa8ff; font-size: .78rem; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; }
    h1 { font-size: clamp(2.4rem, 6vw, 4.8rem) !important; letter-spacing: -.06em; line-height: .98 !important; margin: .4rem 0 1rem !important; }
    .hero p { color: #aeb9d1; max-width: 650px; font-size: 1.08rem; line-height: 1.65; }
    .badge { display: inline-block; border: 1px solid #30436c; background: #182442; padding: .42rem .7rem; border-radius: 999px; color: #c9d5ff; font-size: .82rem; }
    .card { background: #121b31; border: 1px solid #243657; border-radius: 18px; padding: 1.2rem 1.3rem; margin: .6rem 0 1rem; }
    .part-label { color: #94a4c7; font-size: .86rem; }
    .part-name { font-weight: 700; color: #eef3ff; overflow-wrap: anywhere; }
    .stDownloadButton button, .stButton button { border-radius: 10px; font-weight: 700; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## ✂ ClipFive")
    st.caption("၅ မိနစ်စီ အပိုင်းခွဲရန် ရိုးရှင်းသော video tool")
    st.divider()
    st.markdown("### လုပ်ဆောင်ပုံ")
    st.markdown("1. Video ဖိုင်တင်ပါ\n2. Split Video ကိုနှိပ်ပါ\n3. အပိုင်းများကို download လုပ်ပါ")
    st.divider()
    st.caption("FFmpeg stream-copy ဖြင့် မူရင်း quality ကို ထိန်းထားရန် ကြိုးစားပေးသည်။")

st.markdown('<div class="hero"><div class="eyebrow">FAST · PRIVATE · 5-MINUTE CUTS</div><h1>Video ကို<br>အပိုင်းခွဲပါ။</h1><p>အရှည်ကြီး video တစ်ခုကို တစ်ချက်နှိပ်ရုံနဲ့ ၅ မိနစ်စီ အပိုင်းများအဖြစ် ခွဲပြီး တစ်ပိုင်းချင်း သို့မဟုတ် ZIP ဖိုင်တစ်ခုလုံးအဖြစ် ရယူပါ။</p><span class="badge">တစ်ပိုင်း = 05:00</span></div>', unsafe_allow_html=True)

uploaded = st.file_uploader(
    "Video ဖိုင်ရွေးပါ",
    type=["mp4", "mov", "mkv", "avi", "webm", "m4v"],
    help=f"အများဆုံး {MAX_UPLOAD_MB} MB အထိ",
)

if uploaded is None:
    st.info("စတင်ရန် video ဖိုင်တစ်ခုကို ဒီနေရာသို့ ဆွဲချပါ သို့မဟုတ် Browse files ကိုနှိပ်ပါ။")
else:
    file_size_mb = uploaded.size / (1024 * 1024)
    st.markdown(f"**ရွေးထားသောဖိုင်:** `{uploaded.name}` · `{file_size_mb:.1f} MB`")
    split_clicked = st.button("✂ Split Video", type="primary", use_container_width=True)

    if split_clicked:
        if file_size_mb > MAX_UPLOAD_MB:
            st.error(f"ဖိုင်အရွယ်အစား {MAX_UPLOAD_MB} MB ထက် မကျော်ရပါ။")
        else:
            work_dir = Path(tempfile.mkdtemp(prefix="clipfive_"))
            source = work_dir / uploaded.name
            output_dir = work_dir / "parts"
            output_dir.mkdir()
            source.write_bytes(uploaded.getbuffer())
            progress = st.progress(0)
            status = st.empty()
            try:
                with st.spinner("Video ကို စစ်ဆေးနေသည်…"):
                    duration = probe_duration(source)
                st.caption(f"Detected duration · {format_duration(duration)}")
                parts = split_video(source, output_dir, duration, progress, status)
                st.session_state["parts"] = parts
                st.session_state["zip_bytes"] = build_zip(parts)
                st.session_state["source_name"] = Path(uploaded.name).stem
            except FileNotFoundError:
                st.error("FFmpeg/FFprobe မတွေ့ပါ။ Server တွင် FFmpeg install လုပ်ထားရန် လိုအပ်ပါသည်။")
            except Exception as exc:
                st.error(f"Processing failed: {exc}")
            finally:
                # Keep generated files in memory for downloads; source is no longer needed.
                try:
                    source.unlink(missing_ok=True)
                except OSError:
                    pass

parts = st.session_state.get("parts", [])
if parts:
    st.divider()
    left, right = st.columns([2, 1])
    with left:
        st.subheader(f"{len(parts)} parts ready")
        st.caption("အောက်တွင် အပိုင်းတစ်ခုချင်းစီကို download လုပ်နိုင်ပါသည်။")
    with right:
        st.download_button(
            "⬇ Download ZIP",
            data=st.session_state["zip_bytes"],
            file_name=f"{st.session_state.get('source_name', 'video')}_5min_parts.zip",
            mime="application/zip",
            use_container_width=True,
        )

    for index, part in enumerate(parts, start=1):
        if part.exists():
            size_mb = part.stat().st_size / (1024 * 1024)
            st.markdown('<div class="card">', unsafe_allow_html=True)
            col_a, col_b, col_c = st.columns([0.12, 0.58, 0.3])
            with col_a:
                st.markdown(f"### {index:02d}")
            with col_b:
                st.markdown(f'<div class="part-name">{part.name}</div><div class="part-label">{size_mb:.1f} MB · up to 05:00</div>', unsafe_allow_html=True)
            with col_c:
                st.download_button("Download", data=part.read_bytes(), file_name=part.name, mime="video/mp4", key=f"download_{index}", use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

st.caption("Tip: မူရင်းဖိုင်မပျက်ပါ။ အပိုင်းများကို server session အတွင်းသာ ယာယီသိမ်းထားပြီး session ပြီးလျှင် ဖယ်ရှားနိုင်ပါသည်။")
