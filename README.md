# photo-color-fix

An AI-agent skill and standalone script that fixes the color of photos:
white balance, exposure, contrast and vibrance in one pass.

![Before and after](examples/before-after.jpg)

The example above is synthetic (see `examples/make_example.py`): a still life
captured with a strong tungsten-style orange cast, corrected by
`scripts/color_fix.py` with default settings.

## Use it as a script

```bash
pip install pillow numpy
python scripts/color_fix.py input.jpg output.jpg
```

Options:

| Flag | Default | What it does |
| --- | --- | --- |
| `--strength` | `1.0` | Blend of the correction, `0` keeps the original |
| `--wb` | `auto` | `auto` corrects color casts, `off` keeps them |
| `--exposure` | auto | Exposure multiplier (only brightens dark photos in auto) |
| `--contrast` | `1.06` | Contrast multiplier |
| `--vibrance` | `1.18` | Saturation boost that protects saturated pixels |

## Use it as an agent skill

Drop this folder into your agent's skills directory. `SKILL.md` tells the
agent when to use the skill, the correct workflow (correct, compare, adjust)
and the cases where correction is the wrong tool.

## Test

```bash
python tests/test_color_fix.py
```

## How it works

- **White balance** estimates the cast from near-neutral pixels and rebalances
  the RGB channels, with a clipped gray-world fallback.
- **Exposure** only engages on clearly underexposed photos.
- **Vibrance** boosts low-saturation pixels more than saturated ones, so the
  image gets richer without clipping colors.

## License

MIT — see [LICENSE](LICENSE).

---

### Português

Skill e script para corrigir a cor de fotos automaticamente: balanço de
branco, exposição, contraste e vibrância em um passo só.

```bash
pip install pillow numpy
python scripts/color_fix.py foto.jpg foto-corrigida.jpg
```

A imagem de exemplo acima é sintética e mostra uma foto com forte dominância
alaranjada (luz interna) corrigida com as configurações padrão.
