import cv2
import numpy as np
import os
import time
import sys

# Block characters for depth-based rendering (light to heavy)
DEPTH_CHARS = " ░▒▓█"
DEPTH_CHARS_DETAILED = " .·░▒▓█"

# Multi-hue color palette - automatically mapped to image features
# ANSI 256-color codes for terminal rendering
ANSI_COLOR_MAP = {
    # Deep shadows (luminance 0-50) - blues and purples
    'shadow_deep': [16, 17, 18],  # Very dark blues
    'shadow_mid': [19, 20, 54],   # Dark purples/blues
    
    # Dark regions (luminance 50-100) - deep teals and blues
    'dark_base': [23, 24, 25],    # Deep teals
    'dark_teal': [30, 31, 32],    # Teal blues
    
    # Mid-tones (luminance 100-150) - greens, teals, cyans
    'mid_green': [28, 34, 40],    # Greens
    'mid_teal': [37, 43, 49],     # Teals
    'mid_cyan': [38, 44, 50],     # Cyans
    
    # Bright regions (luminance 150-200) - bright cyans, yellows
    'bright_cyan': [51, 87, 123], # Bright cyans
    'bright_yellow': [184, 220, 226], # Yellows
    'bright_orange': [208, 214, 220], # Oranges
    
    # Highlights (luminance 200-255) - whites, bright yellows
    'highlight_warm': [227, 228, 229], # Warm highlights
    'highlight_cool': [159, 195, 231], # Cool highlights
    'highlight_pure': [253, 254, 255], # Pure white
    
    # Edge colors - distinct for contour emphasis
    'edge_strong': [51, 87, 123],  # Bright cyan edges
    'edge_soft': [116, 152, 188],  # Soft cyan edges
}

