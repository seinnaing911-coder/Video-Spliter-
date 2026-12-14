# ClipFive Requirements

- The app accepts common video uploads including MP4, MOV, MKV, AVI, WEBM and M4V.
- Each uploaded video is split into sequential five-minute segments; the final segment may be shorter.
- The app shows processing progress and clear error states.
- The result lists each generated part with its filename and approximate size.
- Each part can be downloaded independently.
- All parts can be downloaded as one ZIP archive.
- The repository remains a Python/Streamlit project that can be pushed to GitHub.
- Processing is temporary and session-scoped; no permanent user account or database is required for this version.
