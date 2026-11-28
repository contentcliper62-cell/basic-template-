---
name: motion-prompts
description: Write image-to-video prompts (Kling, Veo, Hailuo, Runway) that make a character move its arms, legs, body and head to fit a story scene. Use when the user wants a character image animated, asks for a video/motion prompt, or plans scenes for an AI-animated story.
---

# Motion prompts for image-to-video

Turn a character image plus a story scene into a prompt an image-to-video model can follow.
Explain things to the user in their language (often Indonesian), but write the prompts themselves in English: the models follow English best.

## The three rules

1. **Name each body part and its motion, one by one.**
   Not "the robot is happy" but "arms swinging, legs stepping forward, head turning left, body leaning back".
2. **Put the motions in order** with `first…, then…, finally…`.
   Keep it to 1–2 main actions per clip (5–8 seconds). More than that and the model blends them or deforms the character.
3. **Say what the camera does**: static shot, slow push-in, pull-back, tracking shot, low angle, slow orbit.

## Prompt template

```
[Who] — [where, if the image doesn't show it].
First, [body part + motion], [body part + motion].
Then, [body part + motion], [face/eyes/light detail].
Camera: [camera move].
Style: 3D Pixar animation style, keep the character design consistent, smooth natural motion.
```

## Motion vocabulary

| Body part | Useful phrases |
| --- | --- |
| Head | head turning left/right, tilting curiously, nodding, shaking no, looking up, glancing back |
| Arms / hands | arms swinging, waving hello, pointing up, fists pumping, thumbs up, hands on head, crossing arms, reaching out, clapping |
| Legs / feet | stepping forward, walking, running with legs moving fast, jumping, landing with knees bent, tiptoeing, stomping, kicking |
| Body | leaning back in surprise, bouncing to the beat, spinning around, crouching, stretching, shoulders shrugging, swaying side to side |
| Face / details | eyes blinking happily, eyes widening, smile growing, antenna light blinking, cape flowing in the wind, neon glow pulsing |

Match the emotion to the motion: happy → bouncing, waving; surprised → leaning back, hands on head; sad → head down, shoulders drooping, slow steps; brave → crossing arms, chest out, cape flowing.

## Working with a story

When the user gives a story, produce one row per scene:

| Scene | Start image prompt (make this image first, with the character as reference) | Motion prompt (image-to-video) |

- If the scene happens somewhere other than the original image, first make a **start image** of the character in that place (use the character image as a reference: Gemini/Imagen, Kling Elements, Midjourney `--cref`), then animate it.
- For several characters in one scene, suggest Kling Elements / multi-image reference.
- Keep each character's description identical across scenes (colours, outfit, accessories) so it stays consistent.
- Suggest 9:16 for TikTok/Reels, and joining the clips in CapCut with music.

## Example

Character: small blue-and-yellow robot with headphones, goggles and an antenna.
Scene: the robot sees the city lights go out.

```
The cute blue-and-yellow robot on a dark neon city street.
First, it stops walking, its body leaning back in surprise, both hands going up to its head.
Then, its head tilts up slowly to look at the dark buildings, eyes widening, antenna light blinking.
Camera: slow push-in from a low angle.
Style: 3D Pixar animation style, keep the character design consistent, smooth natural motion.
```
