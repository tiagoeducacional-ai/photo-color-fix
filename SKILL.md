---
name: photo-color-fix
description: Improve the color of photos automatically. Use when a photo has a color cast (too orange, too blue, too green), looks washed out, dull or slightly dark, or when the user asks to fix, correct, enhance or rebalance photo colors. Includes a dependency-light Python script for white balance, exposure, contrast and vibrance correction.
---

# Photo Color Fix

Correct the most common color problems in photos with one script, then judge
the result visually before delivering it.

## What this fixes

- Color casts from bad lighting (tungsten orange, fluorescent green, shade blue)
- Dull, washed-out color (low contrast, weak saturation)
- Mild underexposure

## Workflow

1. Run the script on a copy, never on the only original:

   ```bash
   python scripts/color_fix.py input.jpg output.jpg
   ```

2. Compare before and after side by side. Look at:
   - skin tones, whites and grays (they should look neutral, not tinted)
   - known colors in the scene (plants green, sky blue, wood warm)
   - highlights (nothing important clipped to pure white)

3. If the result is too strong or too weak, adjust instead of re-running blindly:
   - `--strength 0.6` blends 60% correction with the original
   - `--wb off` keeps the original white balance (some casts are intentional,
     e.g. golden hour)
   - `--exposure`, `--contrast`, `--vibrance` override the automatic values

4. Deliver the corrected file at full quality and keep the original.

## When NOT to use it

- Creative grading (a specific look or mood) — that is a style choice, not a
  correction; ask what look the user wants instead.
- Photos where the cast is the point (sunsets, neon, candles) — use
  `--strength 0.3`–`0.5` or `--wb off`.
- Faces and identity details: color correction must not change how a person
  looks. Check faces after correcting.

## How it works

- White balance: estimates the cast from near-neutral pixels (things that
  should be gray) and rebalances the RGB channels; falls back to a clipped
  gray-world estimate when the scene has few neutral areas.
- Exposure: brightens only clearly underexposed photos; normal or bright
  scenes are left alone.
- Contrast and vibrance: gentle contrast curve plus a saturation boost that
  protects already-saturated pixels, so colors get richer without clipping.
