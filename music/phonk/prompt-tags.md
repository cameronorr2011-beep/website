# Phonk prompt and tags

Model: ACE-Step 1.5 (`acestep-v15-turbo` DiT), text2music task.
Tag format follows the model's text2music `caption` field: one dense English
description (max 512 characters) of genre, mood, instruments, mix and
structure. Lyrics use bracketed section tags (`[Intro]`, `[Drop]`, ...).

## Final caption (winner)

```
Dark Memphis phonk, 140 BPM, A minor, 4/4. Dusty cowbell melody, heavy distorted 808 bass with clipping and slides, crunchy lo-fi drums, vinyl crackle, tape hiss. Chopped and pitched Memphis rap vocal chants with reverb. Dark cinematic intro, hard drop, clean ending. Gritty, menacing, analog, punchy, no cheesy synths.
```

Settings: bpm 140, keyscale "A minor", timesignature "4", duration 130 s,
vocal_language "en", inference_steps 8, guidance_scale 1.0 (turbo),
seed 2203. The caption is in `caption.txt`, prompt B is in `caption-b.txt`,
and the lyrics are in `lyrics.txt`.

## Variant caption (candidate prompt B)

```
Raw dark Memphis phonk, 140 BPM, A minor. Haunting cowbell riff, blown-out distorted 808 bass, crunchy kicked boom-bap drums, vinyl noise and tape saturation. Chopped pitched rap vocal hook echoing in the background. Cinematic strings intro building tension, massive drop, clean outro. Aggressive, gritty, analog, underground, not cheesy.
```

## Lyrics / vocal phrases

```
[Intro]
(vinyl crackle, dark strings swell)
yeah...
Memphis...
hold up...

[Drop]
pull up, let it ride
cowbell bang, trunk shake
midnight ride, no brakes
step back, watch it break

[Break]
let it ride...

[Drop]
pull up, let it ride
cowbell bang, trunk shake
midnight smoke, no brakes
step back, watch it break

[Outro]
gone...
```
