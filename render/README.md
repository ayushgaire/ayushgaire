# How the pictures on my profile are made

The images in [`assets/`](../assets) are a path-traced render, not photos or AI images.
Each object stands for the real-world input one of my projects works with:

- **Trek map**, for NepalBuddy. The route and the 3,210 m altitude for Poon Hill come from NepalBuddy's own destination data.
- **Kitchen QR poster**, for Namaste Kalika. The Japanese copy matches the poster the site prints for staff. The QR code holds a placeholder string, not a real kitchen code.
- **Bank statement**, for Know Your Finance. The header row uses column names that the CSV importer I wrote recognises. Every transaction is made up.

```bash
pip install mitsuba numpy pillow qrcode
python textures.py           # draws the paper textures into /tmp/r6/tex
python scene.py 512 2400     # wide still life, writes /tmp/r6/test.exr
python -c "import scene; scene.shots(512)"   # the three close-ups
python tonemap.py /tmp/r6/test.exr still-life.png 0.62
```

Fonts: IBM Plex (SIL Open Font License) and IPA Gothic for Japanese.
