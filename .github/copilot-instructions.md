# Copilot / AI agent instructions for this repo

Short actionable guide so an AI coding agent can become productive quickly in this realtime demo.

## Big picture (what this app is)
- Frontend: a small static UI in `static/` (`index.html`, `app.js`) that captures mic audio (24 kHz mono), sends audio frames and chunked images over a WebSocket, and renders events, messages and audio playback.
- Backend: `server.py` is a FastAPI app that mounts `static/`, accepts WebSocket connections at `/ws/{session_id}`, and creates a Realtime session per connection using `agents.realtime.RealtimeRunner`.
- Agents: `agent.py` defines the domain logic (pizza-ordering MVP) using `RealtimeAgent` and `function_tool`-decorated helpers. `get_starting_agent()` returns the initial agent.

## Key files to inspect (fast path)
- `server.py` — WebSocket manager (session lifecycle), event serialization, audio/image handling, mounts static files.
- `agent.py` — Agents, tools (inventory/order_state), `get_starting_agent()`; contains the main logic to change when customizing behavior.
- `static/app.js` — Client-side message/event handling, audio capture and playback; shows the exact messaging protocol the server expects.
- `static/index.html` — UI; useful for manual testing and getUserMedia notes.
- `pyproject.toml` / `requirements.txt` — dependency hints (OpenAI Agents SDK, FastAPI, uvicorn). Python target >=3.12.
- `README.md` — human-facing but contains some broken/legacy commands; prefer `server.py` and the uvicorn example below.

## Run / dev workflow (executable steps)
- Required env: `OPENAI_API_KEY` (server loads it via `dotenv` in `server.py`).
- Start dev server (two options seen in repo):
  - Run the module directly: `python server.py` (this file runs uvicorn when executed as __main__).
  - Or run uvicorn directly for reloading: `uvicorn server:app --reload --host 0.0.0.0 --port 8000 --ws-max-size 16777216` (server.py sets ws_max_size=16MB; the frontend may send large image data URLs).
- Browser: open `http://localhost:8000` (getUserMedia requires HTTPS or localhost).
- Logs: `logging.basicConfig(level=logging.INFO)` in `server.py` — check stdout for lifecycle and event errors.

## Data flows & protocol details (important) — follow these precisely
- WebSocket endpoint: `/ws/{session_id}` — client creates session id locally (see `app.js`).
- Audio from client: JSON message { "type": "audio", "data": [int16_samples...] } — server converts to bytes using struct.pack and calls session.send_audio(). Sample rate: 24000 Hz, mono, pcm16.
- Image upload modes:
  - Single message (smaller images): client sends `{"type":"image","data_url":<dataUrl>,"text":<prompt>}` — server wraps as `input_image` + `input_text` and calls `send_user_message`.
  - Chunked upload (large images): sequence `image_start` (id,text) -> many `image_chunk` (id,chunk) -> `image_end` (id). The client uses ~60KB chunk sizes and the server accumulates chunks then forwards as `input_image`.
- Control messages: `interrupt` (stop playback/response), `commit_audio` (ask server to commit current input buffer to expedite response).
- Events back to client: server serializes RealtimeSessionEvent and sends JSON objects with `type` and payloads; for audio responses the server base64-encodes pcm16 data under `audio`.

## Agent / tool conventions (how to modify or add behavior)
- Tools are plain Python functions decorated with `@function_tool(name_override=...)` in `agent.py` and then passed into a `RealtimeAgent(..., tools=[...])` list.
- State: demo uses a process-global `ORDER_STATE` dict (simple MVP). If you add multi-session usage, scope state per session/thread.
- Hand-offs: `RealtimeAgent.handoffs` use `realtime_handoff(...)` to connect agents. `get_starting_agent()` returns the initial agent used by the server.
- Model config: `RealtimeRunner.run(model_config={...})` is used in `server.py` to set initial realtime model settings (voice, modalities, turn_detection, etc.). Modify here to change model behavior or voice.

## Repo-specific conventions & gotchas
- Audio sample-rate is fixed at 24000 in both client and server audio pipeline — changing this requires coordinating `app.js` and model config.
- The UI expects a JSON array of int16 samples for `type: 'audio'`. Do not send floats.
- Large data transport: image chunking + uvicorn `ws_max_size` increase is used; missing that will cause dropped images or connection errors.
- The code uses `dotenv` to load `.env` but `.gitignore` shows an unresolved merge marker — fix `.gitignore` before committing so `.env` isn't accidentally checked in.
- `pyproject.toml` lists `openai-agents[voice]>=0.3.3`. If adding new dependencies, prefer editing `pyproject.toml` (this repo uses modern packaging) and/or update `requirements.txt` if CI/tests expect it.

## Useful search tokens for navigating codebase
Search for: `RealtimeRunner`, `RealtimeAgent`, `get_starting_agent`, `ORDER_STATE`, `image_start`, `image_chunk`, `image_end`, `ws_max_size`, `OPENAI_API_KEY`, `function_tool`, `send_audio`, `send_user_message`.

## Small examples (copy-paste-ready JSON snippets)
- Audio frame from client:
  { "type": "audio", "data": [0, -123, 456, ...] }
- Chunked image start/append/end (client):
  { "type": "image_start", "id": "img_abc", "text": "caption" }
  { "type": "image_chunk", "id": "img_abc", "chunk": "datachunk..." }
  { "type": "image_end", "id": "img_abc" }

## What to change when customizing the demo
- Agent behavior: edit `agent.py` (tools, prompts, handoffs). Keep `get_starting_agent()` as the entrypoint used by `server.py`.
- Model/runtime config: edit the `model_config` passed to `RealtimeRunner.run()` in `server.py`.
- Frontend/testing: modify `static/app.js` for capturing different audio settings, or to test new message types.

If anything above is unclear or you want more detail (examples of adding a tool, switching to per-session order state, or test harnesses), tell me which area to expand and I will iterate.
