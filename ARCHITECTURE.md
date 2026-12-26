# Windows execution path

The [desktop package](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Sessions.zip) contains the MIT Freefall implementation under `src/freefall`. The Windows launcher uses that code directly.

| Stage | Implementation |
| --- | --- |
| Start | `Vaaniqora.cmd` prepares a virtual environment. `vaaniqora.py` and `windows_panel.py` select a task, provider, decision engine and control mode. |
| Capture and speech detection | `audio/sources.py` and `audio/vad.py` provide microphone chunks and detect utterances. |
| Transcription and intent | `audio/voice.py` tests whether a partial request is directed at the agent and sufficiently complete. The default threshold is 0.7 for both decisions. Final speech can update the request. |
| Observe and plan | `brain/prompt.py` and `brain/loop.py` combine the task, available display context and action history. |
| Stream and check | The planner emits lines. `brain/stream_guard.py` handles stream retries. `safety/gate.py` checks actions before input, including approval paths. |
| Act and verify | The Windows backend applies approved inputs in live mode. The loop can use follow-up frames to replan, finish or stop at a limit. Check the actual result before relying on a completion report. |
| Single-app sessions | `orbit_session.py` uses the Rust client and the asyncio WebSocket hub in `server/__init__.py` and `server/session.py`. |
| Talk | `live_coach.py` sends explicitly authorized media through the Gemini Live adapter. Responses are text only. |
| Integrate | The bundled MCP command exposes Freefall tools over stdio. |

A shorter partial interval can increase computational load or hosted speech costs. The browser workspace uses a limited command grammar. Native actions require a desktop session.
