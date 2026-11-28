---
description: Write image-to-video motion prompts for a character and story scenes
argument-hint: "[character and story/scene description]"
---

Use the `motion-prompts` skill.

Character and story from the user: $ARGUMENTS

1. If the character or the story is missing, ask for it in one short question.
2. Split the story into scenes of 5–8 seconds each.
3. For each scene, give a start image prompt and a motion prompt (in English), naming each body part's motion in order (first…, then…) and the camera move.
4. Reply in the user's language, keeping the prompts in English so they can be pasted into Kling, Veo or Hailuo.
