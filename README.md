# ClipFive Video Splitter

Streamlit app that splits an uploaded video into five-minute parts and lets you download each MP4 or one ZIP archive.

## Run locally

```bash
sudo apt-get install -y ffmpeg
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

## Deploy from GitHub

Push this folder to a GitHub repository. On Streamlit Community Cloud, select the repository and set the main file to `app.py`. The included `packages.txt` installs FFmpeg on supported deployments.

## Notes

- The final segment is shorter than five minutes when the source duration is not an exact multiple of five.
- Stream copy is attempted first. A re-encode fallback is used if the source's keyframes prevent clean stream-copy seeking.
- Uploaded and generated files are temporary; this version does not permanently store user videos.
