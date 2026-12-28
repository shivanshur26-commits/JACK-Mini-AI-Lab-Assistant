# J.A.C.K. — Mini AI Lab Assistant

**University robotics project | Raspberry Pi | Embedded Python | Human–robot interaction | Mechanical design**

J.A.C.K. V1.0 is a stationary, offline-first lab assistant prototype developed to explore accessible interaction on a compact embedded computing platform. The physical demonstration integrates a touchscreen interface, camera, offline speech input and rule-based responses in a custom acrylic enclosure.

## Software — source recovery edition (28 December 2026)

- [Download the source recovery ZIP](JACK_V1.0_Source_Recovery.zip) — 84 files, preserving the application folder structure (rapid_demo, voice, vision, config, tests and supporting materials).
- [Recovery and setup guide](SOURCE_RECOVERY.md) — prerequisites, startup instructions and limitations.
- [Per-file provenance manifest](SOURCE_RECOVERY_MANIFEST.json) — identifies transcript-recovered, earlier, patched, reconstructed and missing files.
- [Validation results](SOURCE_RECOVERY_VALIDATION.txt) — 19 non-hardware tests passed. Python and JSON syntax, launcher syntax and archive integrity were checked.

**Important:** This edition combines recovered source and reconstructed modules. It is not the byte-identical original Raspberry Pi backup or a hardware-validated release. The original demo's hardware results are historical; actual camera, microphone, speech models, display and sensor operation must be retested on the Pi. Models and credentials are excluded; online/cloud services should remain disabled. Extract into a separate staging directory and follow the setup guide before running.

## Explore the project

| File | Contents |
| --- | --- |
| [Technical report (PDF)](JACK_V1_Technical_Report_Portfolio.pdf) | Design objectives, architecture, implementation, testing, limitations and roadmap |
| [Technical presentation (PPTX)](JACK_V1_Technical_Presentation.pptx) | Prototype, mechanical design and manufacturing overview |
| [Fusion 360 assembly (F3Z)](JACK_V1_Mechanical_Assembly_V5.f3z) | Native mechanical assembly archive, V5 |
| [STEP assembly](JACK_V1_Mechanical_Assembly_V5.step) | Interoperable 3D CAD model |
| [Acrylic prototype (DXF)](JACK_V1_Complete_Acrylic_Prototype.dxf) | 2D acrylic manufacturing geometry |
| [V7 design review package (ZIP)](JACK_V7_review.zip) | Individual cutting drawings and mounting trial geometry |
| [Fusion 360 layout script (Python)](JACK_AutoLayout_corrected.py) | CAD automation script; requires the Fusion 360 API, not the Raspberry Pi application |

## Hardware

| Component | Role |
| --- | --- |
| Raspberry Pi 4 Model B (4 GB) | Embedded computing platform |
| Raspberry Pi Camera Module 3 Wide | Live camera preview and vision experiments |
| Waveshare 7-inch HDMI touchscreen | 1024 × 600 graphical interface |
| USB microphone | Offline speech input |
| INA219 | Battery and buck-branch telemetry |
| Speaker | Planned audio output |
| Cooling fan and heatsinks | Thermal management |
| Acrylic enclosure | Mechanical integration and mounting |

## V1.0 prototype progress

- Integrated the touchscreen at its native 1024 × 600 resolution and implemented a Python/Tkinter interface.
- Integrated Camera Module 3 Wide using Picamera2 and Pillow for live camera preview.
- Tested USB microphone input, experimental Vosk wake phrase and offline multilingual speech recognition using quantized whisper.cpp.
- Demonstrated rule-based assistant responses without an internet connection.
- Developed the enclosure assembly, cutting drawings and CAD layout automation.
- Tested INA219 battery/buck-branch telemetry; the Raspberry Pi was externally powered during the final demonstration.

## System architecture

Microphone → offline speech recognition → rule-based response logic → touchscreen interface. Camera → Picamera2 → live preview. INA219 → power telemetry. These functions were integrated on the Raspberry Pi in the original demonstration.

## Development roadmap

- Improve offline speech accuracy and wake-word reliability.
- Expand local knowledge and add more capable AI interaction and text-to-speech.
- Develop computer vision features and modular application architecture.
- Complete standalone power integration and further enclosure validation.
- Explore future robotic-arm integration as a separate development phase.

## Repository status

Project documentation, mechanical design files, CAD automation and a downloadable software recovery edition are available. The exact original final Pi backup is still unavailable. The offline rule-based demo is not a general AI assistant; full autonomous interaction, speech output and robotic-arm control remain future goals. The report and presentation are public portfolio editions of the original academic materials.

## Author

Shivanshu Rawat — B.Voc Robotics and Automation, Central University of Rajasthan.
