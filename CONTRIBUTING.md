# Contributing

Use Python 3.12 and a clean virtual environment. Extract VaaniOrbit-Sessions.zip, install `python -m pip install ".[voice,local-stt]" pytest` inside it and run `python test_sessions.py` and `python test_windows_session.py` on Windows. Use a disposable editor for live tests. Never publish personal screenshots, audio, keys or transcripts.

Keep the root launcher sources and the ZIP in sync, preserve the MIT notices and update SHA256SUMS.txt. Open a pull request with the operating system, test commands, expected result and actual result. Hardware results should include model names and input language. Report simulation separately.
