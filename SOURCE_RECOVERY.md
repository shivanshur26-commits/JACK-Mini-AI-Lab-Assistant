# J.A.C.K. V1.0 — Source recovery edition

**Project:** Mini AI Lab Assistant — Shivanshu Rawat, B.Voc. Robotics and Automation, Central University of Rajasthan.

This is a **recovery package, not the exact original repository or a hardware-validated release**. It uses the available JACK conversation, attached terminal transcripts, source audits, project report and original CAD script attachments. The latest demo ran on Raspberry Pi 4 Model B (4 GB), Raspberry Pi OS/Debian 13, Python 3.13.5, a 7-inch HDMI screen, USB microphone, Camera Module 3 Wide and INA219.

The original final backup was created successfully on the Pi:
```
/home/jackadmin/JACK/backups/JACK_V1_Demo_Final_20261217_113335.tar.gz
/home/jackadmin/JACK/backups/JACK_V1_Demo_Final_20261217_113335.tar.gz.sha256
```
It included `rapid_demo voice vision config`, was about 115 KB, and passed gzip integrity testing. The actual archive bytes were **not provided in the chat and were not found in the available Library**. Its filename and terminal output alone cannot restore it. The backup also predates the later startup/camera fixes, so those would need to be checked separately against the live files. Earlier backup: `backups/JACK_Rapid_Demo_20261217_094805.tar.gz` (rapid_demo only).

## What is included and how to interpret it

See `recovery/manifest.json` for **per-file provenance**, status, source references and the missing-file inventory. `recovery/validation.txt` records the checks performed on this edition; `recovery/SHA256SUMS` verifies included files. Transcript recovery preserves visible source lines; original line endings, invisible characters and final byte identity are not guaranteed.

| Status | Meaning |
| --- | --- |
| RECOVERED_TRANSCRIPT | Full displayed source extracted, with transcript formatting stripped |
| RECOVERED_EARLIER_SNAPSHOT | Complete earlier source/configuration; later edits may be missing |
| RECOVERED_PATCHED | Displayed source plus documented correction applied |
| EXACT_ATTACHMENT | Original attached file or archive member, bytes preserved |
| RECOVERED_FRAGMENT | Visible source excerpt only, stored as evidence |
| PARTIALLY_RECOVERED | Known source portions retained; missing implementation reconstructed |
| RECONSTRUCTED | New implementation guided by observed behavior and known interfaces |
| NEW_RECOVERY_METADATA | New recovery documentation, setup aids, tests or directory markers |
| MISSING | Known original artifact not available; no fabricated replacement presented as original |

### Main application (original paths)
- `voice/microphone.py`, `voice/runtime.py`, `vision/camera.py`, `voice/azure_quota.py`, `config/path_security.py` and `tests/test_azure_quota.py`: recovered source listings.
- `voice/online_stt.py`, `voice/azure_transport.py`, `config/voice_config.py`: earlier full audit snapshots. Do not assume the final live Azure security/binding code is identical. Cloud services must remain disabled until the original source and tests can be recovered and reviewed.
- `voice/offline_stt.py`: earlier full code plus latest printed methods, with missing path/security bindings and other portions reconstructed. The untouched earlier snapshot is saved in `recovery/historical`.
- `voice/hybrid_stt.py`, `voice/wake_word.py`: partially recovered, remaining implementation newly written.
- `voice/audio_resampler.py`, `voice/audio_stream.py`, `config/process_security.py`, `config/online_path_security.py`: reconstructed, **not** exact original hardened/concurrency-tested implementations.
- `rapid_demo/app.py`, `voice_controller.py`, `response_engine.py`: reconstructed GUI/worker/local response engine. The exact original complete files were not visible; known response strings and controls are preserved. The final visibility fix for power telemetry is implemented by reserving its space before the canvas. Experimental wake activation uses Vosk with competing phrases and 0.80 confidence as in the independent validation; the actual final threshold and exact last implementation are not recoverable.
- `rapid_demo/camera_controller.py`: complete pre-fix listing and the subsequently shown window-management patch: borderless 1024×600 preview, topmost/lift/focus, deferred first update, return-to-root focus.
- `rapid_demo/power_monitor.py`: source class recovered; printed CLI test tail reconstructed. It reads INA219 at I2C address 0x40 and reports voltage/current/power. These readings represent the monitored circuit, not a calibrated battery percentage. With the Pi externally powered, earlier 10–11 mA values did not measure total Pi current.
- `start_jack.sh`: recovered original launcher; original report states the launch path `/home/jackadmin/JACK`. `recovery/JACK.desktop` is a new desktop entry reproducing the launch behavior.
- `config/voice.json`: preserved earlier 1.0.3 snapshot with one inferred runtime correction to use `ggml-base-q5_1.bin` for the demo; unmodified earlier JSON is in `recovery/historical/voice_1.0.3.json`. Other metadata counters/verification flags describe historical testing and are not claims about this recovered package. The reconstructed demo controls wake word independently of the baseline config. Earlier hardware/system version files and logs are included as snapshots. The original empty `main.py` is retained; the application entry point is `rapid_demo.app`.
- `recovery/cad_tools/`: original Fusion scripts from attached files and ZIP members; not runtime dependencies. This is a **source** recovery, not a complete CAD geometry export.
- `recovery/windows_training/`: prior verification scripts and reconstructed dependency list for the separate Windows training environment; not imported by Pi demo.
- `recovery/requirements-wakeword-lab.txt`: separate Pi ONNX lab, not required for rapid demo. The `Hey Jarvis` pretrained model benchmark was experimental; it was not a custom `Hey JACK` neural model.
- No audio playback/TTS is asserted. The final working demo displayed text responses. The Gemini API attempt failed with HTTP 401 and no working general online AI integration was verified. No API key, private audio, quota database, credentials, or secret is bundled.

