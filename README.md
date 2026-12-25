# Python Automated Video Reel Generator

A versatile Python framework for generating high-end, 60 FPS vertical promotional reels (1080x1920, 9:16) for mobile apps, products, and marketing campaigns. It renders frames programmatically using Python (`Pillow` & `NumPy`) and pipes them directly into `FFmpeg` for high-performance video encoding and audio muxing.

---

## ✨ Core Features
- **Professional Motion Design**: Built-in easing functions (`ease_out_cubic`, `ease_in_out_cubic`, `smooth`, `ease_back`) for fluid scene transitions, zooms, and floating drift.
- **Device Mockups**: Sleek smartphone framing featuring realistic outer drop shadows, curved device bezels, and rounded screen masks.
- **Interactive Touch Cursors**: Animated touch points and expanding ripple rings to highlight key user taps and interactions across app screens.
- **Dynamic Typography**: Clean typography with vertical slide-in and fade-out animations.
- **Background Music Integration**: Seamless audio looping, volume normalization, and synchronization with background tracks.
- **Direct FFmpeg Piping**: Renders frames on-the-fly and pipes them straight into FFmpeg (`libx264`, `yuv420p`, `-crf`, `-movflags +faststart`) without requiring thousands of loose image files on disk.

---

## 🛠️ Prerequisites & Installation

1. **Python 3.10+**
2. Install required Python packages:
   ```bash
   pip install numpy pillow imageio-ffmpeg
   ```
3. Ensure **FFmpeg** is available in your system path (automatically provided by `imageio_ffmpeg`).

---

## 🚀 Usage

### 1. Configure Assets
- Place your app screenshots inside a reference folder (e.g., `referene-images/`).
- Place your background music track in the project directory.

### 2. Run the Generator
Execute the reel generation script:
```bash
python generate_reel.py
```

### 3. Generate Preview Frames
To quickly test and inspect individual frames without rendering the full video:
```bash
python generate_reel.py --preview
```

---

## 📁 Recommended Project Structure
```text
├── referene-images/       # App screenshots used across scenes
├── fonts/                 # Optional custom TrueType fonts (Poppins, etc.)
├── generate_reel.py       # Main reel generation script
├── README.md              # Documentation
└── output_reel.mp4        # Final generated promo video
```

---

## ⚙️ Customization
You can easily customize the reel by modifying parameters in the script:
- **Resolution & Framerate**: Adjust `W`, `H`, `FPS`, and `DUR` constants.
- **Scenes & Timing**: Configure `BOUNDS`, `SCENES`, and `TAPS` to match your feature highlights and pauses.
- **Audio**: Swap out background tracks and adjust timing offsets.

---

Usage of AI can be very beneficial for this kind of work. Since it's just python, make small local models are also capable of creating "good enough" videos.