def clear_terminal():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def frame_to_multi_hue_ascii(frame, ascii_width=100, use_detailed_chars=False, 
                             enable_edge_enhancement=True, edge_threshold=40, prev_frame=None):
    """Convert frame to multi-hue shader-like ASCII with automatic color assignment"""
    # Select character set
    chars = DEPTH_CHARS_DETAILED if use_detailed_chars else DEPTH_CHARS
    char_len = len(chars)
    
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Calculate dimensions
    h, w = gray.shape
    aspect_ratio = h / w
    new_height = int(aspect_ratio * ascii_width * 0.45)
    
    # Resize
    resized = cv2.resize(gray, (ascii_width, new_height), 
                       interpolation=cv2.INTER_AREA)
    
    # === Multi-Feature Detection for Color Assignment ===
    
    # 1. Edge detection using Sobel (for contours and details)
    sobelx = cv2.Sobel(resized, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(resized, cv2.CV_64F, 0, 1, ksize=3)
    edge_magnitude = np.sqrt(sobelx**2 + sobely**2)
    edge_magnitude = np.clip(edge_magnitude, 0, 255).astype(np.uint8)
    
    # 2. Local contrast detection (for texture and detail)
    blurred = cv2.GaussianBlur(resized, (5, 5), 0)
    local_contrast = cv2.absdiff(resized, blurred)
    
    # 3. Enhanced base image with contrast
    if enable_edge_enhancement:
        enhanced = cv2.addWeighted(resized, 0.8, edge_magnitude, 0.4, 0)
        enhanced = cv2.addWeighted(enhanced, 0.9, local_contrast, 0.3, 0)
        enhanced = np.clip(enhanced, 0, 255).astype(np.uint8)
    else:
        enhanced = resized
    
    # 4. Apply adaptive histogram equalization for better dynamic range
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(enhanced)
    
    # 5. Temporal smoothing
    if prev_frame is not None and prev_frame.shape == enhanced.shape:
        enhanced = cv2.addWeighted(enhanced, 0.7, prev_frame, 0.3, 0)
    
    # === Calculate indices for rendering ===
    
    # Character selection based on enhanced brightness
    depth_indices = (enhanced.astype(np.float32) * (char_len - 1) / 255).astype(np.int32)
    depth_indices = np.clip(depth_indices, 0, char_len - 1)
    
    # Normalize edge strength (0-255)
    edge_normalized = (edge_magnitude / edge_magnitude.max() * 255) if edge_magnitude.max() > 0 else edge_magnitude
    
    # === Build multi-hue ASCII with automatic color assignment ===
    ascii_lines = []
    
    for y in range(enhanced.shape[0]):
        line = ""
        for x in range(enhanced.shape[1]):
            # Get pixel values
            brightness = enhanced[y, x]
            edge_strength = edge_normalized[y, x]
            contrast = local_contrast[y, x]
            
            # Select character
            char = chars[depth_indices[y, x]]
            
            # === Automatic Color Selection Based on Pixel Features ===
            
            # Strong edges get distinct edge colors
            if edge_strength > edge_threshold:
                if brightness > 180:
                    feature_type = 'edge_strong'
                    color_idx = min(2, int((edge_strength - edge_threshold) / 70))
                else:
                    feature_type = 'edge_soft'
                    color_idx = min(2, int(edge_strength / 100))
            
            # Non-edge pixels: color by luminance zones with contrast influence
            elif brightness < 50:
                # Deep shadows - blues/purples
                feature_type = 'shadow_deep' if contrast < 20 else 'shadow_mid'
                color_idx = min(2, int(brightness / 20))
                
            elif brightness < 100:
                # Dark regions - deep teals
                feature_type = 'dark_base' if contrast < 30 else 'dark_teal'
                color_idx = min(2, int((brightness - 50) / 20))
                
            elif brightness < 150:
                # Mid-tones - greens, teals, cyans based on contrast
                if contrast > 40:
                    feature_type = 'mid_cyan'
                elif contrast > 25:
                    feature_type = 'mid_teal'
                else:
                    feature_type = 'mid_green'
                color_idx = min(2, int((brightness - 100) / 20))
                
            elif brightness < 200:
                # Bright regions - cyans, yellows, oranges
                if contrast > 35:
                    feature_type = 'bright_cyan'
                elif contrast > 20:
                    feature_type = 'bright_yellow'
                else:
                    feature_type = 'bright_orange'
                color_idx = min(2, int((brightness - 150) / 20))
                
            else:
                # Highlights - whites, bright colors
                if edge_strength > 20:  # Edge-adjacent highlights
                    feature_type = 'highlight_cool'
                elif contrast > 25:
                    feature_type = 'highlight_warm'
                else:
                    feature_type = 'highlight_pure'
                color_idx = min(2, int((brightness - 200) / 20))
            
            # Get ANSI color code
            ansi_color = ANSI_COLOR_MAP.get(feature_type, [255, 255, 255])[color_idx]
            
            # Add colored character with ANSI escape code
            line += f"\033[38;5;{ansi_color}m{char}\033[0m"
        
        ascii_lines.append(line)
    
    return '\n'.join(ascii_lines), enhanced


    return '\n'.join(ascii_lines), enhanced


def main():
    """Main entry point for terminal-based multi-hue rendering"""
    clear_terminal()
    
    print("Select input source:")
    print("  1. Camera (Webcam)")
    print("  2. Video File")
    print()
    
    choice = input("Enter choice (1-2): ").strip()
    
    # Determine source
    if choice == '1':
        source = 0
        source_type = "Camera"
        print("\n📷 Initializing camera...")
    else:
        video_path = input("\nEnter video file path (or press Enter for 'input.mp4'): ").strip()
        source = video_path if video_path else "input.mp4"
        source_type = "Video"
        print(f"\n🎬 Loading video: {source}")
    
    # Open capture
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"\n❌ Error: Could not open {source_type.lower()}!")
        return
    
    # Set camera properties
    if choice == '1':
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
    
    # Get FPS
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0 or choice == '1':
        fps = 30
    delay = 1 / fps
    
    # Settings
    print("\n⚙️  Settings:")
    
    try:
        width_input = input("ASCII width (press Enter for 100): ").strip()
        ascii_width = int(width_input) if width_input else 100
    except:
        ascii_width = 100
    
    detail_input = input("Use detailed characters? (y/n, default: n): ").strip().lower()
    use_detailed = detail_input == 'y'
    
    edge_input = input("Enable edge enhancement? (y/n, default: y): ").strip().lower()
    enable_edges = edge_input != 'n'
    
    print(f"\n✅ Ready!")
    print(f"📊 Settings: Width={ascii_width}, Detail={'ON' if use_detailed else 'OFF'}, Edges={'ON' if enable_edges else 'OFF'}")
    print(f"🎨 Mode: Multi-Hue Automatic Color Shader")
    print(f"📹 FPS Target: {fps:.1f}")
    print("\nPress Ctrl+C to exit...\n")
    time.sleep(2)
    
    # Rendering loop
    frame_count = 0
    start_time = time.time()
    prev_frame = None
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                if choice == '2':  # Video file
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    print("\n❌ Camera error!")
                    break
            
            # Mirror camera feed
            if choice == '1':
                frame = cv2.flip(frame, 1)
            
            # Convert to multi-hue ASCII
            ascii_art, prev_frame = frame_to_multi_hue_ascii(
                frame, 
                ascii_width=ascii_width,
                use_detailed_chars=use_detailed,
                enable_edge_enhancement=enable_edges,
                edge_threshold=40,
                prev_frame=prev_frame
            )
            
            # Display
            clear_terminal()
            print(ascii_art)
            
            # Stats
            frame_count += 1
            elapsed = time.time() - start_time
            actual_fps = frame_count / elapsed if elapsed > 0 else 0
            
            print(f"\n📊 {source_type} | FPS: {actual_fps:.1f} | Frames: {frame_count} | Multi-Hue Shader")
            
            time.sleep(delay)
    
    except KeyboardInterrupt:
        print("\n\n👋 Exiting gracefully...")
    finally:
        cap.release()
        print("✅ Done. Goodbye!")


if __name__ == "__main__":
    main()
