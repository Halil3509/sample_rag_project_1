# Assets Directory

This directory contains visual assets for the project documentation.

## Contents

- **Screenshots**: Screenshots of the system in action
- **Architecture Diagrams**: Visual representations of system architecture
- **Demo GIFs**: Animated demonstrations of features

## Adding Assets

When adding new assets:

1. **Name files descriptively**: `openwebui-chat-interface.png`
2. **Optimize images**: Compress images before committing
3. **Use appropriate formats**:
   - PNG for screenshots and diagrams
   - JPG for photos
   - GIF for animations (small size)
   - SVG for vector graphics

## Asset Guidelines

### Screenshots
- Resolution: 1920x1080 or lower
- Format: PNG
- Size: <500KB (compress if larger)

### Architecture Diagrams
- Format: PNG or SVG (preferred)
- Include source files (e.g., .drawio, .mermaid)
- Keep text readable at 100% zoom

### Demo GIFs
- Duration: 5-15 seconds
- Size: <2MB
- Frame rate: 10-15 fps

## Tools

Recommended tools for creating assets:

- **Screenshots**: macOS Screenshot, Flameshot, Greenshot
- **Image editing**: GIMP, Photoshop, Figma
- **Diagrams**: Draw.io, Excalidraw, Mermaid
- **GIF creation**: LICEcap, ScreenToGif
- **Compression**: TinyPNG, ImageOptim

## Usage in Documentation

Reference assets in Markdown:

```markdown
![OpenWebUI Chat Interface](docs/assets/openwebui-chat-interface.png)
```

Or with HTML for size control:

```html
<img src="docs/assets/architecture-diagram.png" alt="System Architecture" width="800">
```

## Placeholder Assets

For demonstration purposes, you can use placeholder images:

```markdown
![Screenshot](https://via.placeholder.com/800x450.png?text=Screenshot+Coming+Soon)
```

---

**Note**: This project currently uses text-based diagrams and placeholder references.
Contributors are welcome to add actual screenshots and visual assets!

