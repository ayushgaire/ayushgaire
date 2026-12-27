# How the pictures on my profile are made

Every picture on my profile is a 3D scene path-traced with [Mitsuba 3](https://www.mitsuba-renderer.org/). None of them is a photo or an AI image.

- **Banner** (`banner.py`): a racing kayak on a still mountain lake. I raced canoes in Kagoshima, where I won first place at the prefectural level. The day render shows in GitHub's light mode, the night render in dark mode.
- **NepalBuddy and Namaste Kalika** (`devices.py`): the screens show real screenshots of the live sites, taken in December 2026 (`nepalbuddy.jpg`, `namaste.jpg`).
- **Know Your Finance** (`scene.py`, `textures.py`): a printed bank statement. Its header row uses column names that my CSV importer recognises. Every transaction is made up.

```bash
pip install mitsuba numpy pillow qrcode
python textures.py                       # paper and desk textures
python banner.py day 256 2560 800        # also: night, and 1200 720 for phones
python devices.py laptop 512 900         # and: phone
python tonemap.py /tmp/r7/laptop.exr nepalbuddy.png 0.62
```

Fonts: IBM Plex (SIL Open Font License) and IPA Gothic for Japanese.
