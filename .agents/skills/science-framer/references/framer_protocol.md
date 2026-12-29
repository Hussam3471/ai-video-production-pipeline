# Complete Verbatim Science Framer Protocol (Zero-Omission Specification — v4 Zero-Error & 1080p Cinema Edition)

## 1. Active vs. Retired Shot Architecture (31 Slots -> 26 Active 1080p Videos, 20 Image Batches)
- **26 Active Generated Video Shots (`1080p` Download):** `1a, 1b, 1c, 2b, 2d, 3a, 3c, 4a, 5a, 5b, 6a, 6b, 7a, 7b, 7c, 8a, 8b, 9a, 9b, 10a, 10b, 10c, 11a, 11b, 12b, 12c`
- **20 Active Image Batches (`Nano Banana 2.1`, `16:9`, `4x`):** `1a, 1b, 3a, 3c, 4a, 5a, 5b, 6a, 6b, 7a, 7b, 7c, 8a, 8b, 9a, 9b, 10a, 10b, 10c, 11a`
- **6 Non-Generated Image Shots:**
  - `1c, 2b, 2d, 12b, 12c`: Use Start + End keyframes.
  - **`11b`:** **Zero image generation / zero reverse edit!** Directly pick the best one from the **other 3 remaining candidates** generated in Shot `3a`'s `4x` batch and use it directly as `11b`'s Start Frame.
- **4 Retired Pre-Video Shots (Spliced & CAS-Upscaled from `assets/pre-videos/` to `1080p`):** `2a, 2c, 2e, 12a`
- **1 Completely Retired/Omitted Slot:** `3b`
- **Authoritative Per-Shot Video Durations (`Omni 1.1 Flash`, `16:9`, **`1080p` Download**, `x1` STRICTLY):**
  - **`6s` (7 shots):** `3a, 7a, 7b, 7c, 9a, 11a, 11b`
  - **`8s` (9 shots):** `1a, 1b, 1c, 3c, 4a, 5a, 5b, 9b, 10a`
  - **`10s` (10 shots):** `2b, 2d, 6a, 6b, 8a, 8b, 10b, 10c, 12b, 12c`

---

## 2. Reimagined Internal Organ Continuity & Shot 5a Portal Anti-Hallucination Lock (MANDATORY)

Whenever an episode takes place inside a human or animal body organ or in the open-air sky reimagined from the inside with a city-themed or factory-themed design (such as the brain, heart, lungs, or stomach), strictly preserve the living biological identity of the organ and prevent post-portal hallucinations by enforcing ALL FIVE constraints:

1. **Biological Materiality Over Literal Urban Architecture:**
   Express any city-themed or factory-themed concept strictly through **organized living anatomy** rather than man-made construction. Avenues, relay towers, hubs, or production lines must be described exclusively as living biological forms made of **soft organic tissue, folded membranes, pulsing vessels, branching neural fibers, and bioluminescent cellular surfaces**. **NEVER** describe or allow `concrete`, `metal`, `asphalt`, `brick`, `glass buildings`, `paved floors`, or `mechanical signage`.
2. **Ban Urban Trigger Words and Abstract Station Titles:**
   **NEVER** write urban or transit trigger words such as `Station`, `plaza`, `square`, `terminal`, `lobby`, `courtyard`, `street`, `platform`, or `hall`, and **NEVER** include capitalized conceptual names from the script (such as `Sensory Processing Station`) in ANY Image Prompt or Animation Prompt. Always translate the scenario's station name into its **literal visual organic structures**.
3. **Shot 5a Portal Image Prompt Lock:**
   Inside the frameless round mirror portal of Shot `5a`, describe the environment exclusively through its visible reimagined organ anatomy, organic textures, organized biological layout, and internal lighting, with **zero station titles or urban nouns**.
4. **Shot 5a Animation Prompt Continuity Lock (`no dialogue` + Exact Portal Entry Pattern):**
   - Remove `"Dialogue:"` completely from Shot `5a`'s Animation Prompt, and append `"no dialogue"` at the end of `Action:`.
   - Never command the vehicle to arrive at a named station or plaza. Lock `Action:` strictly to entering and expanding the exact visual already visible inside the Start Frame's portal using this **exact phrasing pattern**:
     ```text
     Action: The hover pod exits the glowing [episode tunnel color] light tunnel through the portal and glides smoothly into the exact living [organ] interior visible inside the portal, surrounded by [concise literal description of the organic structures shown inside the portal], no dialogue.
     ```
