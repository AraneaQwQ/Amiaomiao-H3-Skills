---
name: action-transfer-skill
description: Write concise, general-purpose MiniMax H3 Ref2VA six-section prompts for character replacement (人物替换) and motion transfer (动作迁移) from any source video (single clip or multi-segment folder) and reference images. Includes guided onboarding Q&A (assets -> task type & audio -> multi-subject mapping -> general visual style), mandatory complete visual review, style/setting isolation, and pure positive wording. Standalone and shareable with no external style-skill dependency.
---

# H3 General Action Transfer & Character Replacement

Turn any source video (single clip or multi-segment folder) plus reference images into concise six-section MiniMax H3 Ref2VA prompts for **character replacement** or **general motion transfer**. This skill writes prompts; it does not generate or verify rendered video.

## Guided onboarding Q&A (start here)

Follow this lightweight two-stage onboarding so users never have to guess what information to provide upfront. **Automatically skip any item the user has already specified.**

### Stage 1 — Request source assets (when assets are not yet provided)

When the skill is loaded without a source video or reference images, ask concisely for:
1. **Source video**: a single video file, or a multi-segment directory (e.g., ComfyUI exported `seg01/seg02...` folders with an index JSON).
2. **Character reference image(s)**: one or more character images (turnaround sheets, four-view sheets, illustrations, or photos).

### Stage 2 — Confirm task parameters (after inspecting the source video)

Once the video and reference images are provided, **complete the visual review of the source video first**, then present one concise confirmation checklist with sensible defaults (skipping anything already stated):

1. **Task type**:
   - **人物替换 (Character Replacement)**: keep the source video's original setting, camera, and general lighting, replacing only the specified subject(s) (`<Video 1>: partially_preserved`).
   - **动作迁移 (Motion Transfer)** *(default when changing scene or style)*: transfer only the source video's motion, camera path, expressions, and timing into a newly built scene and visual style (`<Video 1>: weak_reference` for clean style isolation).
2. **Audio handling**:
   - Keep the original audio track separately in editing *(default — prompt generates no new dialogue or music, optionally adding matching ambient room/scene tone)*; OR
   - Reuse the source audio inside H3 (`audio reuse`); OR
   - Generate new diegetic ambience / sound effects / music.
3. **Subject mapping** *(only when multiple people appear in the source video or multiple reference images are provided)*:
   - List the source people observed during visual review (e.g., first-person POV, screen-left, screen-right) alongside a proposed default mapping to the uploaded images, and ask if the user wants to confirm, swap, or keep any original person unreplaced.
   - For multi-segment videos where a character does not appear in a given segment, confirm whether to **omit absent characters from that segment's inputs** *(default, prevents stray appearances)* or keep a fixed `<Picture N>` input order across all segments.
4. **Visual style & scene atmosphere** *(standalone, no external style-skill required)*:
   - Ask for the target visual style (default: follow the reference image style; e.g., stylized 3D anime rendering, 2D cel animation, photorealistic live-action, painterly illustration).
   - If doing **动作迁移 (Motion Transfer)** or replacing the setting, also confirm the target setting, color palette / lighting mood (e.g., bright cool-neutral daylight, warm sunset, neon night), and optional atmospheric effects (e.g., drifting light particles, soft bloom, breeze).
   - *(If the user explicitly loads a separate style skill alongside this one, defer rendering-style wording to that skill; otherwise handle style self-contained here.)*

## Mandatory complete visual review

**Do not write the final prompt until the entire source clip (or every segment to be delivered) has been visually inspected clearly from its first frame to its last.** Real-time playback is optional. A sequential frame review is acceptable if it covers the complete timeline at enough temporal detail to resolve every shot, camera pan/tilt, expression beat, brief insert, occlusion, subject handoff, and ending. Use 5 fps contact sheets via `ffmpeg` plus exact first/last full-resolution boundary frames as the baseline; escalate to **10–12 fps dense contact sheets or 100% full-resolution frames** whenever the clip contains subtle facial micro-acting (asymmetric winks, gradual smile shifts, gaze changes), first-person downward POV foreground overlap, rapid physical impacts, dropped props, or close hand/foot contact. *(Windows `ffmpeg` tip: pass an explicit `fontfile='C\:/Windows/Fonts/arial.ttf'` when using `drawtext`, or omit `drawtext` if fontconfig is unavailable.)* A sparse 1 fps preview, isolated frames, scene-detection score, transcript, or file metadata alone is insufficient.

Before drafting, make a chronological internal shot/interval record with no unreviewed gap: what the camera shows, which source subject is present, where actual cuts occur, and how each clip ends. Cover every verified shot or coherent continuous group in `detailed_description`, including the latter part of the clip and brief transitions. Do not replace unreviewed intervals with vague placeholders such as “the camera changes angle” or “continue the source action.”

If any interval cannot be viewed clearly or verified, **stop before producing a clip-specific prompt**. State exactly which interval or visual access is missing and request a usable source.

## Source, reference, and multi-segment rules

