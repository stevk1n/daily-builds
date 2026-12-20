# Wave Peek

Quickly inspect a sound effect before importing it into your game. See its duration, channel count, sample rate, peak in dBFS and the number of samples that hit either limit of 16-bit audio.

From this folder, with Python 3.9+ and no extra packages:

```sh
python wave_peek.py path/to/effect.wav
python wave_peek.py path/to/effect.wav --json
python -m unittest -v
```

Use a WAV exported as uncompressed 16-bit PCM. The script reads in batches and never edits the source. Peak combines all channels; a silent file reports `null` in JSON. Full-scale samples are a reason to listen for distortion, not proof of clipping. Sample peak is not perceived loudness or true peak. Other WAV encodings and compressed formats are not supported.
