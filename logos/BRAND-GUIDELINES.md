# NatriX Brand Guidelines

## Brand Identity

**NatriX** - The Matrix of Knowledge. A personal studio hub connecting all projects, skills, and knowledge into one unified system.

---

## Color Palette

### Primary Colors
| Color | Hex | Usage |
|-------|-----|-------|
| Matrix Green | `#00FF41` | Primary brand color, icons, highlights |
| Near Black | `#0A0A0A` | Primary background |
| Dark Green | `#00CC33` | Secondary accent |

### Monochrome Variations
| Color | Hex | Usage |
|-------|-----|-------|
| Dark Gray | `#1F2937` | Monochrome on light backgrounds |
| White | `#FFFFFF` | Monochrome on dark backgrounds |
| Light Gray BG | `#F5F5F5` | Reversed variation background |
| Dark Green | `#00802A` | Reversed variation green |

---

## Logo Concepts

### Concept 1: Digital Matrix
A grid of dots forming the letter N, representing the digital matrix of knowledge.
- **Best for:** Tech-forward presentations, developer contexts
- **Feel:** Retro-digital, Matrix-inspired, data-driven

### Concept 2: Neural Network
Connected nodes forming a network pattern with a central hub.
- **Best for:** AI/ML contexts, knowledge connections
- **Feel:** Intelligent, connected, systematic

### Concept 3: Code Stream
Flowing data streams converging into an X shape with binary code.
- **Best for:** Developer branding, code-centric contexts
- **Feel:** Dynamic, flowing, technical

### Concept 4: Hexagonal Core
Geometric hexagon frames with an N letterform inside.
- **Best for:** Clean professional use, structured contexts
- **Feel:** Structured, geometric, modern

---

## Layout Guide

| Layout | Aspect Ratio | Best For |
|--------|-------------|----------|
| Horizontal | ~3.3:1 | Website headers, navigation bars |
| Vertical | ~1:1.3 | Social media profiles, app stores |
| Square | 1:1 | Profile pictures, app icons, favicons |
| Icon Only | 1:1 | Small spaces, watermarks, favicons |
| Text Only | ~3.75:1 | Minimal applications, email signatures |

---

## Usage Rules

### Clear Space
Maintain minimum clear space = height of the icon around the logo.

### Minimum Sizes
- **Digital:** 100px width minimum (horizontal), 32px (icon-only)
- **Print:** 1 inch width minimum

### Do's
- Use on solid dark backgrounds (#0A0A0A or darker)
- Use monochrome versions on light backgrounds
- Maintain aspect ratios
- Use SVG format when possible for crispness

### Don'ts
- Don't stretch or distort
- Don't change the Matrix Green to other colors
- Don't add shadows, glows, or 3D effects beyond the built-in glow
- Don't place on busy or colorful backgrounds
- Don't rotate the logo

---

## File Structure

```
logos/
  concept-1-digital-matrix/
    horizontal/full-color.svg, reversed.svg
    vertical/full-color.svg
    square/full-color.svg
    icon-only/full-color.svg, monochrome-dark.svg, monochrome-light.svg
    text-only/full-color.svg
  concept-2-neural-network/
    [same structure]
  concept-3-code-stream/
    [same structure]
  concept-4-hexagonal-core/
    [same structure]
```

---

## Technical Specs

### SVG Features
- All logos use `viewBox` for infinite scalability
- Colors defined in `<style>` for easy theming
- `role="img"` and `<title>` for accessibility
- Glow filter via `<feGaussianBlur>` SVG filter
- Clean, semantic group structure

### Web Implementation
```html
<!-- Inline (recommended for control) -->
<div class="logo" style="width: 200px;">
  <!-- paste SVG code -->
</div>

<!-- Image tag -->
<img src="logos/concept-X/horizontal/full-color.svg" alt="NatriX Logo" width="200" />

<!-- CSS Background -->
.logo {
  background-image: url('logos/concept-X/horizontal/full-color.svg');
  background-size: contain;
  background-repeat: no-repeat;
}
```

### Export to PNG
```bash
# Using Inkscape
inkscape logo.svg --export-png=logo.png --export-width=1000

# Using ImageMagick
convert -background none logo.svg logo.png
```

---

## Color Psychology

**Matrix Green (#00FF41)**
- Technology, innovation, digital mastery
- Hacker culture, The Matrix aesthetic
- Growth, energy, vitality
- Standing out in a sea of blue tech logos

**Dark Background (#0A0A0A)**
- Sophistication, depth, focus
- Terminal/code editor aesthetic
- Premium, modern feel
- High contrast for the green to pop
