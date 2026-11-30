# Screen recordings for Twofold's ad videos

The real screen side of the short ads planned in `docs/FOUNDER-FINDINGS.md` (marketing):
everything that happens on a phone screen is recorded from the real product, never drawn by AI.
AI is only for the people around the phone (a guest on her sofa, her reaction, the couple), added later.

All clips are **1080×1920 (9:16), 30 fps, H.264 MP4, no sound**, recorded from the demo plan
(Maya & Theo, 11 August 2027, The Glasshouse) on 2026-11-30.

## The clips (`clips/`)

| File | Length | What's on screen |
|---|---:|---|
| `chat_invite.mp4` | 7.3 s | A chat with "Maya": yesterday's messages, she's typing… "IT'S OFFICIAL 💍💍", then the invitation link arrives as a preview card (Celestial, *Maya & Theo · You're invited*), and a tap on it |
| `invitation_open.mp4` | 11.5 s | Celestial opens: the star envelope with their names, the tap, the opening, a slow scroll to the moon and "Where and when" |
| `chat_reply.mp4` | 7.1 s | Back in the chat: she types "omg this is insane 😭😭 we're SO coming" on the keyboard, sends it, Maya hearts it and answers "AAAH 🥹 can't wait to see you there" |
| `rsvp_yes.mp4` | 7.8 s | On the invitation: she types "Maria Petrova", taps *Send our reply*, confetti, "Thank you. Your reply is with us." |
| `planner_reply.mp4` | 4.1 s | The couple's planner, Invitation → Replies: glides down to the newest answer, "Maria Petrova · Coming · Herb Chicken · 1m ago" |

## How they fit the first ad (about 27 s)

| # | Shot | Source |
|---|---|---|
| 1 | Evening, a woman on her sofa, her phone buzzes | AI (to make) |
| 2 | The link arrives | `chat_invite.mp4` |
| 3 | The invitation opens | `invitation_open.mp4` |
| 4 | Her hand goes to her mouth, she grins | AI (to make) |
| 5 | She replies in the chat | `chat_reply.mp4` (or `rsvp_yes.mp4` for the answer on the invitation itself) |
| 6 | The answer lands in the couple's plan | `planner_reply.mp4` |
| 7 | The couple smiling at their phone together | AI (to make) |
| 8 | End card: "Your invitation, made with Twofold. Try every design free." | edit |

## Rules for using them

- **The chat is our own generic messaging screen**, not WhatsApp's or iMessage's (no logos, no green
  wallpaper): Meta's brand rules restrict using WhatsApp in ads.
- **It's a scene, not a testimonial.** Maya, Theo and Maria are demo names; never caption it as a real
  customer's reaction. Turn on each platform's AI-content label for the AI shots.
- The footage hides the dev setup (the "Demo" badge and the `localhost` credit). Re-record before using
  if the product changes visibly.
- The reply on the invitation was recorded in preview mode, which never sends anything; the recorder
  swaps in a "sent" response for this clip only. It also hides the reply form after sending, as the design
  intends: today Celestial keeps the form on screen after a reply (a bug, being fixed separately).

## Re-recording

With the dev server running (`npm run dev`, demo mode, port 5199):

```bash
node marketing/recordings/record.mjs                    # all clips
node marketing/recordings/record.mjs chat_reply rsvp_yes # just these
```

- `chat.html`: the chat screen; `?scene=invite` or `?scene=reply`. Words and timing live in its script.
- `record.mjs`: drives the pages at 360×640 CSS px ×3, captures Chrome's screencast frames with their
  timestamps into `out/frames/<clip>/` (gitignored), and calls the encoder.
- `encode.swift`: macOS's own H.264 encoder (AVFoundation), no ffmpeg needed. Holds each frame until the
  next, at a constant 30 fps, always 1080×1920.
- Finished files land in `out/`; copy the keepers to `clips/`.
