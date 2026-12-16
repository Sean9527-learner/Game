# Game Engine Import Cheat Sheet (Godot 4 · Unity · Phaser 3 · RPG Maker)

Every sprite sheet assembled by `tools/assemble_sheet.py` uses **strict uniform square cells**, **nearest-neighbor crisp pixels**, and a **consistent `foot_y` ground baseline** so Y-sorting and furniture occlusion line up pixel-for-pixel.

---

## 1. Ground Pivot (`foot_y`) & Recommended Playback FPS

| Archetype | Cell Size | `foot_y` (px from top) | Ground Pivot (`x, y`) | Bottom Margin (`cell - foot_y`) |
|---|---|---|---|---|
| **`chibi_32`** | `32×32` | `27` | `(16, 27)` | `5px` |
| **`cozy_48`** | `48×48` | `40` | `(24, 40)` | `8px` |
| **`studio_64`** | `64×64` | `58` | `(32, 58)` | `6px` |
| **`heroic_128`** | `128×128` | `110` | `(64, 110)` | `18px` |
| **`side_chibi_64`** *(V2 `side2`)* | `64×64` | `59` | `(32, 59)` | `5px` |

### Recommended Animation FPS

| Cycle | Frame Count | Recommended FPS | Loop |
|---|---|---|---|
| **Walk** | `8` | **`8–10 FPS`** (`9 FPS` sweet spot) | Yes |
| **Run** | `8` | **`11–13 FPS`** (`12 FPS` sweet spot) | Yes |
| **Idle** | `8` | **`5–7 FPS`** | Yes |
| **Universal Everyday Actions** | `4` | **`4–6 FPS`** | Yes |
| **`side2` 2D Side-Scroller Walk (`walk1`)** | `4` | **`5.55 FPS`** (`180ms/frame` sweet spot!) | Yes |
| **`side2` 2D Side-Scroller Run / Dash** | `4` | **`8–9 FPS`** (`115–125ms/frame`) | Yes |
| **`side2` 2D Side-Scroller Idle / Jump** | `4` | **`4–6 FPS`** (Jump: loop `No`) | Idle: Yes / Jump: No |

### Row Index Order (Matches `.meta.json`)
- **`topdown4`** (`4 rows × 8 cols`): Row `0 = S (Down)`, `1 = E (Right)`, `2 = N (Up)`, `3 = W (Left)`
- **`iso8`** (`8 rows × 8 cols`): Row `0 = S`, `1 = SE`, `2 = E`, `3 = NE`, `4 = N`, `5 = NW`, `6 = W`, `7 = SW`
- **`side2`** (`2 rows × 4 cols`, `256×128` for `side_chibi_64`): Row `0 = R (Right)`, `1 = L (Left, auto-mirrored)`
- **`action2`** (`2 rows × 4 cols`): Row `0 = SE`, `1 = SW`
- **`action4`** (`4 rows × 4 cols`): Row `0 = SE`, `1 = SW`, `2 = NE`, `3 = NW`

---

## 2. Godot 4 (10-Second Setup)

1. Project Settings → Rendering → Textures → Default Texture Filter: **`Nearest`** (disables blurry bilinear filtering).
2. Add a `Sprite2D` under your `CharacterBody2D` (with `Y Sort Enabled = true` on the parent tilemap/world):
   - **Texture**: drop `<char>_walk.png`
   - **Animation → Hframes**: `8` (`4` for universal actions)
   - **Animation → Vframes**: `4` (`topdown4`) or `8` (`iso8`)
   - **Offset → Centered**: `ON`, **Offset Y**: `-(foot_y - cell/2)` — e.g. for `studio_64`: `-(58 - 32) = -26px` so the node's `(0, 0)` origin sits directly between the character's feet!

---

## 3. Unity (2D URP / Built-In)

1. Select `<char>_walk.png` in Project Inspector:
   - **Texture Type**: `Sprite (2D and UI)`
   - **Sprite Mode**: `Multiple`
   - **Pixels Per Unit**: `32` (or `16`/`64` matching your tilemap)
   - **Filter Mode**: **`Point (no filter)`**
   - **Compression**: **`None`** (prevents pixel color banding!)
2. Open **Sprite Editor → Slice → Grid By Cell Size** (`32×32` / `48×48` / `64×64` / `128×128`), set **Pivot = Custom** with normalized Y = `(cell - foot_y) / cell` (e.g. `studio_64`: `X = 0.5, Y = 6/64 = 0.09375`), click **Slice → Apply**.

---

## 4. Phaser 3 / HTML5 Canvas

```js
// Preload (set pixelArt: true in Phaser.Game config!)
this.load.spritesheet('hero_walk', 'out/hero_walk_4dir.png', {
  frameWidth: 64,
  frameHeight: 64,
});

// Create animations (topdown4 row order: 0=S, 1=E, 2=N, 3=W)
['S', 'E', 'N', 'W'].forEach((dir, row) => {
  this.anims.create({
    key: `hero_walk_${dir}`,
    frames: this.anims.generateFrameNumbers('hero_walk', { start: row * 8, end: row * 8 + 7 }),
    frameRate: 9,
    repeat: -1,
  });
});

// Set foot anchor (studio_64: foot_y = 58 -> 58 / 64 = 0.90625)
hero.setOrigin(0.5, 58 / 64);
```

---

## 5. RPG Maker MZ / MV Notes
- RPG Maker's native `$char.png` uses `3 columns × 4 rows` (`Down, Left, Right, Up`). To adapt a `topdown4` sheet (`8 cols × 4 rows`), either install a standard 8-frame movement plugin (e.g., VisuStella / Galv Character Frames) or pick frames `[F1, F3, F5]` with row order `[0, 3, 1, 2]`.
