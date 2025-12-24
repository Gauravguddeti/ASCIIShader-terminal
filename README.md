# ASCIIShader Terminal

> **Multi-Hue Depth-Aware ASCII Video Renderer**

Transform your webcam or video files into stunning, shader-like ASCII art with automatic multi-color rendering directly in your terminal.

![ASCIIShader Demo](https://img.shields.io/badge/Status-Active-brightgreen) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![OpenCV](https://img.shields.io/badge/OpenCV-4.0+-orange)

## 🎨 Features

### Automatic Multi-Hue Rendering
- **No manual color selection** - colors are automatically assigned based on pixel analysis
- **Shader-like depth perception** with automatic color gradients
- **Multiple simultaneous colors** creating rich, expressive visuals

### Advanced Image Processing
- ✨ **Sobel Edge Detection** - distinct colors for contours and edges
- 🎭 **Local Contrast Analysis** - texture-aware color assignment
- 📊 **CLAHE Enhancement** - adaptive histogram equalization for dynamic range
- 🌊 **Temporal Smoothing** - stable frame-to-frame rendering
- 🔍 **Multi-layer Enhancement** - edges, contrast, and brightness combined

### Color Mapping System
Colors are automatically assigned based on pixel features:

| Luminance Range | Feature | Color Palette |
|----------------|---------|---------------|
| 0-50 | Deep Shadows | Blues, Purples |
| 50-100 | Dark Regions | Deep Teals, Cyans |
| 100-150 | Mid-tones | Greens, Teals, Cyans |
| 150-200 | Bright Regions | Bright Cyans, Yellows, Oranges |
| 200-255 | Highlights | Whites, Bright Colors |
| High Edge Strength | Contours | Bright Cyan Edges |

### Performance
- ⚡ **Optimized NumPy operations** - vectorized processing for speed
- 🎯 **High FPS** - maintains smooth real-time rendering
- 🧵 **Efficient memory usage** - optimized frame processing

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Gauravguddeti/ASCIIShader-terminal.git
   cd ASCIIShader-terminal
   ```

2. **Create virtual environment (recommended)**
   ```bash
   python -m venv .venv
   
   # Windows
   .venv\Scripts\activate
   
   # Linux/Mac
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install opencv-python numpy
   ```

## 🚀 Usage

### Basic Usage
```bash
python mirrorclone_video.py
```

### Interactive Menu
When you run the script, you'll see:
```
╔═══════════════════════════════════════════════════════════╗
║       MirrorClone FX - Multi-Hue Shader Renderer         ║
╚═══════════════════════════════════════════════════════════╝

Select input source:
  1. Camera (Webcam)
  2. Video File

Enter choice (1-2):
```

### Configuration Options

**ASCII Width** (default: 100)
- Smaller values = faster rendering, less detail
- Larger values = more detail, slower rendering
- Recommended: 80-120 for most terminals

**Detailed Characters** (default: no)
- `No`: Uses simple block characters (` ░▒▓█`)
- `Yes`: Uses extended character set for finer detail

**Edge Enhancement** (default: yes)
- `Yes`: Enables Sobel edge detection for clearer contours
- `No`: Disables edge detection (smoother but less detailed)

### Example Sessions

**Camera with default settings:**
```
Enter choice (1-2): 1
ASCII width (press Enter for 100): [Enter]
Use detailed characters? (y/n, default: n): [Enter]
Enable edge enhancement? (y/n, default: y): [Enter]
```

**Video file with custom settings:**
```
Enter choice (1-2): 2
Enter video file path: my_video.mp4
ASCII width (press Enter for 100): 120
Use detailed characters? (y/n, default: n): y
Enable edge enhancement? (y/n, default: y): y
```

## 🎯 How It Works

### Color Assignment Algorithm

The renderer analyzes each pixel using multiple features:

1. **Luminance** - Overall brightness (0-255)
2. **Edge Strength** - Sobel gradient magnitude
3. **Local Contrast** - Difference from local average
4. **Texture** - High-frequency detail

Based on these features, each pixel is assigned:
- A **character** from the depth set (light to heavy)
- A **color** from the appropriate palette zone

### Processing Pipeline

```
Input Frame
    ↓
Grayscale Conversion
    ↓
Sobel Edge Detection → Edge Magnitude
    ↓
Local Contrast Analysis → Texture Map
    ↓
CLAHE Enhancement → Dynamic Range
    ↓
Temporal Smoothing → Stability
    ↓
Feature Analysis → Color Selection
    ↓
ASCII Generation → ANSI Colored Output
    ↓
Terminal Display
```

## 🖼️ Technical Details

### Character Sets

**Simple (Default):**
```
 ░▒▓█
```
- 5 characters representing increasing density

**Detailed:**
```
 .·░▒▓█
```
- 7 characters for finer gradation

### Color Palette

Uses ANSI 256-color terminal codes for maximum compatibility and visual richness. The palette includes:
- 17 distinct color zones
- 3 shades per zone (shadow, mid-tone, highlight)
- 51+ unique colors total

### Performance Metrics

Typical performance on modern hardware:
- **Camera (640x480)**: 25-30 FPS at width=100
- **Video playback**: Matches source FPS
- **Memory usage**: ~50-100 MB

## 🔧 Requirements

### System Requirements
- **OS**: Windows, Linux, or macOS
- **Terminal**: Any terminal supporting ANSI 256-color codes
  - Windows Terminal ✅
  - PowerShell 7+ ✅
  - iTerm2 (macOS) ✅
  - GNOME Terminal (Linux) ✅
  - Legacy CMD ❌ (limited color support)

### Python Packages
```
opencv-python>=4.0.0
numpy>=1.19.0
```

## 📝 Controls

While running:
- **Ctrl+C** - Stop rendering and exit gracefully
- **Terminal resize** - May require restart for optimal display

## 🎥 Input Sources

### Supported Video Formats
- MP4, AVI, MOV, MKV
- Any format supported by OpenCV

### Camera Requirements
- Any USB webcam
- Built-in laptop camera
- IP cameras (via OpenCV URL)

## 🐛 Troubleshooting

### "Could not open camera"
- Check if another application is using the camera
- Verify camera permissions
- Try unplugging and reconnecting USB cameras

### Colors not displaying correctly
- Ensure your terminal supports ANSI 256-color codes
- Try Windows Terminal or PowerShell 7+
- Update terminal emulator

### Low FPS
- Reduce ASCII width (try 60-80)
- Disable detailed characters
- Close other resource-intensive applications

### Video file not found
- Use absolute path to video file
- Check file extension is supported
- Verify file is not corrupted

## 🎨 Examples

### Color Zones in Action

**Shadows (Blues/Purples)**
- Background areas
- Dark clothing
- Unlit regions

**Mid-tones (Greens/Teals/Cyans)**
- Skin tones
- Normal lighting
- Medium-brightness objects

**Highlights (Yellows/Whites)**
- Bright lights
- Reflections
- Light sources

**Edges (Bright Cyans)**
- Object contours
- Face outlines
- Texture boundaries

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📄 License

This project is open source and available under the MIT License.

## 👤 Author

**Gaurav Guddeti**
- GitHub: [@Gauravguddeti](https://github.com/Gauravguddeti)

## 🌟 Acknowledgments

- OpenCV community for excellent computer vision tools
- NumPy for high-performance array operations
- The ASCII art community for inspiration

## 📸 Screenshots

*Coming soon - showing different rendering modes and color schemes*

---

**Made with ❤️ and Python** | If you find this useful, give it a ⭐!
