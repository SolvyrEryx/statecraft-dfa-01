# Statecraft · DFA 01

### Watch a binary string become a decision.

A narrated, frame-by-frame exploration of a deterministic finite automaton that accepts **binary strings ending in `01`**. Follow the current state, watch the active transition, and see each input symbol consumed before the final decision.

**Rahul J · 1CR24AD092 · Individual automata animation**

![Statecraft animation preview](assets/transition-preview.gif)

**[Download the full video](video/Rahul_J_1CR24AD092_DFA_Animation.mp4?raw=true)** · [Read the viva guide](Viva_and_Submission_Guide.txt) · [Explore the storyboard](plan.json)

The full video runs approximately **3 minutes 51 seconds**, at **1920 × 1080, 30 fps**, with H.264 video and AAC narration. Download the MP4 for playback; the GIF above is a short visual preview.

## The idea

The machine remembers only the suffix relevant to the pattern `01`. Three states are enough:

| State | Meaning after reading a prefix | Role |
| :--- | :--- | :--- |
| `q0` | Ends in neither `0` nor `01` | Start |
| `q1` | Ends in `0` | A possible beginning of `01` |
| `q2` | Ends in `01` | Accepting |

![The three-state DFA](assets/automaton.png)

The language is `L = { w in {0,1}* : w ends with 01 }`. The start state is `q0`; the accepting set is `{q2}`.

| Current state | Read `0` | Read `1` |
| :--- | :--- | :--- |
| → `q0` | `q1` | `q0` |
| `q1` | `q1` | `q2` |
| * `q2` | `q1` | `q0` |

Every state has exactly one transition for each input symbol. There are no epsilon transitions.

## Two examples, two outcomes

**Accepted — `1101`**

```text
q0 --1--> q0 --1--> q0 --0--> q1 --1--> q2
```

**Rejected — `010`**

```text
q0 --0--> q1 --1--> q2 --0--> q1
```

The rejected example visits an accepting state before the end. The final `0` moves it out again: **acceptance is checked only after all input is consumed**. The video also covers empty input and other short boundary cases.

## What the animation shows

- A green highlight identifies the current state.
- An orange arrow and moving marker identify the active transition.
- An input pointer advances one symbol at a time; consumed tiles turn green.
- A double circle marks the accepting state, followed by an explicit accept/reject result.
- Narration explains the state meanings, transition table, examples, and boundary cases.

All diagrams and motion are generated directly from Python drawing code. Speech uses the local Microsoft Zira Desktop synthetic voice. The project was created with AI assistance; the source and narration script are included for inspection and learning.

## Rebuild the video

The supplied MP4 plays without installing anything. To regenerate it, use **Windows**, **Python 3.10+**, **FFmpeg on PATH**, and the **Microsoft Zira Desktop** voice available through Windows System.Speech.

```powershell
python -m pip install -r requirements.txt
python make_video.py plan
powershell -File narrate.ps1
python make_video.py render
```

The renderer writes its final MP4, scene clips, previews, and verification report into `output/`. Generated intermediate clips and voice files are ignored by Git. The published MP4 is stored under `video/`.

If PowerShell blocks local scripts, review the script and use an execution policy permitted by your environment. Rendering requires disk space for intermediate clips and can take several minutes.

## Verification

The DFA is checked against the independent rule `word.endswith('01')` for **every binary string of length 0–11: 4,095 cases**. The validator also checks trace length, transition completeness, and both demonstration outcomes.

Run the same check without rendering:

```powershell
python -c "from make_video import validate; print(f'{validate()} binary cases passed')"
```

The published MP4 also passed a full FFmpeg decode check. Its encoded resolution is 1920 × 1080 at 30 fps, with a non-silent AAC audio track. [Rendering report](docs/verification.json)

## Project map

| File | Purpose |
| :--- | :--- |
| `make_video.py` | DFA logic, exhaustive checks, drawing, motion, and encoding |
| `narrate.ps1` | Local speech generation |
| `plan.json` | All 17 scenes and the complete narration script |
| `video/` | Finished MP4 |
| `assets/` | README diagram and animated preview |
| `docs/verification.json` | Render settings and scene durations |
| `Viva_and_Submission_Guide.txt` | State meanings, example traces, and viva questions |

## Academic use

This is a learning project for an individual animated automata demonstration. Confirm that the language matches your selected assignment topic and that your use follows your institution's rules. Be ready to explain the transitions and trace a new string yourself.

## License

[MIT](LICENSE) · Copyright © 2026 Rahul J.