## Safe restoration and startup

Do not overwrite the working SD card or original project. Extract the ZIP in a new directory first and compare the contents if the original Pi becomes accessible. On Windows a folder named JACK is inside the ZIP. On Linux unzip into a staging folder.

1. Restore actual model files from the original Pi or official model distributions at the exact paths shown in `models/whisper/README.md` and `models/vosk/README.md`. The Whisper executable and both recognition models must be available; the recovered path validator is intentionally strict. Model directories currently contain documentation only.
2. Use the original Raspberry Pi OS environment if available. Otherwise install system dependencies listed in `recovery/system-dependencies.txt` and create a **new** venv in the staging directory using the system Python:
```bash
cd /path/to/staging/JACK
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
The dependency lists are reconstructed, **not an exact pip freeze**. Install/build whisper.cpp separately at `~/jack-tools/whisper.cpp/build/bin/whisper-cli` for CPU inference; confirm the expected binary is executable. The exact original Whisper build commit is not established. Picamera2/Tkinter/libcamera/PortAudio are system dependencies, not assumed available on Windows.
3. Run checks in the staging directory before accessing any hardware:
```bash
python -m unittest discover -s tests -v
python -m pip check
```
4. On a Pi with a working graphical desktop and microphone, use:
```bash
cd /path/to/staging/JACK
source .venv/bin/activate
python -m rapid_demo.app
```
For a remote SSH session attached to the Pi's existing graphical display, `DISPLAY=:0` may be needed; it does not create a display server. Use the Raspberry Pi's local desktop if possible. Confirm the I2C sensor is connected correctly and detected at 0x40 before using telemetry. No hardware wiring modifications are required by this code.
5. Once verified on hardware, install under `/home/jackadmin/JACK` if you want to use the original absolute-path launcher. Run `chmod +x start_jack.sh` if ZIP extraction did not preserve permissions; then `./start_jack.sh`. If desired, inspect and copy `recovery/JACK.desktop` to `~/.local/share/applications/`. Do not configure automatic startup until the recovered program is tested.

### Obtaining the exact final source later

When the Pi or its SD card is accessible again, **do not format it**. Prefer a read-only copy/backup of the existing filesystem before making changes. On the Pi (or an authenticated SSH session), use the original backup checksum:
```bash
cd ~/JACK
sha256sum -c backups/JACK_V1_Demo_Final_20261217_113335.tar.gz.sha256
tar -tzf backups/JACK_V1_Demo_Final_20261217_113335.tar.gz
```
Copy that archive and checksum to your computer. Also capture current source files and launcher, including changes made after the backup, in a new archive. Exclude credentials, recorded audio, databases, models, venv, and Git internals when sharing publicly. Compare using a separate extraction directory; do not extract over the live project. Use that exact on-device source in preference to this reconstruction.

## Validation limits

The documented original RP-13 demo passed manual Listen, Hey JACK, voice responses, live camera, mute/unmute, telemetry and Exit. Those are historic results, **not validation of the recovered source**. This edition can only perform local syntax, JSON and selected non-hardware tests. The real USB microphone, camera, speaker, INA219, Tkinter display, Vosk and Whisper model execution, on-device wake accuracy, original concurrency/security tests and cloud integration must be revalidated. The restored study tests cannot substitute for the missing original tests.