- **Verified timing & subject tracking**: Measure exact clip duration and shot boundaries against visual evidence. Track each source subject across camera pans, cuts, occlusion, and screen-position changes. A temporary prop or transient screen position is not enough by itself to identify a subject.
- **Reference image scoping**: Reference images define the target character's identity, proportions, face, hair, and outfit; the source video defines motion, interactions, camera trajectory, cuts, and timing. For pure character design / turnaround / multi-view sheets, reference `<Picture N>` **only inside `<Subject N>`** (never as a standalone `<Picture N>` layout anchor in `subject_definitions` or `retention_analysis`), so the sheet layout does not flash into the generated frames. Inside `<Subject N>`, split sheet roles when helpful (full-body views lock proportions and outfit; close-up bust locks eye geometry, natural eye openness, and mouth line).
- **Flexible counts**: The number of pictures, target subjects, source people, and shots is not fixed. One target may use several pictures; one picture may define several targets. Replace only what the user specifies.
- **Task-type weighting & style/scene isolation**:
  - For **人物替换 (Character Replacement)**: keep `<Video 1>` at `partially_preserved` and retain the source setting subject as `fully_preserved`.
  - For **动作迁移 (Motion Transfer)** with a new setting or rendering style: demote `<Video 1>` to `weak_reference` in `retention_analysis` and keep the new setting `<Subject N>` (whether from text or a scene reference image) at **`fully_preserved`** alongside target characters (`fully_preserved`) and any target style `<Subject N>` (`fully_preserved`), while transferring motion/camera choreography via a performance `<Subject N>` (`attribute_transfer`). Avoid lowering both the new setting and `<Video 1>` to `partially_preserved`, which lets the source background override the new scene. When building a new setting from text alone, specify **three spatial depth layers** (foreground ground surface/reflections, midground architectural or environmental framing, and background horizon/sky) so the environment does not collapse into an empty flat plane. If ultra-subtle micro-expressions or complex motion lose fidelity under `weak_reference`, raise `<Video 1>` back to `partially_preserved` only for that segment while keeping the new setting at `fully_preserved`.
- **Single-prop VFX anti-doubling**: When adding glowing trails, particles, or VFX to a single moving prop (e.g., a glowing hoop, ribbon, or wand), explicitly anchor it in the singular (`one single sleek ...`), avoid geometric doubling tokens (`twin`, `outer arc / inner arc`, `double`, `halo`, `ring of light`), and describe only soft wispy fading afterglow behind the moving edge plus loose scattered particles.
- **Prop origin & physical gravity**: Whenever a character reaches for or fetches a prop mid-shot, establish that prop's initial physical location in the setting subject and describe retrieving it from that spot. For collisions, drops, or overturned objects, explicitly state the gravity-driven end state (e.g., falling cleanly out of frame or resting flat).
- **Anatomical left/right locking**: Whenever characters hold props, gesture, wear asymmetric accessories, or hand off actions across segments, explicitly use `anatomical left` and `anatomical right` (never mixing with `screen-left` / `screen-right` for body parts).
- **Multi-segment & Motion Context workflows**: When the source video is pre-split into segments (e.g., `seg01`, `seg02` with overlapping Motion Context frames such as 22 frames / ~0.92s), produce a separate prompt with exact measured duration for each segment. Describe the opening overlap as a smooth continuation of the previous segment's end state and camera direction, and clearly list the exact `<Picture N>` input order required for each segment outside the prompt block.

## Positive model-facing wording

Write the H3 prompt strictly as an affirmative description of the frames to generate. Name the target subjects, their reference images, their source performance roles, and the scene/camera/action to carry forward. Prefer affirmative phrasing such as “`<Subject 1>` remains the center performer throughout the shot” and “the final frame holds their side-by-side smile.” Avoid negative words (`no`, `not`, `without`, `avoid`, `never`, `free of`, `rather than`, `excluding`, `neither`) and avoid describing unwanted source faces, costumes, watermarks, or invented outcomes, as those tokens can contaminate generation. Apply this rule across all six prompt sections.

## Prompt shape & delivery

Write the prompt in English unless the user requests another language. Preserve verified spoken words and visible text in their source language. Wrap each delivered prompt cleanly inside a single ` ```txt ... ``` ` code block using exactly these six sections, in this order:

1. `subject_definitions:` — define each target character `<Subject N>` with its source role and `<Picture N>` reference; define the setting `<Subject N>`; define the source performance/camera choreography `<Subject N>`; define a standalone target style `<Subject N>` when doing motion transfer or style changes; define `<Video 1>` with its exact measured duration.
2. `summary:` — begin with `[video editing + reference generation] The target video is an edited version of <Video 1>.` State only the requested replacements, target setting/style, and retained video properties. Add an audio task type only if audio is actually reused or referenced.
3. `retention_analysis:` — give one concise line per defined entry using official enums (`fully_preserved`, `partially_preserved`, `attribute_transfer`, `weak_reference`).
4. `detailed_description:` — 1–2 sentences establishing overall rendering, shared world-space lighting, and atmosphere before `[Shot 1]`, then `[Shot 1]` (and `[Shot N] At MM:SS.mmm, ...` only on verified hard cuts). Anchor who appears, what the camera shows, and key expression/motion beats while letting `<Video 1>` supply the exact choreography. Preserve the exact duration and end state; invent no move, dialogue, prop, camera cut, or extra ending.
5. `overall_soundscape:` — describe only verified/requested continuous ambience or state that the original audio track can be retained separately in editing.
6. `non_diegetic_music:` — describe requested music; otherwise `N/A.`

Refer to [example-beach-pov-motion-transfer.txt](references/example-beach-pov-motion-transfer.txt) as a format and density reference only (illustrating multi-subject mapping, four-view sheet role-splitting, `weak_reference` style isolation, and pure positive wording); adapt every content field to the actual user assets.

Outside the code block, briefly summarize the subject mapping, `<Picture N>` input order per segment, and measured duration in the user's language. If a generation keeps the source actor despite a correct prompt, verify inputs and mapping, then try another seed before adding extra constraints; seed variation alone can change the result.
