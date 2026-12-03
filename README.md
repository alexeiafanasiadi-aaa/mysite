# AA / Studio Log — MMS102 Multimedia Portfolio

**Live site:** https://mms102-portfolio.vercel.app

Final project for **MMS102** (SDU University, 2026): a multi-page portfolio website presenting image editing, video editing, audio editing, 3D graphics and animation work.

| Student | GitHub username | Role |
|---|---|---|
| Alexey Afanassiadi | `@YOUR-GITHUB-USERNAME` | Individual project — all media, design, development, testing and documentation |

---

## 1. How to launch

The 3D viewer uses JavaScript modules and loads `.glb` files, and the audio spectrum uses the Web Audio API. Browsers block both on `file://` pages, so **open the site through a local web server**:

**Option A — Python (installed on most computers)**
```bash
cd mms102-portfolio
python -m http.server 8000        # on some systems: python3 -m http.server 8000
```
Then open <http://localhost:8000> in Chrome, Edge, Firefox or Safari.

**Option B — VS Code:** install the *Live Server* extension → right-click `index.html` → *Open with Live Server*.

**Option C — Node.js:** `npx serve .`

No build step and no internet connection are required: every library, font and media file is inside the project and referenced with **relative paths**.

---

## 2. Project structure

```
mms102-portfolio/
├── index.html            Home: introduction, Canvas 2D hero, links to every section
├── images.html           01 Image Editing — gallery + full-window lightbox + Canvas before/after tool
├── video.html            02 Video Editing — two edits with native controls and full screen
├── audio.html            03 Audio Editing — three labelled tracks + Canvas spectrum visualiser
├── 3d-graphics.html      04 3D Graphics — Three.js viewer (orbit, zoom, pan, wireframe, full screen)
├── animation.html        05 Animation — 2D animation + interactive Canvas "squash & stretch lab"
├── team.html             06 Team contributions, interface-animation notes, credits
├── css/style.css         One stylesheet for all pages (design tokens, components, responsive rules)
├── js/
│   ├── boot.js           Applies motion preference before first paint
│   ├── main.js           Mobile menu, motion toggle, scroll reveals, one-media-at-a-time
│   ├── hero-canvas.js    Canvas 2D animated hero (home)
│   ├── lightbox.js       Accessible full-window image viewer
│   ├── compare.js        Canvas 2D before/after comparison tool
│   ├── audio-viz.js      Web Audio + Canvas 2D spectrum bars
│   ├── viewer3d.js       Three.js glTF viewer (ES module)
│   └── anim-lab.js       Canvas 2D squash & stretch lab
├── assets/
│   ├── images/           Full-size JPGs + thumbs/ (gallery thumbnails)
│   ├── video/            MP4 (H.264/AAC, fast-start) + poster JPGs
│   ├── audio/            MP3 160 kbps
│   ├── models/           .glb models with embedded textures/materials
│   ├── animation/        MP4 + poster
│   ├── fonts/            Space Grotesk + Inter (woff2) and their OFL licences
│   └── favicon.svg
├── vendor/three/         Three.js r170 (module build + OrbitControls, GLTFLoader, RoomEnvironment)
├── tools/                Scripts that produced the media (see §6)
└── docs/CONTRIBUTIONS.md Contribution report
```

---

## 3. How the requirements are met

| Requirement | Where |
|---|---|
| Multi-page structure, consistent navigation, current page marked, way home | 7 separate HTML pages; same header on every page with `aria-current="page"`, logo → home, breadcrumb, previous/next pager, footer "Back to home" |
| Intro to the portfolio and creator | `index.html` hero + "About the author" |
| Canvas 2D | `compare.js` (before/after tool), `audio-viz.js` (spectrum), `hero-canvas.js` (animated hero), `anim-lab.js` (animation lab) |
| Images: gallery, full-screen view, easy close, aspect ratio kept | `images.html` + `lightbox.js` — `object-fit: contain`; close with ✕, Esc or backdrop click; ← → and swipe to browse |
| Video: plays on site, controls, full screen | `<video controls>` with poster, `preload="metadata"`, `playsinline` |
| Audio: labelled tracks, controls | `<audio controls>` labelled by the track title; nothing autoplays; only one media element plays at a time |
| 3D: rotate/orbit + zoom, materials and textures | `viewer3d.js` — OrbitControls (mouse, touch, keyboard), + / − buttons, reset, auto-rotate, wireframe, full screen; PBR materials and textures embedded in `.glb` |
| Animation section with techniques explained | `animation.html` |
| Title, concept, tools, work performed, author for every work | `<dl class="meta">` block on every work card |
| Responsive (desktop / tablet / mobile) | Fluid type (`clamp`), CSS grid with `auto-fit`, collapsible menu < 980 px; tested at 1366, 768 and 390 px wide with no horizontal overflow |
| Accessibility | Skip link, alt text, labelled controls, visible focus ring, keyboard support in lightbox / compare / 3D, contrast ≥ 4.5:1 for body text |
| Team contributions section | `team.html` + `docs/CONTRIBUTIONS.md` |