5. **Cross-Shot Organ Consistency (`5b, 7a, 7b, 7c, 9a, 9b, 10a, 11a`):**
   Apply the exact same literal organic phrasing (without `station`, `plaza`, `square`, `terminal`, `lobby`, `courtyard`, `street`, `platform`, or `hall`) across ALL subsequent outer-environment directive edits and exterior approaches so the reimagined organ stays visually unified throughout the episode.

---

## 3. All 6 Arabic Phonetic, Tanwin, Identical-Harakah, & Word-Ceiling Laws

1. **Strict Per-Shot Word Ceilings (Zero Clipped Speech Lock):**
   - **`6s` Spoken Cabin Shots (`7a, 7c, 9a`):** Maximum **`11` Arabic words** (`11a` uses its fixed 7-word dialogue).
   - **`8s` Spoken Shots (`1a, 1b, 3c, 4a`):** Maximum **`15` Arabic words** (`5b, 10a`: max **`14` words**).
   - **Shot `2b` (`10s`):** Maximum **`14` Arabic words** (including mandatory `"أَيُّها المُدير,"` opener). Remove all complimentary adjectives attached to `"فرصة"` (never write `"فرصة مثالية"`, `"فرصة رائعة"`, etc.).
   - **Shots `2d, 12c` (`10s`) & `6a, 6b, 8a, 8b, 10b, 10c` (`10s` B-Roll Voiceovers):** Maximum **`16` Arabic words**.
   - **Shot `12b` (`10s` Hashem's Summary):** Maximum **`13` Arabic words**.
   - **All 5 Silent Flight Shots (`3a, 5a, 7b, 9b, 11b`):** Omit `"Dialogue:"` completely and end `Action:` with `", no dialogue."` (`speech_mode = "silent_no_dialogue_tag"`).
   - **Context-Aware `reimagined_organ_mode`:** Set `"reimagined_organ_mode": true` in `prompts.json` when inside a biological organ (enforces full biological materiality lock); set `"reimagined_organ_mode": false` for non-biological science topics (space, electricity, weather, physics) while STILL locking `5a`'s portal entry to `"visible inside the portal, surrounded by ..."` without capitalized `Station`/`Plaza` titles!
2. **Tashkeel Law 1 — Absolute Sukun Prohibition:**
   - NEVER place the Arabic sukun (`ْ`, `U+0652`) on any letter of any word.
3. **Tashkeel Law 2 — Pre-Glide Undiacritized Rule:**
   - Whenever `ا`, `ى`, or an undiacritized `و`/`ي` appears in a word, the letter immediately preceding it MUST carry **ZERO short vowels** (`َ`, `ُ`, `ِ`).
4. **Tashkeel Law 3 — Pause Rule at Utterance End AND Before Every `,`:**
   - Both the final word of every utterance AND every word immediately before `,` MUST carry **ZERO vowels/tanwin** on its final base letter.
5. **Tashkeel Law 4 — Tanwin al-Fath Orthography (`ـاً`):**
   - Mid-clause accusative tanwin on alif is written directly on alif (`اً`), never spelled phonetically with `ن`.
6. **Tashkeel Law 5 — Zero-Adjacent-Tanwin Rule:**
   - Never allow two consecutive words to both carry any tanwin (`ـً`, `ـٌ`, `ـٍ`). Keep the tanwin on the 1st word (at the back in RTL), strip the tanwin from the 2nd word (in front), and place `,` right after that 2nd word.
7. **Tashkeel Law 6 — Identical Final Harakah Rule (CRITICAL NEW RULE):**
   - Whenever two consecutive words have the **exact same short vowel harakah** (`َ` Fatha, `ُ` Damma, or `ِ` Kasra) on their final base letters (e.g., `الكُرَةَ القادِمَةَ` or `فالتَّخَصُّصُ الدَّقيقُ` or `أَنَّ مَناطِقَ`), **keep the harakah on the 1st word**, **remove the last harakah from the 2nd (front) word**, and **put `,` right in front of (after) that 2nd word** (e.g., `الكُرَةَ القادِمَة,`, `فالتَّخَصُّصُ الدَّقيق,`, `أَنَّ مَناطِق,`) so NO two consecutive same-harakah words ever appear next to each other!
8. **Mandatory Safety & Phrase Bans:**
   - **Shots `1a` & `1b` Child-Safety Zero-Organ / Zero-Negative / Zero-Action Lock:** NEVER mention organs/body parts (`جسم`, `جسد`, `أعضاء`, `قلب`, `رئة`, `معدة`, `دم`, `جلد`, `عضلات`, `مخ`, `دماغ`, etc.) or negative/harm wording (`ألم`, `مرض`, `خطر`, `تعب`, `خوف`, `جرح`, etc.) in `1a` or `1b` at any cost! Never include physical body action (no tossing/catching/holding balls).
   - **Shot `1c` Mandatory Spoken Override:** `Dialogue: Hashem: لَقَد تَمَّت دَعوَتُنا إِلى رِحلَةٍ مِن أَجلِ هَذا الموضوع, هَيّا بِنا`
   - **Shot `2b` Filter:** Always start with `"أَيُّها المُدير,"`, replace `"زيارة ميدانية"` -> `"زيارة تعليمية"`, ban `"مثالية"` / complimentary words on `"فرصة"`, max `14` words.
   - **Shot `4a` Deletion:** Permanently delete `"راقبا جيدا"`.
   - **Shot `12c` Deletions:** Permanently delete BOTH `"العظيم"` AND `"الحكيم"` from `12c`'s dialogue.

---

## 4. Exact Verbatim Shot-by-Shot Templates (v3)

### Shot 1a — PRIMARY (`8s`, Static Standing Only, Zero Organs/Negatives)
- **Image Prompt:**
  ```text
  [LOCATION]: A beautiful, grand modern palace interior, featuring sleek contemporary architecture, large floor-to-ceiling windows, and elegant minimalist decor. [LIGHTING]: Warm, inviting cinematic daylight streaming through the massive windows, casting soft atmospheric rays. [CHARACTERS]: [LEFT SIDE] Hashem *(A high-quality, stylized 3D render of a 12-year-old boy with a friendly, confident expression. He has fair skin with a gentle rosy blush, large warm brown eyes, and thick, tousled dark brown hair swept across his forehead. He is sharply dressed in a tailored navy blue suit with bright green piping on the lapels, a crisp white open-collar dress shirt, matching navy dress trousers, a dark belt, and brown leather shoes.)*. [RIGHT SIDE] Laila *(A high-quality, stylized 3D render of a 12-year-old pre-teen girl with a gentle, poised, and serene expression. She has fair skin with a soft rosy blush, large warm brown eyes, and lustrous dark chestnut-brown hair styled with a center part and an intricate crown braid, with soft, deep waves flowing down. She is dressed in a floor-length, high-collared gown of rich deep burgundy-maroon velvet. The gown features elegant silver corded piping along the collar, front placket with small velvet buttons, cuffs, and waist, cinched by a delicate patterned silver-embroidered belt.)*. [ACTION]: Hashem and Laila are standing near the large floor-to-ceiling windows in the grand room, looking at [SAFE_EVERYDAY_OBJECT] as Hashem asks Laila a curious question. [STYLE]: Hyper-realistic 3D CGI, stylized photorealism. Anime-inspired character proportions mixed with 100% photorealistic materials, skin textures, and micro-details. Rendered in Unreal Engine 5, Octane Render, 8k resolution, raytraced lighting. Strictly avoid soft, plastic, or generic Disney/Pixar cartoon looks.
  ```
  *(Note: Avoid banned urban word `hall` if global check runs, or `1a` palace room is outside organ lock).*
- **Animation Prompt:** *(Action = talking / asking ONLY; Dialogue = zero organs, zero negative words)*
  ```text
  Shot framing and motion: [0-8s] Very light zoom-in camera. In a single unbroken scene, no scene cuts. Action: Hashem stands calmly talking and asking Laila a curious question. Dialogue: [SAFE_VOCALIZED_ARABIC_1a_NO_ORGANS_NO_NEGATIVES]
  ```

### Shot 1b — Master Close-Up Directive Edit (`8s`, Right-Side Framing, Left Gaze, Zero Organs/Action)
- **Image Prompt:** *(Delete `laila` and `@`-tag Laila's asset; pick candidate on **right side** looking **left** toward Hashem)*
  ```text
  Identity lock: Using the provided reference image of laila as the exact identity and appearance anchor —generate a close-up of this exact character. Do not alter, reinterpret, or regenerate their identity in any way. Framing: Head-and-shoulders close-up. Shallow depth of field — background softly out of focus. she stays on the right side Expression and pose: A warm, confident, and reassuring smile as she speaks. Lighting continuity: Match the established lighting exactly — warm, soft cinematic daylight. Render quality: Ultra-detailed 8K resolution, Hyper-realistic 3D CGI, stylized photorealism, 100% photorealistic materials and skin textures. Unreal Engine 5. Negative constraints: No text, no letters, no watermarks, no photorealism of actual humans, no generic cartoon style, no distorted anatomy.
  ```
- **Animation Prompt:** *(Omit `Action:` completely; zero organs, zero action activity)*
  ```text
  Shot framing and motion: [0-2s] Camera pushes in on the face. [2-8s] Holds steady. In a single unbroken scene, no scene cuts. Dialogue: [SAFE_VOCALIZED_ARABIC_1b_NO_ORGANS_NO_NEGATIVES]
  ```

### Shot 1c — Swirl Transit (`8s`, Start=`1a` Frame, End=`1c end frame.jpg`)
- **Animation Prompt:**
  ```text
  Shot framing and motion: [0-3s] static Camera. [3-8s] Magical transition covers the screen and appears directly in the next environment. In a single unbroken scene, no scene cuts. Magical smooth teleportation in place through a yellow and blue swirl. Magical appearance through a yellow and blue swirl in a new environment Dialogue: Hashem: لَقَد تَمَّت دَعوَتُنا إِلى رِحلَةٍ مِن أَجلِ هَذا الموضوع, هَيّا بِنا
  ```

### Shot 2b — Dual Screen Assets (`10s`, Max **14** Words, No Complimentary Word on `"فرصة"`)
- **Animation Prompt:**
  ```text
  Static close shot. [2-7s] Zoom-in on the speaking green cell on the screen. [7-10s] zoom out. In a single unbroken scene, no scene cuts. Action: An incoming transmission flashes on the tightly framed main screen, the green reporting cell on the screen reports. Dialogue: Green cell on the screen: أَيُّها المُدير, [VOCALIZED_ARABIC_2b_MAX_14_WORDS_NO_مثالية]
  ```

### Shot 2d — Dual Command Center Assets (`10s`)
- **Animation Prompt:**
  ```text
  Shot framing and motion: [0-2s]. [2-8s] Camera slowly half-arcs around them. Camera returns to the starting camera view. In a single unbroken scene, no scene cuts. Action: small white Guard Hazem enters the scene and warmly invites them to accompany him. Dialogue: [VOCALIZED_ARABIC_2d]
  ```

### Shot 3a — PRIMARY Colored Light Tunnel (`6s`, Yields `3a` Primary + `11b` Alternate Candidate, `no dialogue`)
- Attach futuristic hover pod asset; save Candidate `#A` for `3a` + `5a`, and Candidate `#B` (best of the other 3 candidates) directly for `11b`.
- **Animation Prompt:** `Shot framing and motion: [0-3s] Camera follows close behind the hover pod. [3-6s] Camera continues to track the fast-moving pod. In a single unbroken scene, no scene cuts. Action: The futuristic glass-domed hover pod speeds smoothly forward deep through the glowing [EPISODE_TUNNEL_COLOR] light tunnel, no dialogue.`

### Shot 3c — Pod Destination Close-Up (`8s`, Hashem #1)
- `Shot framing and motion: [0-3s] Static two-shot. [3-8s] Camera drifts closer to Hashem as they talk. In a single unbroken scene, no scene cuts. Action: Hashem excitedly states their destination. the vehicle moves forward. Dialogue: [VOCALIZED_ARABIC_3c]`

### Shot 4a — Guard Hazem Tunnel Anticipation (`8s`, Never `"راقبا جيدا"`)
- `Shot framing and motion: [0-3s] Static two-shot. [3-8s] Camera drifts closer to Guard Hazem as they talk. In a single unbroken scene, no scene cuts. Action: Guard Hazem speaks confidently while piloting the fast-moving hover pod forward, building anticipation. Dialogue: [VOCALIZED_ARABIC_4a]`

### Shot 5a — Portal Entry Sequence (`8s`, Portal Anti-Hallucination Lock + `no dialogue` — Omit `Dialogue:`)
- **Image Prompt:**
  ```text
  Make a frameless round mirror portal showing [LITERAL_LIVING_ORGAN_ANATOMY_ORGANIC_TEXTURES_ORGANIZED_BIOLOGICAL_LAYOUT_AND_INTERNAL_LIGHTING_ZERO_URBAN_NOUNS] at the end of the glowing [EPISODE_TUNNEL_COLOR] light tunnel. Style: Ultra-detailed 8K resolution, Hyper-realistic 3D CGI, stylized photorealism, 100% photorealistic materials, Unreal Engine 5.
  ```
- **Animation Prompt:** *(NO `"Dialogue:"` label! Ends `Action:` with `"no dialogue"`)*
  ```text
  Shot framing and motion: [0-3s] Camera follows close behind the motion. [3-8s] Camera passes through the portal and settles into the new environment. In a single unbroken scene, no scene cuts. Action: The hover pod exits the glowing [EPISODE_TUNNEL_COLOR] light tunnel through the portal and glides smoothly into the exact living [ORGAN] interior visible inside the portal, surrounded by [CONCISE_LITERAL_ORGANIC_STRUCTURES_SHOWN_INSIDE_PORTAL], no dialogue.
  ```

### Shot 5b — Region 1 Arrival (`8s`, Laila #2, Anchored to `5a` Organic Phrasing — Zero `station`/`plaza`)
- **Image Prompt:** `Change the outer environment into realistic calm [LITERAL_ORGANIC_REGION_1_FROM_5a]. Change the lighting according to it.`
- **Animation Prompt:** `Shot framing and motion: [0-2s] Camera pushes in on the face. [2-8s] Holds steady. In a single unbroken scene, no scene cuts. Action: Laila excitedly looks through the glass and announces the first region. Dialogue: [VOCALIZED_ARABIC_5b]`

### Shots 6a, 6b, 8a, 8b, 10b, 10c — PRIMARY Scientific B-Roll (`10s`, `[0-10s]` Single Main Action, Max 16 Words)
- **Image Prompt:** Pure biological materiality when inside an organ (folded membranes, pulsing vessels, cellular surfaces — zero concrete/metal/glass buildings/urban nouns, zero text/numbers).
- **Animation Prompt (`[0-10s]` + ONE single continuous happening action):**
  ```text
  Shot framing and motion: [0-10s] [SINGLE_CONTINUOUS_CAMERA_MOTION]. In a single unbroken scene, no scene cuts. Action: [ONE_SINGLE_MAIN_HAPPENING_ACTION_EVENT_ONLY]. Voiceover (Guard Hazem): [VOCALIZED_ARABIC_MAX_16_WORDS]
  ```

### Shot 7a — Departure from Region 1 (`6s`, Anchored to `5a` Organic Phrasing)
- **Image Prompt:** `Change the outer environment into natural calm [LITERAL_ORGANIC_REGION_1_FROM_5a]. Natural lighting.`
- **Animation Prompt:** `Shot framing and motion: [0-3s] Static two-shot. [3-6s] Camera drifts closer. In a single unbroken scene, no scene cuts. Action: Guard Hazem states the next destination. The vehicle is flying moving forward fast. Dialogue: [VOCALIZED_ARABIC_7a]`

### Shot 7b — Exterior Approach to Region 2 (`6s`, PRIMARY + Hover Pod Asset, `no dialogue`)
- Zero visible characters, zero urban/station nouns.
- **Animation Prompt:** `Shot framing and motion: [0-3s] Camera follows close behind the hover pod. [3-6s] Camera continues to track the fast-moving pod. In a single unbroken scene, no scene cuts. Action: The futuristic hover pod glides smoothly forward toward [LITERAL_ORGANIC_REGION_2_STRUCTURES], no dialogue.`

### Shot 7c — Region 2 Arrival (`6s`, Hashem #3, Max 11 Words, Anchored to `7b` Organic Phrasing)
- **Image Prompt:** `Change the outer environment into realistic calm [LITERAL_ORGANIC_REGION_2_FROM_7b]. Change the lighting according to it.`
- **Animation Prompt:** `Shot framing and motion: [0-2s] Camera pushes in on the face. [2-6s] Holds steady. In a single unbroken scene, no scene cuts. Action: Hashem intently looks through the glass and announces the region. The vehicle moves fast. smooth. Dialogue: [VOCALIZED_ARABIC_7c_MAX_11_WORDS]`

### Shot 9a — Departure from Region 2 (`6s`, Max 11 Words, Anchored to `7b` Organic Phrasing)
- **Image Prompt:** `Change the outer environment into natural calm [LITERAL_ORGANIC_REGION_2_FROM_7b]. Natural lighting.`
- **Animation Prompt:** `Shot framing and motion: [0-3s] Static two-shot. [3-6s] Camera drifts closer. In a single unbroken scene, no scene cuts. Action: Guard Hazem states the next destination. The vehicle is flying moving forward fast. Dialogue: [VOCALIZED_ARABIC_9a_MAX_11_WORDS]`

### Shot 9b — Exterior Approach to Region 3 (`8s`, PRIMARY + Hover Pod Asset, `no dialogue`)
- Zero visible characters, zero urban/station nouns.
- **Animation Prompt:** `Shot framing and motion: [0-3s] Camera follows close behind the hover pod. [3-8s] Camera continues to track the fast-moving pod. In a single unbroken scene, no scene cuts. Action: The futuristic hover pod glides smoothly forward toward [LITERAL_ORGANIC_REGION_3_STRUCTURES], no dialogue.`

### Shot 10a — Region 3 Arrival (`8s`, Laila #4, `(0-8) static camera.`, Anchored to `9b` Organic Phrasing)
- **Image Prompt:** `Change the outer environment into realistic calm [LITERAL_ORGANIC_REGION_3_FROM_9b]. Change the lighting according to it.`
- **Animation Prompt:**
  ```text
  Shot framing and motion: (0-8) static camera. In a single unbroken scene, no scene cuts. Action: Laila looks through the glass and announces the region. The vehicle moves fast. smooth. Dialogue: [VOCALIZED_ARABIC_10a]
  ```

### Shot 11a — Return Departure from Region 3 (`6s`, Strictly Anchored to `9b` Organic Phrasing)
- **Image Prompt:** `Change the outer environment into natural calm [LITERAL_ORGANIC_REGION_3_FROM_9b]. Natural lighting.`
- **Animation Prompt:** `Shot framing and motion: [0-3s] Static two-shot. [3-6s] Camera drifts closer. In a single unbroken scene, no scene cuts. Action: Guard Hazem states the next destination. The vehicle is flying moving forward fast. Dialogue: سَنَعودُ الآنَ إِلى مَركَزِ القيادَة, الرَّئيسي`

### Shot 11b — Return Flight Through Colored Light Tunnel (`6s`, Direct Reuse of Remaining `3a` Candidate, `no dialogue`)
- **Image Prompt:** `[No image generation or reverse edit — directly reuse the best of the other 3 remaining candidates from Shot 3a's 4x batch].`
- **Animation Prompt:** `Shot framing and motion: [0-3s] Camera follows close behind the hover pod. [3-6s] Camera continues to track the fast-moving pod. In a single unbroken scene, no scene cuts. Action: The hover pod journeys back down the glowing [EPISODE_TUNNEL_COLOR] light tunnel, no dialogue.`

### Shot 12b — Hashem's Mission Summary (`10s`, Max **13** Words)
- **Animation Prompt:**
  ```text
  Shot framing and motion: [0-3s] Medium shot. [3-10s] Camera smoothly zooms out. showing Commander Beardless Rashid (center) and Laila (right). In a single unbroken scene, no scene cuts. Action: Hashem speaks enthusiastically and gratefully to Commander Rashid, summarizing his amazement at [EPISODE_SCIENTIFIC_SUMMARY]. Dialogue: [VOCALIZED_ARABIC_12b_MAX_13_WORDS]
  ```

### Shot 12c — Commander Rashid's Closing Wisdom (`10s`, Ban `"العظيم"` & `"الحكيم"`)
- **Animation Prompt:**
  ```text
  Shot framing and motion: [0-3s] Medium shot. [3-10s] zoom-in. In a single unbroken scene, no scene cuts. Action: Commander Rashid smiles wisely and delivers the closing wisdom of the mission, anchoring the educational and spiritual value. Dialogue: [VOCALIZED_ARABIC_12c_NO_العظيم_NO_الحكيم]
  ```
