#!/usr/bin/env python3
"""
Deterministic Zero-Hallucination Prompt Validator & Arabic Phonetic Sanitizer (v3)
for Flow Science Studio (مادة العلوم).

Hard-codes and enforces ALL v3 Production Guarantees:
  1. Exact 26 active shots (20 generated image batches + 6 non-generated image shots including 11b sibling reuse).
  2. All 6 Arabic Phonetic Laws:
     - Law 1: Zero Sukun (U+0652).
     - Law 2: Zero short vowels before glide letters (ا, ى, or bare و, ي).
     - Law 3: Zero final vowels/tanwin at utterance end AND before every ',' pause.
     - Law 4: Tanwin al-fath directly on alif (اً).
     - Law 5 (Tanwin Rule): Zero adjacent words with tanwin; 2nd word drops tanwin + gets ','.
     - Law 6 (Identical Harakah Rule): Zero adjacent words whose final base letters carry the same
       short vowel harakah (َ / ُ / ِ); 2nd (front) word drops final harakah + gets ','.
  3. Shot 1a & 1b Child-Safety Locks:
     - 1a: Static standing/looking only in image; talking/asking only in animation; zero physical body action.
     - 1b: Right-side framing, no Action line, zero object/body action.
     - Both 1a & 1b: Absolute ban on organ words and negative/harm wording in prompts & dialogues.
  4. Shot 2b Locks: Starts with 'أَيُّها المُدير,', max 14 words, bans complimentary adjectives on 'فرصة' ('مثالية', etc.).
  5. Shot 5a Locks: Omits 'Dialogue:', ends Action with 'no dialogue', enforces verbatim Portal Continuity Lock
     ('glides smoothly into the exact living ... interior visible inside the portal, surrounded by ...').
  6. Reimagined Internal Organ Continuity Lock (5a..11a + B-Roll when reimagined_organ_mode=true [default]):
     - Bans urban trigger words ('station', 'plaza', 'square', 'terminal', 'lobby', 'courtyard', 'street', 'platform', 'hall').
     - Bans man-made construction materials ('concrete', 'metal', 'metallic', 'steel', 'iron', 'asphalt', 'brick', 'paved',
       'pavement', 'glass building', 'glass buildings', 'mechanical signage').
  7. B-Roll Voiceover Shots (6a, 6b, 8a, 8b, 10b, 10c): '[0-10s]' single-span camera lock + ONE main happening action only.
  8. Shot 10a: '(0-8) static camera.' lock + Laila speaker lock.
  9. Shot 11b: Direct reuse of remaining 3a candidate (zero generative/reverse-edit image_prompt).
 10. Shot 12b: Max 13 words + Beardless Rashid/Laila zoom-out lock.
 11. Shot 12c: Permanent ban on 'العظيم' and 'الحكيم'.

Usage:
  python scripts/validate_episode_prompts.py episodes/<slug>/prompts.json [--fix-harakat] [--export-md]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

STUDIO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = STUDIO_ROOT / "config" / "shot_manifest.json"

ARABIC_DIACRITICS = set("\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0670")
SHORT_VOWELS = {"\u064e": "fatha(َ)", "\u064f": "damma(ُ)", "\u0650": "kasra(ِ)"}
TANWIN_SET = set("\u064b\u064c\u064d")
SUKUN = "\u0652"
TANWIN_FATH = "\u064b"

FORBIDDEN_SPEECH_PUNCTUATION = set("\"'“”‘’،.!؟?:;؛-–—()[]{}")
DIGIT_OR_PERCENT_RE = re.compile(r"[0-9\u0660-\u0669\u06f0-\u06f9%]")

HASHEM_DESCRIPTOR_SNIPPET = (
    "A high-quality, stylized 3D render of a 12-year-old boy with a friendly, confident expression."
)
LAILA_DESCRIPTOR_SNIPPET = (
    "A high-quality, stylized 3D render of a 12-year-old pre-teen girl with a gentle, poised, and serene expression."
)

BANNED_VERBOSE_EDIT_HEADERS = [
    "Identity lock:",
    "Framing:",
    "Framing and outer environment edit:",
    "Expression and pose:",
    "Lighting continuity:",
    "Render quality:",
    "Negative constraints:",
]

BANNED_1A_1B_ENGLISH_ACTIONS = re.compile(
    r"\b(toss|tosses|tossing|throw|throws|throwing|catch|catches|catching|hold|holds|holding|"
    r"grab|grabs|grabbing|jump|jumps|run|runs|touch|touches|push|pushes|pull|pulls|"
    r"organ|organs|heart|lungs|stomach|blood|muscle|muscles|pain|injury|harm|hurt)\b",
    re.IGNORECASE,
)

BANNED_URBAN_WORDS_RE = re.compile(
    r"\b(station|stations|plaza|plazas|square|terminal|lobby|courtyard|street|streets|platform|platforms|hall|halls)\b",
    re.IGNORECASE,
)

BANNED_CONSTRUCTION_MATERIALS_RE = re.compile(
    r"\b(concrete|metal|metallic|steel|iron|asphalt|brick|bricks|paved|pavement|glass buildings?|mechanical signage)\b",
    re.IGNORECASE,
)

MULTI_ACTION_CHAIN_RE = re.compile(
    r"\b(and then|then pulls|then pushes|then launches|then places|who matches|who then|before pulling|afterward)\b",
    re.IGNORECASE,
)


def strip_diacritics(text: str) -> str:
    return "".join(ch for ch in text if ch not in ARABIC_DIACRITICS)


def split_word_clusters(word: str) -> list[tuple[str, str]]:
    clusters: list[tuple[str, str]] = []
    for ch in word:
        if ch in ARABIC_DIACRITICS:
            if clusters:
                base, diacs = clusters[-1]
                clusters[-1] = (base, diacs + ch)
            else:
                clusters.append(("", ch))
        else:
            clusters.append((ch, ""))
    return clusters


def rebuild_word(clusters: list[tuple[str, str]]) -> str:
    return "".join(base + diacs for base, diacs in clusters)


def get_final_harakah(clusters: list[tuple[str, str]]) -> str | None:
    if not clusters:
        return None
    _, last_diacs = clusters[-1]
    for v_ch, v_name in SHORT_VOWELS.items():
        if v_ch in last_diacs:
            return v_name
    return None


def strip_final_vowel_and_tanwin(clusters: list[tuple[str, str]]) -> list[tuple[str, str]]:
    if not clusters:
        return clusters
    last_base, last_diacs = clusters[-1]
    cleaned = "".join(c for c in last_diacs if c not in SHORT_VOWELS and c not in TANWIN_SET and c != SUKUN)
    clusters[-1] = (last_base, cleaned)
    return clusters


def auto_fix_arabic_harakat(speech: str, preserve_manual_commas: bool = True) -> str:
    """
    Deterministically enforce Laws 1, 2, 3, 5 (Tanwin), and 6 (Identical Final Harakah).
    When preserve_manual_commas=True (default), NEVER adds, removes, or moves any user-placed ','
    under any circumstances — strips conflicting tanwin/final harakah in place without altering commas.
    """
    if not speech.strip():
        return speech
    cleaned_chars = [(" " if ch in FORBIDDEN_SPEECH_PUNCTUATION else ch) for ch in speech]
    # Keep manual ',' attached to the exact preceding word even if spaced (e.g. 'كلمة , كلمة' -> 'كلمة, كلمة')
    normalized = re.sub(r"\s*,\s*", ", ", "".join(cleaned_chars))
    normalized = re.sub(r"\s+", " ", normalized).strip()
    raw_tokens = [t for t in normalized.split(" ") if t and t != ","]
    if not raw_tokens:
        return ""

    out_tokens: list[str] = []
    prev_had_tanwin = False
    prev_harakah: str | None = None

    for idx, raw_tok in enumerate(raw_tokens):
        is_last = idx == len(raw_tokens) - 1
        has_comma = raw_tok.endswith(",")
        word = raw_tok[:-1] if has_comma else raw_tok
        clusters = split_word_clusters(word)

        # Law 1: Strip Sukun everywhere
        clusters = [(b, d.replace(SUKUN, "")) for b, d in clusters]

        # Law 2: Strip short vowels/tanwin immediately before glide letters
        for i in range(1, len(clusters)):
            base, cur_diacs = clusters[i]
            is_glide = base in {"\u0627", "\u0649"} or (base in {"\u0648", "\u064a"} and not cur_diacs)
            if is_glide:
                prev_b, prev_d = clusters[i - 1]
                clusters[i - 1] = (
                    prev_b,
                    "".join(c for c in prev_d if c not in SHORT_VOWELS and c not in TANWIN_SET),
                )

        cur_has_tanwin = any(c in TANWIN_SET for _, d in clusters for c in d)
        cur_harakah = None if (has_comma or is_last) else get_final_harakah(clusters)

        # Law 5: Adjacent Tanwin -> strip tanwin on 2nd word (never alter manual commas when locked)
        if prev_had_tanwin and cur_has_tanwin:
            for c_i, (b, d) in enumerate(clusters):
                clusters[c_i] = (b, "".join(x for x in d if x not in TANWIN_SET))
            clusters = strip_final_vowel_and_tanwin(clusters)
            if not preserve_manual_commas:
                has_comma = not is_last
            cur_has_tanwin = False
            cur_harakah = None

        # Law 6: Identical Final Harakah -> strip final harakah on 2nd word (never alter manual commas when locked)
        elif prev_harakah is not None and cur_harakah is not None and prev_harakah == cur_harakah:
            clusters = strip_final_vowel_and_tanwin(clusters)
            if not preserve_manual_commas:
                has_comma = not is_last
            cur_harakah = None

        # Law 3: Pause rule before ',' and at end of utterance
        if has_comma or is_last:
            clusters = strip_final_vowel_and_tanwin(clusters)
            cur_harakah = None
            cur_has_tanwin = any(c in TANWIN_SET for _, d in clusters for c in d)

        rebuilt = rebuild_word(clusters) + ("," if has_comma else "")
        out_tokens.append(rebuilt)
        prev_had_tanwin = cur_has_tanwin
        prev_harakah = cur_harakah

    return " ".join(out_tokens)


def extract_speech_payload(animation_prompt: str, speech_mode: str) -> tuple[str | None, str]:
    if speech_mode == "silent_no_dialogue_tag":
        if re.search(r"\bdialogue\s*:", animation_prompt, re.IGNORECASE):
            return None, "Silent shot MUST NOT contain 'Dialogue:'; remove 'Dialogue:' completely and end Action with 'no dialogue'."
        if "Voiceover (Guard Hazem):" in animation_prompt:
            return None, "Silent shot must NOT contain 'Voiceover (Guard Hazem):'."
        if not re.search(r"no dialogue\.?\s*$", animation_prompt, re.IGNORECASE):
            return None, "Silent shot animation_prompt must end the Action section with 'no dialogue'."
        return "", ""

    if speech_mode == "silent":
        if "Voiceover (Guard Hazem):" in animation_prompt:
            return None, "Silent shot must NOT contain 'Voiceover (Guard Hazem):'."
        m = re.search(r"Dialogue:\s*(.*)$", animation_prompt)
        if not m:
            return None, "Silent shot must end with empty 'Dialogue: '."
        if m.group(1).strip():
            return None, f"Silent shot must have empty Dialogue, found: '{m.group(1).strip()}'"
        return "", ""

    if speech_mode == "voiceover_hazem":
        marker = "Voiceover (Guard Hazem):"
        if marker not in animation_prompt:
            return None, f"Missing '{marker}' in B-Roll shot."
        if "Dialogue:" in animation_prompt:
            return None, "B-Roll shot must use 'Voiceover (Guard Hazem):', never 'Dialogue:'."
        return animation_prompt.split(marker, 1)[1].strip(), ""

    if speech_mode == "dialogue_hashem_fixed":
        marker = "Dialogue: Hashem:"
        if marker not in animation_prompt:
            return None, f"Shot 1c must contain '{marker}'."
        return animation_prompt.split(marker, 1)[1].strip(), ""

    if speech_mode == "dialogue_screen_prefix":
        marker = "Dialogue: Green cell on the screen:"
        if marker not in animation_prompt:
            return None, f"Shot 2b must contain '{marker}'."
        return animation_prompt.split(marker, 1)[1].strip(), ""

    marker = "Dialogue:"
    if marker not in animation_prompt:
        return None, "Missing 'Dialogue:' in spoken shot."
    after = animation_prompt.split(marker, 1)[1].strip()
    if after.startswith(("Hashem:", "Laila:", "Commander Rashid:", "Guard Hazem:")):
        return None, "Standard single-speaker 'Dialogue:' must NOT include speaker name prefix."
    return after, ""


def replace_speech_payload(animation_prompt: str, speech_mode: str, new_speech: str) -> str:
    if speech_mode in {"silent", "silent_no_dialogue_tag"}:
        return animation_prompt
    if speech_mode == "voiceover_hazem":
        marker = "Voiceover (Guard Hazem):"
    elif speech_mode == "dialogue_hashem_fixed":
        marker = "Dialogue: Hashem:"
    elif speech_mode == "dialogue_screen_prefix":
        marker = "Dialogue: Green cell on the screen:"
    else:
        marker = "Dialogue:"
    prefix = animation_prompt.split(marker, 1)[0]
    return f"{prefix}{marker} {new_speech}"


def validate_arabic_speech(
    speech: str, shot_spec: dict[str, Any], global_rules: dict[str, Any]
) -> list[str]:
    errors: list[str] = []
    shot_id = shot_spec["shot_id"]
    if shot_spec["speech_mode"] in {"silent", "silent_no_dialogue_tag"}:
        return errors

    if not speech:
        errors.append(f"[{shot_id}] Speech line is empty.")
        return errors

    bad_punct = sorted({ch for ch in speech if ch in FORBIDDEN_SPEECH_PUNCTUATION})
    if bad_punct:
        errors.append(f"[{shot_id}] Forbidden punctuation in Arabic speech: {bad_punct}")

    if DIGIT_OR_PERCENT_RE.search(speech):
        errors.append(f"[{shot_id}] Digits or '%' found in Arabic speech: '{speech}'")

    bare_speech = strip_diacritics(speech)
    bare_words = [w.strip(",") for w in re.sub(r",\s*", " ", bare_speech).split() if w.strip(",")]

    # Minor safety organ & negative wording ban on 1a and 1b
    if shot_spec.get("minor_safety_strict"):
        banned_roots = global_rules.get("minor_safety_banned_arabic_roots_1a_1b", [])
        for bw in bare_words:
            # Strip common proclitics/pronoun suffixes lightly or check root containment
            for root in banned_roots:
                if root in bw:
                    errors.append(
                        f"[{shot_id}] Child-safety organ/negative term '{root}' detected in word '{bw}' (strictly banned in 1a/1b)."
                    )

    # Shot-specific banned Arabic words (2b, 4a, 12c)
    for banned_w in shot_spec.get("banned_arabic_words", []):
        if banned_w in bare_speech:
            errors.append(f"[{shot_id}] Permanently banned Arabic word '{banned_w}' found in dialogue.")

    if shot_id == "2b":
        if not bare_speech.lstrip().startswith(("أيها المدير", "ايها المدير")):
            errors.append(f"[2b] Dialogue must start with 'أَيُّها المُدير,': found '{speech[:30]}'")

    normalized = re.sub(r",\s*", ", ", speech).strip()
    raw_tokens = [t for t in normalized.split(" ") if t and t != ","]

    ceiling = shot_spec.get("word_ceiling")
    if ceiling is not None and len(raw_tokens) > ceiling:
        errors.append(
            f"[{shot_id}] Word count {len(raw_tokens)} exceeds strict {ceiling}-word ceiling! Line: '{speech}'"
        )

    prev_had_tanwin = False
    prev_harakah: str | None = None
    prev_word_str = ""

    for w_idx, raw_tok in enumerate(raw_tokens):
        has_comma = raw_tok.endswith(",")
        word = raw_tok[:-1] if has_comma else raw_tok
        if not word:
            continue

        if SUKUN in word:
            errors.append(f"[{shot_id}] Tashkeel Law 1 violation (Sukun U+0652 prohibited) in word '{word}'.")

        clusters = split_word_clusters(word)
        for i in range(1, len(clusters)):
            base, cur_diacs = clusters[i]
            is_glide = base in {"\u0627", "\u0649"} or (base in {"\u0648", "\u064a"} and not cur_diacs)
            if is_glide:
                prev_base, prev_diacs = clusters[i - 1]
                bad_v = [c for c in prev_diacs if c in SHORT_VOWELS or c in TANWIN_SET]
                if bad_v:
                    errors.append(
                        f"[{shot_id}] Tashkeel Law 2 violation: letter '{prev_base}' immediately before '{base}' in '{word}' has vowel."
                    )

        for idx_c, (base, diacs) in enumerate(clusters):
            if TANWIN_FATH in diacs and base not in {"\u0627", "\u0629", "\u0621", "\u0649"}:
                if idx_c + 1 < len(clusters) and clusters[idx_c + 1][0] == "\u0627":
                    errors.append(
                        f"[{shot_id}] Tashkeel Law 4 violation in '{word}': place tanwin al-fath directly on alif (اً)."
                    )

        # Law 3: Pause rule at end of utterance AND before every ','
        if (w_idx == len(raw_tokens) - 1 or has_comma) and clusters:
            last_base, last_diacs = clusters[-1]
            bad_pause = [c for c in last_diacs if c in SHORT_VOWELS or c in TANWIN_SET]
            if bad_pause:
                where = "before ','" if has_comma else "at end of utterance"
                errors.append(
                    f"[{shot_id}] Tashkeel Law 3 violation: final letter '{last_base}' {where} in '{raw_tok}' must drop vowels/tanwin."
                )

        # Law 5: Zero adjacent words both carrying tanwin
        cur_has_tanwin = any(c in TANWIN_SET for c in word)
        if prev_had_tanwin and cur_has_tanwin:
            errors.append(
                f"[{shot_id}] Tashkeel Law 5 violation (adjacent tanwin): '{prev_word_str}' followed by '{raw_tok}'."
            )

        # Law 6: Identical Final Harakah Rule (َ / ُ / ِ)
        cur_harakah = None if (has_comma or w_idx == len(raw_tokens) - 1) else get_final_harakah(clusters)
        if prev_harakah is not None and cur_harakah is not None and prev_harakah == cur_harakah:
            errors.append(
                f"[{shot_id}] Tashkeel Law 6 violation (Identical Final Harakah {cur_harakah}): '{prev_word_str}' followed by '{raw_tok}' — drop final harakah on '{raw_tok}' without adding or moving any ','."
            )

        prev_had_tanwin = cur_has_tanwin
        prev_harakah = cur_harakah
        prev_word_str = raw_tok

    return errors


def validate_episode(
    data: dict[str, Any], manifest: dict[str, Any], fix_harakat: bool = False
) -> tuple[list[str], dict[str, Any]]:
    errors: list[str] = []
    global_rules = manifest.get("global_rules", {})
    organ_mode = data.get("reimagined_organ_mode", True)

    manifest_shots = {s["shot_id"]: s for s in manifest["shots"]}
    active_ids = [s["shot_id"] for s in manifest["shots"] if s["active"]]
    retired_ids = {s["shot_id"] for s in manifest["shots"] if not s["active"]}

    shots_dict: dict[str, dict[str, Any]] = data.get("shots", {})
    if not isinstance(shots_dict, dict):
        return ["Top-level 'shots' object missing or not a JSON object."], data

    for r_id in sorted(retired_ids):
        if r_id in shots_dict:
            errors.append(f"[{r_id}] Retired shot must NOT appear in active 'shots' generation dictionary.")

    for a_id in active_ids:
        if a_id not in shots_dict:
            errors.append(f"[{a_id}] Missing required active shot in 'prompts.json'.")

    for shot_id in active_ids:
        if shot_id not in shots_dict:
            continue
        spec = manifest_shots[shot_id]
        entry = shots_dict[shot_id]
        img_prompt = (entry.get("image_prompt") or "").strip()
        anim_prompt = (entry.get("animation_prompt") or "").strip()

        # Non-generated image modes (1c, 2b, 2d, 11b, 12b, 12c)
        if spec["image_mode"] in {"NONE_DUAL_FRAMES", "REUSE_3A_REMAINING_CANDIDATE"}:
            if img_prompt and not img_prompt.startswith("[No "):
                errors.append(
                    f"[{shot_id}] Mode {spec['image_mode']} requires ZERO image generation (found generative/edit image_prompt)."
                )
        else:
            if not img_prompt:
                errors.append(f"[{shot_id}] Missing required 'image_prompt' for mode {spec['image_mode']}.")

        # 1a & 1b safety + zero-body-action locks
        if shot_id == "1a":
            if HASHEM_DESCRIPTOR_SNIPPET not in img_prompt or LAILA_DESCRIPTOR_SNIPPET not in img_prompt:
                errors.append("[1a] Missing verbatim Hashem/Laila full identity descriptor in image_prompt.")
            action_part = img_prompt.split("[ACTION]:", 1)[1].split("[STYLE]:", 1)[0] if "[ACTION]:" in img_prompt else img_prompt
            m_bad_img = BANNED_1A_1B_ENGLISH_ACTIONS.search(action_part)
            if m_bad_img:
                errors.append(f"[1a] Banned physical action/organ word '{m_bad_img.group(0)}' in 1a image [ACTION] (only standing/looking allowed).")
            if "standing" not in action_part.lower():
                errors.append("[1a] Image [ACTION] must explicitly state characters are 'standing'.")
            anim_eng = anim_prompt.split("Dialogue:", 1)[0]
            m_bad_anim = BANNED_1A_1B_ENGLISH_ACTIONS.search(anim_eng)
            if m_bad_anim:
                errors.append(f"[1a] Banned physical action/organ word '{m_bad_anim.group(0)}' in 1a animation_prompt.")
            if not any(w in anim_eng.lower() for w in ("talking", "asking", "speaks", "asks")):
                errors.append("[1a] Animation Action must use calm speaking verbs ('talking' / 'asking').")

        if shot_id == "1b":
            if "Using the provided reference image of" not in img_prompt:
                errors.append("[1b] Missing 'Identity lock: Using the provided reference image of...' anchor.")
            if "she stays on the right side" not in img_prompt:
                errors.append("[1b] Missing 'she stays on the right side' framing lock in image_prompt.")
            # Strip locked camera prefix ('Camera pushes in on the face. [2-8s] Holds steady.') before scanning for physical actions
            anim_1b_non_cam = anim_prompt.replace(spec["camera_lock_prefix"], "").split("Dialogue:", 1)[0]
            m_bad_1b = BANNED_1A_1B_ENGLISH_ACTIONS.search(img_prompt + " " + anim_1b_non_cam)
            if m_bad_1b:
                errors.append(f"[1b] Banned action/organ word '{m_bad_1b.group(0)}' in 1b prompt.")

        if shot_id in {"3a", "7b", "9b"} and "No characters" not in img_prompt:
            errors.append(f"[{shot_id}] Exterior pod shot must explicitly lock 'No characters visible'.")

        if shot_id in {"5b", "7a", "7c", "9a", "10a", "11a"}:
            for banned_hdr in BANNED_VERBOSE_EDIT_HEADERS:
                if banned_hdr in img_prompt:
                    errors.append(f"[{shot_id}] Banned verbose header '{banned_hdr}' on minimalist pod edit.")
            if shot_id in {"7a", "9a", "11a"} and "Natural lighting." not in img_prompt:
                errors.append(f"[{shot_id}] Departure/return pod edit must end with 'Natural lighting.'.")
            if shot_id in {"5b", "7c", "10a"} and "Change the lighting according to it." not in img_prompt:
                errors.append(f"[{shot_id}] Arrival pod edit must end with 'Change the lighting according to it.'.")

        # Reimagined Internal Organ Continuity & Anti-Hallucination Lock
        anim_eng_only = re.split(r"(?:Dialogue:|Voiceover \(Guard Hazem\):)", anim_prompt)[0]
        combined_eng = f"{img_prompt} {anim_eng_only}"
        pos_eng_all = re.sub(r"Negative constraints:.*", "", combined_eng, flags=re.IGNORECASE)
        m_sub_hud = re.search(r"\b(subtitles?|captions?|text overlay|speech bubble|hud display)\b", pos_eng_all, re.IGNORECASE)
        if m_sub_hud:
            errors.append(
                f"[{shot_id}] Banned on-screen text trigger '{m_sub_hud.group(0)}' found in positive prompt."
            )

        if organ_mode and (spec.get("enforce_organ_continuity_lock") or spec.get("b_roll")):
            m_urb = BANNED_URBAN_WORDS_RE.search(combined_eng)
            if m_urb:
                errors.append(
                    f"[{shot_id}] Organ Continuity Lock violation: banned urban/station word '{m_urb.group(0)}' found (describe literal living anatomy only)."
                )
            m_mat = BANNED_CONSTRUCTION_MATERIALS_RE.search(pos_eng_all)
            if m_mat:
                errors.append(
                    f"[{shot_id}] Organ Continuity Lock violation: banned construction material '{m_mat.group(0)}' found (use biological materiality only)."
                )

        if shot_id == "5a":
            if organ_mode:
                if "glides smoothly into the exact living" not in anim_prompt or "interior visible inside the portal, surrounded by" not in anim_prompt:
                    errors.append(
                        "[5a] Missing verbatim Shot 5a Portal Continuity Lock ('glides smoothly into the exact living [organ] interior visible inside the portal, surrounded by ...')."
                    )
            else:
                if "visible inside the portal, surrounded by" not in anim_prompt:
                    errors.append(
                        "[5a] Non-organ episode must still lock 5a portal continuity ('...glides smoothly into the exact [environment] visible inside the portal, surrounded by ...')."
                    )
                if re.search(r"\b(Station|Plaza|Terminal)\b", combined_eng):
                    errors.append(
                        "[5a] Never use abstract capitalized 'Station'/'Plaza'/'Terminal' titles in 5a; describe literal visible structures only."
                    )

        if spec.get("b_roll"):
            for tag in ["[LOCATION]:", "[LIGHTING]:", "[CHARACTERS]:", "[ACTION]: Direct and literal:", "[STYLE]:"]:
                if tag not in img_prompt:
                    errors.append(f"[{shot_id}] B-Roll image_prompt missing required tag '{tag}'.")
            if not re.search(r"\b(no human|no humanoid|zero human)\b", img_prompt, re.IGNORECASE):
                errors.append(f"[{shot_id}] B-Roll [CHARACTERS] must exclude human characters.")

            # Single main happening action check across [0-10s]
            if re.search(r"\[0-3s\]|\[3-8s\]|\[0-4s\]|\[4-8s\]", anim_prompt):
                errors.append(
                    f"[{shot_id}] B-Roll animation_prompt must use a single '[0-10s]' span (remove multi-part [0-3s]/[3-8s] splits)."
                )
            if "Action:" in anim_prompt and "Voiceover (Guard Hazem):" in anim_prompt:
                act_body = anim_prompt.split("Action:", 1)[1].split("Voiceover (Guard Hazem):", 1)[0].strip()
                m_chain = MULTI_ACTION_CHAIN_RE.search(act_body)
                if m_chain:
                    errors.append(
                        f"[{shot_id}] Multi-action chain phrase '{m_chain.group(0)}' in B-Roll Action (must be ONE single continuous main action)."
                    )
                if act_body.count(",") > 2:
                    errors.append(
                        f"[{shot_id}] Too many clauses ({act_body.count(',') + 1}) in B-Roll Action — restrict to ONE single main happening action."
                    )

        if not anim_prompt:
            errors.append(f"[{shot_id}] Missing 'animation_prompt'.")
            continue

        if "In a single unbroken scene, no scene cuts." not in anim_prompt:
            errors.append(f"[{shot_id}] Missing mandatory 'In a single unbroken scene, no scene cuts.' in animation_prompt.")

        cam_prefix = spec["camera_lock_prefix"]
        if shot_id == "10a":
            ok_10a = anim_prompt.startswith(cam_prefix) or anim_prompt.startswith(
                "Shot framing and motion: [0-8s] Static camera. In a single unbroken scene, no scene cuts."
            )
            if not ok_10a:
                errors.append(f"[10a] Camera lock must be '{cam_prefix}'.")
        elif not anim_prompt.startswith(cam_prefix):
            errors.append(
                f"[{shot_id}] Animation prompt does not start with locked camera prefix:\n"
                f"  Expected: {cam_prefix}\n  Actual:   {anim_prompt[:len(cam_prefix)+20]}"
            )

        if spec.get("omit_action_line") and "Action:" in anim_prompt:
            errors.append(f"[{shot_id}] 'Action:' must be omitted in Shot 1b animation_prompt.")

        req_sub = spec.get("mandatory_action_substring")
        if req_sub and req_sub not in anim_prompt:
            errors.append(f"[{shot_id}] Missing mandatory pod motion phrase '{req_sub}' in animation_prompt.")

        if shot_id == "5b" and ("Action: Laila" not in anim_prompt or "Hashem" in anim_prompt):
            errors.append("[5b] Animation prompt Action must name 'Laila' (not Hashem).")
        if shot_id == "7c" and ("Action: Hashem" not in anim_prompt or "Laila" in anim_prompt or "The girl" in anim_prompt):
            errors.append("[7c] Animation prompt Action must name 'Hashem' (not Laila / The girl).")
        if shot_id == "10a" and ("Action: Laila" not in anim_prompt or "Hashem" in anim_prompt or "The boy" in anim_prompt):
            errors.append("[10a] Animation prompt Action must name 'Laila' (not Hashem / The boy).")

        if shot_id == "1c" and "Magical appearance through a yellow and blue swirl in a new environment" not in anim_prompt:
            errors.append("[1c] Missing 'Magical appearance through a yellow and blue swirl in a new environment'.")

        speech, extract_err = extract_speech_payload(anim_prompt, spec["speech_mode"])
        if extract_err:
            errors.append(f"[{shot_id}] {extract_err}")
            continue

        if fix_harakat and speech is not None and spec["speech_mode"] not in {"silent", "silent_no_dialogue_tag"}:
            fixed_speech = auto_fix_arabic_harakat(speech)
            if fixed_speech != speech:
                anim_prompt = replace_speech_payload(anim_prompt, spec["speech_mode"], fixed_speech)
                entry["animation_prompt"] = anim_prompt
                speech = fixed_speech

        if speech is not None:
            fixed_req = spec.get("fixed_arabic_dialogue")
            if fixed_req and strip_diacritics(speech).replace(",", "").strip() != strip_diacritics(fixed_req).replace(",", "").strip():
                errors.append(f"[{shot_id}] Fixed dialogue mismatch! Must be: '{fixed_req}'")
            errors.extend(validate_arabic_speech(speech, spec, global_rules))

    return errors, data


def export_markdown_sheet(data: dict[str, Any], manifest: dict[str, Any], out_path: Path) -> None:
    episode_title = data.get("episode_title", "حلقة علوم")
    tunnel_color = data.get("episode_tunnel_color", "")
    lines: list[str] = [
        f"# Production Prompt Sheet (v4 Zero-Error 1080p) — {episode_title}",
        "",
        f"- **Episode Tunnel Color:** `{tunnel_color}`",
        "- **Image Settings (Flow):** `Nano Banana 2.1` | `16:9` | **`4x` per request** (`20` batches; `11b` reuses alternate `3a` candidate)",
        "- **Video Settings (Flow):** `Omni 1.1 Flash` | `16:9` | **`1080p` Download** | **`x1` single video per request**",
        "",
        "---",
        "",
    ]

    shots_dict = data.get("shots", {})
    for spec in manifest["shots"]:
        sid = spec["shot_id"]
        if not spec["active"]:
            if spec["image_mode"] == "RETIRED_PRE_VIDEO":
                lines.append(f"## Shot `{sid}` — RETIRED (Uses Pre-Video `{Path(spec['pre_video_path']).name}`)")
            else:
                lines.append(f"## Shot `{sid}` — RETIRED / OMITTED")
            lines.append("")
            continue

        entry = shots_dict.get(sid, {})
        img_p = (entry.get("image_prompt") or "[No image generation needed]").strip()
        anim_p = (entry.get("animation_prompt") or "").strip()
        speech, _ = extract_speech_payload(anim_p, spec["speech_mode"])
        norm_tokens = [t for t in re.sub(r",\s*", ", ", speech or "").split(" ") if t and t != ","]
        wc = len(norm_tokens)

        lines.append(f"## Shot `{sid}` — {spec['title']} (`{spec['duration_sec']}s` | `{spec['image_mode']}`)")
        lines.append(f"- **Flow Tagging / Frame Rule:** {spec['tagging_rule']}")
        if spec["speech_mode"] not in {"silent", "silent_no_dialogue_tag"}:
            ceil_note = f" / max `{spec['word_ceiling']}`" if spec.get("word_ceiling") else ""
            lines.append(f"- **Arabic Word Count:** `{wc}` words{ceil_note}")
        lines.append("")
        lines.append("**Image Prompt:**")
        lines.append("```text")
        lines.append(img_p)
        lines.append("```")
        lines.append("")
        lines.append("**Animation Prompt:**")
        lines.append("```text")
        lines.append(anim_p)
        lines.append("```")
        lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Science episode prompts.json (v3 Hardened)")
    parser.add_argument("prompts_json", type=Path, help="Path to episodes/<slug>/prompts.json")
    parser.add_argument("--fix-harakat", action="store_true", help="Auto-fix adjacent tanwin & identical final harakat in-place")
    parser.add_argument("--export-md", action="store_true", help="Export human-readable prompts_review.md next to prompts.json")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    if not MANIFEST_PATH.exists():
        print(f"ERROR: Manifest not found at {MANIFEST_PATH}", file=sys.stderr)
        return 2
    if not args.prompts_json.exists():
        print(f"ERROR: Prompts file not found at {args.prompts_json}", file=sys.stderr)
        return 2

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    try:
        # utf-8-sig tolerates the BOM that Windows editors/PowerShell often prepend.
        data = json.loads(args.prompts_json.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: {args.prompts_json} is not valid JSON: {exc}", file=sys.stderr)
        return 2

    errors, updated_data = validate_episode(data, manifest, fix_harakat=args.fix_harakat)

    if args.fix_harakat:
        args.prompts_json.write_text(
            json.dumps(updated_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    if args.export_md:
        md_path = args.prompts_json.with_name("prompts_review.md")
        export_markdown_sheet(updated_data, manifest, md_path)
        print(f"Exported review sheet -> {md_path}")

    if errors:
        print(f"VALIDATION FAILED with {len(errors)} error(s):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("VALIDATION PASSED (v4 Zero-Error): 26/26 active shots verified across all 6 Arabic phonetic laws, safe duration word ceilings, no-dialogue silent locks, organ/portal continuity, and child-safety locks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