---

## 4. Interface animations

All motion uses one easing curve, `cubic-bezier(.2,.7,.2,1)`, and three durations: 160 ms (feedback), 320 ms (menus, overlays), 600 ms (entrances).

| Animation | Technology | Purpose |
|---|---|---|
| Page entrance (fade + 12 px rise) and cross-document View Transitions | CSS `@keyframes`, `@view-transition` | Smooth page changes without delaying navigation; pages stay separate HTML files |
| Scroll reveals, staggered 70 ms | `IntersectionObserver` + CSS transitions | Introduce content gently; content is visible if JS is off |
| Button press scale, arrow nudge, section-card lift + orange disc | CSS transitions on `:hover`, `:focus-visible`, `:active` | Interaction feedback (also on keyboard focus — nothing relies on hover only) |
| Mobile menu wipe + burger → ✕ morph | CSS `clip-path` + `transform` | Shows menu state clearly |
| Lightbox fade/scale, image cross-fade | CSS transitions + JS class toggles | Gallery transition |
| Hero signal field, animation lab | Canvas 2D + `requestAnimationFrame` | Visual identity and teaching tool; pause off-screen / in hidden tabs |
| Marquee of techniques | CSS `@keyframes` (pauses on hover) | Decorative, hidden from screen readers |
| 3D auto-rotate | Three.js OrbitControls | Stops as soon as the visitor touches the model |

**Reduced motion:** the ◐ *Motion* button in the header (saved in `localStorage`) or the operating-system "reduce motion" setting turns off reveals, the marquee, hero animation and 3D auto-rotate. No flashing effects are used.

Responsible contributor: Alexey Afanassiadi (individual project).

---

## 5. Dependencies & credits

| Item | Licence | Use |
|---|---|---|
| [Three.js](https://threejs.org) r170 — `three.module.min.js`, `OrbitControls`, `GLTFLoader`, `RoomEnvironment`, `BufferGeometryUtils` | MIT (`vendor/three/LICENSE`) | 3D viewer |
| [Space Grotesk](https://github.com/floriankarsten/space-grotesk) and [Inter](https://rsms.me/inter/) via [Fontsource](https://fontsource.org) | SIL OFL 1.1 (`assets/fonts/`) | Typography |
| Python 3, Pillow, NumPy, trimesh | open source | Producing images, audio, models, animation frames |
| FFmpeg (libx264, AAC, LAME) | LGPL/GPL | Video editing and media encoding |

No stock images, footage, music or sound samples are used. Parts of the code and media scripts were written with the help of Claude (Anthropic); those commits carry a `Co-Authored-By: Claude` trailer. No other external code is included.

---

## 6. Media production scripts (`tools/`)

Each media file can be rebuilt from scratch, which documents exactly what was done:

```bash
pip install pillow numpy trimesh
python tools/make_images.py      # images + thumbnails
python tools/make_audio.py       # WAV masters → then encode:
for f in assets/audio/*.wav; do ffmpeg -y -i "$f" -b:a 160k "${f%.wav}.mp3"; done; rm assets/audio/*.wav
python tools/make_models.py      # .glb models
bash tools/make_video.sh         # both video edits, the animation and posters
```

These scripts are **not** needed to view the site.

---

## 7. Git and Git LFS

Development history is in this repository; each commit is one logical change (media set, page, feature, fix or documentation).

The largest file is ≈ 4 MB (`beat-cut.mp4`) and the whole project is about 15 MB, so **Git LFS is not required** — every file is stored directly in Git and a normal `git clone` retrieves everything. If larger media are added later:

```bash
git lfs install
git lfs track "*.mp4" "*.glb" "*.wav"
git add .gitattributes
# after cloning a repo that uses LFS:
git lfs pull
```

Submitted commit hash: `__________` (default branch `main`).
