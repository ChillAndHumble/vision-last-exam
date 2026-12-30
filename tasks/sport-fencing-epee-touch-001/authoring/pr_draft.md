## Summary

Adjudicate 10 real competitive women's epee fencing exchanges (`left_only`, `right_only`, or `double_touch`) from synchronized 30 fps video and 48 kHz piste audio, with all scoreboards, scoring-light bars, and post-touch reactions removed — testing whether frontier agents can match the 40-50 ms FIE electronic scoring machine using fine blade-contact micro-perception fused with steel-vs-body impact acoustics.

- **Type:** New Task
- **Task ID:** `sport-fencing-epee-touch-001`
- **Domain / Capability & Novelty:** `D07 Competitive Sports` · `I. Micro-Perception` · `audio_visual` (`strict_zero_face`). Targets VLE's rarest combined slot (D07 has the fewest merged tasks; `audio_visual` has `0/22` new `v0.2` merges; zero fencing tasks exist across all merged tasks and open PRs). Unlike existing broadcast sports outcome tasks (`sport-snooker-multicushion-001`, `sport-tennis-serve-001`, `sport-badminton-serve-height-001`), epee adjudication combines sub-frame blade-flex micro-perception with acoustic discrimination of non-scoring steel bell-guard/blade rings versus valid damped body impacts against a calibrated 40-50 ms lockout window.
- **HF Asset PR:** N/A. Assets total `3.09 MiB` (`10 x 2.00 s` MP4s) and fit comfortably in Git (`<= 30 MiB`).

### Solvability Reason

In each 2.00 s synchronized 30 fps clip (1024x358, 48 kHz mono piste audio, cropped to exclude all scoring lights and truncated strictly at `f_on - 1` before the first broadcast light frame), the decisive cues lie in the final ~0.15-0.25 s of lunge extension and blade contact together with the 1-12 kHz acoustic impact transients. Tracking both fencers' weapon tips and elastic blade-arch onset identifies the contact frames `t_L` and `t_R`, while inspecting the synchronized audio spectrum separates non-scoring steel-on-steel parries/bell-guard strikes (high-frequency metallic ring) from valid damped tip-on-jacket/hand hits. Comparing valid contact timing against the FIE 40-50 ms lockout window uniquely determines `left_only`, `right_only`, or `double_touch` across all 10 clips (zero commentary speech and zero audible buzzer tone precede the cut; uniform random-guess probability is `1 / 3^10 = 0.0017%`).

### Ground Truth Provenance

All 10 bouts come from a single unedited 1080p @ 30.0 fps official broadcast match (`BV1Rq4y1g7bF`, *2020-2021 全国击剑冠军赛蓬莱站 女子重剑团体冠军赛 江苏 VS 辽宁*, `Bilibili-Academic-Research`). Unlike foil and sabre, epee has zero referee right-of-way subjectivity: ground truth is determined strictly by the FIE-homologated electronic scoring apparatus (750 g tip switch, 40-50 ms lockout, grounded bell-guard/piste rejection), verified frame-by-frame against both the red/green scoring-light overlay and the subsequent `+1/0`, `0/+1`, or `+1/+1` scoreboard increment (visual proof in `tasks/sport-fencing-epee-touch-001/authoring/gt_proof.jpg`). Balanced across classes (`4 left_only`, `3 right_only`, `3 double_touch`) and randomly shuffled.

### Frontier Model Self-Evaluation (REQUIRED BEFORE MARKING READY)

- **TODO (Human Review Step):** Run at least 1 mainstream frontier model (GPT / Claude / Gemini / Qwen) under strictly airgapped evaluation (`web_search = 0`), paste per-bout `X/10` accuracy breakdown and failure analysis here.

## Checklist

- [ ] *(Task PRs)* `python3 scripts/validate_tasks.py tasks/sport-fencing-epee-touch-001` passes with `0 errors`.
- [ ] *(Task PRs)* `harbor run -p tasks/sport-fencing-epee-touch-001 --agent oracle` (`= 1.0`) and `--agent nop` (`= 0.0`) pass.
- [ ] *(Task PRs)* All tolerances, units, and schema rules in `tests/evaluate.py` are stated in `instruction.md` (no leaked GT values in examples), and invalid JSON exits `0` with `reward = 0`.
- [ ] *(Task PRs)* Media is uncompressed, `<= 30 MiB` total in Git, stripped of URLs/IDs/GPS/EXIF, and retains synchronized 48 kHz audio for `audio_visual`.
- [ ] *(New Tasks)* Meets `docs/TASK_DESIGN.md` (originality, random-guess `< 5%`, `Solvability Reason`, frontier model self-eval `X/10`).
- [ ] **"Allow edits by maintainers"** is checked on this PR.
- [ ] **AI usage disclosure:** Antigravity agent assisted with scouting, automated scoreboard flash detection, media sanitization, Harbor 1.4 scaffolding, and robustness checks; human review of media, ground truth, and `instruction.md` pending.
