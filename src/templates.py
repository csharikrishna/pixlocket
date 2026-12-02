"""Built-in, zero-dependency, heavily animated HTML5 templates for PixLocket.

All user-provided fields are strictly escaped for both HTML context and inline
JSON script embedding so no template input can inject markup or script code.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from html import escape
import json
from typing import Any


@dataclass(frozen=True)
class TemplateField:
    key: str
    label: str
    kind: str  # "text" | "textarea" | "select"
    default: str
    max_length: int
    placeholder: str = ""
    options: tuple[str, ...] = ()


@dataclass(frozen=True)
class TemplateSpec:
    id: str
    name: str
    category: str
    tagline: str
    description: str
    accent_color: str
    fields: tuple[TemplateField, ...]


TEMPLATES: tuple[TemplateSpec, ...] = (
    TemplateSpec(
        id="love-letter",
        name="Eternal Bloom",
        category="Romance & Proposal",
        tagline="Wax-sealed love letter + rose-petal canvas + fireworks finale",
        description=(
            "Opens with a floating rose-petal night sky and an interactive wax-sealed envelope. "
            "Clicking unseals the letter with staggered poetic lines and a celebratory proposal finale."
        ),
        accent_color="#e11d48",
        fields=(
            TemplateField("recipient", "To (Her / His Name)", "text", "My Favorite Person", 60, "e.g. Ananya"),
            TemplateField("sender", "From (Your Name)", "text", "Always Yours", 60, "e.g. Harikrishna"),
            TemplateField("headline", "Opening Headline", "text", "Every pixel hid a quiet secret.", 100),
            TemplateField(
                "message",
                "Love Letter (separate paragraphs with blank lines)",
                "textarea",
                "At first, you thought this was just another photo I sent you.\n\n"
                "But just like every ordinary moment feels extraordinary with you around, there was always something deeper waiting right beneath the surface.\n\n"
                "Thank you for being my calm, my laughter, and my favorite adventure.",
                2000,
            ),
            TemplateField("proposal_question", "Finale Question / Callout", "text", "Will you keep writing every tomorrow with me?", 120),
            TemplateField("theme", "Color Mood", "select", "rose", 20, options=("rose", "crimson", "midnight-gold")),
        ),
    ),
    TemplateSpec(
        id="vinyl-mixtape",
        name="Midnight Vinyl",
        category="Romance & Dedication",
        tagline="Interactive spinning vinyl turntable + Web Audio synth + liner notes",
        description=(
            "Drops a stylus onto a spinning glossy vinyl record with ambient Web Audio synthesizer chords, "
            "tracklist memories, and personal liner notes."
        ),
        accent_color="#e03e1a",
        fields=(
            TemplateField("recipient", "Dedicated To", "text", "Harshi", 60),
            TemplateField("sender", "Recorded By", "text", "Side A · Yours", 60),
            TemplateField("headline", "Album Title", "text", "Late Night Frequencies", 80),
            TemplateField(
                "tracks",
                "Tracklist (one per line: Title - Memory)",
                "textarea",
                "01. First Coffee - Couldn't stop talking for three hours\n"
                "02. Rainy Drive - Singing every wrong lyric at midnight\n"
                "03. Quiet Sunday - Still my favorite place to be",
                1200,
            ),
            TemplateField("message", "Sleeve Note", "textarea", "Press play on the turntable whenever you miss me.", 1000),
        ),
    ),
    TemplateSpec(
        id="midnight-fireworks",
        name="Sky Lanterns",
        category="Celebration & Milestones",
        tagline="Interactive fireworks + drifting sky lanterns + milestone counter",
        description=(
            "Launches drifting glowing lanterns and tap-to-explode fireworks across a night sky, paired with a "
            "live milestone counter since your special date."
        ),
        accent_color="#f59e0b",
        fields=(
            TemplateField("recipient", "To", "text", "Us", 60),
            TemplateField("sender", "From", "text", "Forever", 60),
            TemplateField("headline", "Night Sky Dedication", "text", "Every wish rises higher with you.", 100),
            TemplateField("special_date", "Special Date (YYYY-MM-DD)", "text", "2024-02-14", 20, "YYYY-MM-DD"),
            TemplateField(
                "message",
                "Wishes (each paragraph becomes a glowing lantern)",
                "textarea",
                "May every year bring louder laughs and softer mornings.\n\n"
                "Tap anywhere in the sky to launch another firework.",
                1500,
            ),
        ),
    ),
    TemplateSpec(
        id="polaroid-wall",
        name="Polaroid Table",
        category="Memories & Storytelling",
        tagline="Interactive flip-over Polaroid cards with secret handwritten backs",
        description=(
            "Scatters tactile Polaroid cards across a darkroom desk. Click any card to flip it over and read "
            "the hidden memory written on the back."
        ),
        accent_color="#0ea5e9",
        fields=(
            TemplateField("recipient", "Album For", "text", "Our Story", 60),
            TemplateField("sender", "Curated By", "text", "With Love", 60),
            TemplateField("headline", "Table Heading", "text", "Tap any Polaroid to flip it over.", 100),
            TemplateField(
                "cards",
                "Polaroids (one per line: Front Title | Back Secret Note)",
                "textarea",
                "Day One | The moment everything quietly changed.\n"
                "Midnight Walk | Cold air, warm hands, zero rush to go home.\n"
                "Next Chapter | Wherever we go next, I'm all in.",
                1800,
            ),
        ),
    ),
    TemplateSpec(
        id="treasure-quiz",
        name="Heartlock Quiz",
        category="Playful & Interactive",
        tagline="3-riddle interactive lock that bursts open when answered right",
        description=(
            "Locks your final message behind 3 playful custom questions. Answering them unlocks the vault with "
            "a celebration burst and your grand reveal."
        ),
        accent_color="#10b981",
        fields=(
            TemplateField("recipient", "Player Name", "text", "You", 60),
            TemplateField("sender", "From", "text", "Your Secret Keeper", 60),
            TemplateField("q1", "Question 1 | Answer", "text", "What is my favorite drink? | coffee", 120),
            TemplateField("q2", "Question 2 | Answer", "text", "Which month did we meet? | october", 120),
            TemplateField("q3", "Question 3 | Answer", "text", "Say the magic word to unlock | forever", 120),
            TemplateField(
                "message",
                "Final Unlocked Surprise",
                "textarea",
                "You got every single one right! Pack something nice — dinner is on me this Friday at 8 PM.",
                1500,
            ),
        ),
    ),
    TemplateSpec(
        id="celebration",
        name="Golden Confetti",
        category="Celebration & Milestones",
        tagline="Interactive gift card + physics confetti cannon + milestone badge",
        description=(
            "A celebratory keepsake with a glowing confetti cannon that fires multi-color physics confetti on click "
            "around your personal milestone message."
        ),
        accent_color="#d97706",
        fields=(
            TemplateField("recipient", "Recipient Name", "text", "Birthday Star", 60),
            TemplateField("sender", "From", "text", "With Love", 60),
            TemplateField("occasion", "Occasion Badge", "text", "Happy Birthday", 50),
            TemplateField("headline", "Headline", "text", "A secret celebration just for you.", 100),
            TemplateField(
                "message",
                "Celebration Message",
                "textarea",
                "Wishing you a year filled with bold leaps, late-night laughs, and moments you never want to forget.\n\n"
                "Tap the confetti button whenever you need an instant celebration!",
                2000,
            ),
        ),
    ),
    TemplateSpec(
        id="breakout",
        name="Starfall Breakout",
        category="Interactive Arcade",
        tagline="Neon-glass Canvas Breakout game with particle sparks",
        description=(
            "A playable, self-contained HTML5 arcade game with glowing bricks, particle explosions, "
            "increasing level speed, and mouse, touch, or keyboard controls."
        ),
        accent_color="#2e5bff",
        fields=(
            TemplateField("title", "Arcade Game Title", "text", "Starfall Breakout", 80),
        ),
    ),
    TemplateSpec(
        id="cipher-vault",
        name="Cipher Vault",
        category="Mystery & Invitations",
        tagline="Matrix rain + cryptographic scramble-decrypt terminal reveal",
        description=(
            "Boots a sleek dark terminal with falling glyph rain and live character-by-character "
            "decryption to unveil classified coordinates, event details, or a secret note."
        ),
        accent_color="#059669",
        fields=(
            TemplateField("recipient", "Codename / Recipient", "text", "AGENT_01", 60),
            TemplateField("sender", "Issued By", "text", "NODE_ZERO", 60),
            TemplateField("headline", "Transmission Subject", "text", "DECRYPTED PAYLOAD // EYES ONLY", 100),
            TemplateField("secret_code", "Unlock Passphrase (optional, leave blank for auto)", "text", "", 40, "Optional passphrase"),
            TemplateField(
                "message",
                "Classified Message",
                "textarea",
                "Coordinates confirmed: Meet at the rooftop overlooking the city lights at 19:30.\n\n"
                "This dossier traveled inside an ordinary PNG image without touching a single server.",
                2000,
            ),
        ),
    ),
    TemplateSpec(
        id="keepsake-reel",
        name="Starlit Keepsake",
        category="Memories & Storytelling",
        tagline="3D-tilt interactive memory deck over a drifting starfield",
        description=(
            "Turns your paragraphs into a tactile stack of interactive glowing memory cards floating "
            "over an animated deep-space starfield."
        ),
        accent_color="#14b8a6",
        fields=(
            TemplateField("recipient", "Dedicated To", "text", "Us", 60),
            TemplateField("sender", "Curated By", "text", "Yours Truly", 60),
            TemplateField("headline", "Collection Title", "text", "Moments Worth Keeping Forever", 100),
            TemplateField(
                "message",
                "Memory Chapters (each paragraph becomes a card)",
                "textarea",
                "Chapter 01 — The first conversation where hours disappeared in minutes.\n\n"
                "Chapter 02 — Getting caught in the rain and laughing the entire walk back.\n\n"
                "Chapter 03 — Still discovering new reasons to smile every single day.",
                2000,
            ),
        ),
    ),
    TemplateSpec(
        id="studio-card",
        name="Obsidian Card",
        category="Creator & Portfolio",
        tagline="Interactive magnetic particle mesh + sleek digital bio card",
        description=(
            "A crisp dark interactive creator profile with a pointer-reactive constellation mesh, "
            "role badge, bio, and one-click contact copy."
        ),
        accent_color="#0284c7",
        fields=(
            TemplateField("recipient", "Full Name", "text", "Alex Rivera", 60),
            TemplateField("sender", "Role / Tagline", "text", "Design Engineer · Creative Coder", 80),
            TemplateField("headline", "Status / Location", "text", "Building tactile web experiences", 100),
            TemplateField(
                "message",
                "Short Bio",
                "textarea",
                "Crafting fast interfaces, playful binary experiments, and interactive graphics that live right in the browser.",
                1000,
            ),
            TemplateField("contact", "Contact / Handle", "text", "hello@example.com", 80),
        ),
    ),
)

_TEMPLATE_MAP: dict[str, TemplateSpec] = {t.id: t for t in TEMPLATES}


def list_templates() -> list[dict[str, Any]]:
    """Return JSON-serializable metadata for all built-in templates."""
    return [
        {
            "id": spec.id,
            "name": spec.name,
            "category": spec.category,
            "tagline": spec.tagline,
            "description": spec.description,
            "accent_color": spec.accent_color,
            "fields": [asdict(f) for f in spec.fields],
        }
        for spec in TEMPLATES
    ]


def _safe_text(raw: Any, default: str, max_len: int) -> str:
    text = str(raw if raw is not None else default).replace("\r\n", "\n").strip()
    if not text:
        text = default
    return text[:max_len]


def _safe_json_for_script(value: Any) -> str:
    """Serialize data safely for embedding inside an inline <script> block."""
    dumped = json.dumps(value, ensure_ascii=False)
    return (
        dumped.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _paragraphs_html(text: str) -> str:
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not parts:
        parts = [text]
    return "".join(f"<p>{escape(p).replace(chr(10), '<br>')}</p>" for p in parts)


def render_template(template_id: str, values: dict[str, Any] | None = None) -> str:
    """Render one of the built-in templates with strict escaping."""
    spec = _TEMPLATE_MAP.get(template_id)
    if spec is None:
        raise ValueError(f"Unknown template: {template_id}")
    raw = values or {}

    renderers = {
        "breakout": lambda r: _render_breakout(_safe_text(r.get("title"), "Starfall Breakout", 80)),
        "love-letter": _render_love_letter,
        "vinyl-mixtape": _render_vinyl_mixtape,
        "midnight-fireworks": _render_midnight_fireworks,
        "polaroid-wall": _render_polaroid_wall,
        "treasure-quiz": _render_treasure_quiz,
        "celebration": _render_celebration,
        "cipher-vault": _render_cipher_vault,
        "keepsake-reel": _render_keepsake_reel,
        "studio-card": _render_studio_card,
    }
    return renderers[template_id](raw)


def _render_love_letter(raw: dict[str, Any]) -> str:
    recipient = _safe_text(raw.get("recipient"), "My Favorite Person", 60)
    sender = _safe_text(raw.get("sender"), "Always Yours", 60)
    headline = _safe_text(raw.get("headline"), "Every pixel hid a quiet secret.", 100)
    message = _safe_text(
        raw.get("message"),
        "At first, you thought this was just another photo I sent you.\n\n"
        "But just like every ordinary moment feels extraordinary with you around, there was always something deeper waiting right beneath the surface.\n\n"
        "Thank you for being my calm, my laughter, and my favorite adventure.",
        2000,
    )
    question = _safe_text(raw.get("proposal_question"), "Will you keep writing every tomorrow with me?", 120)
    theme = str(raw.get("theme") or "rose")
    themes = {
        "rose": ("#1a0914", "#321024", "#fb7185", "#fda4af", "#fff1f5"),
        "crimson": ("#16070b", "#2d0b14", "#ef4444", "#fca5a5", "#fff5f5"),
        "midnight-gold": ("#0a0e1d", "#18203f", "#f59e0b", "#fde68a", "#fffbeb"),
    }
    bg1, bg2, accent, soft, paper = themes.get(theme, themes["rose"])
    paragraphs = _paragraphs_html(message)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>For {escape(recipient)}</title>
  <style>
    :root {{ --bg1:{bg1}; --bg2:{bg2}; --accent:{accent}; --soft:{soft}; --paper:{paper}; }}
    * {{ box-sizing:border-box; }}
    body {{
      margin:0; min-height:100vh; overflow-x:hidden; color:#fff;
      font-family: Georgia, "Times New Roman", serif;
      background: radial-gradient(circle at 50% 0%, var(--bg2), var(--bg1) 70%);
      display:grid; place-items:center; padding:24px;
    }}
    canvas#sky {{ position:fixed; inset:0; width:100%; height:100%; pointer-events:none; z-index:0; }}
    .stage {{ position:relative; z-index:2; width:min(100%, 720px); }}
    .envelope-wrap {{
      text-align:center; padding:44px 28px; border-radius:28px;
      background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.14);
      backdrop-filter:blur(16px); box-shadow:0 32px 90px rgba(0,0,0,0.45);
      transition:transform .6s cubic-bezier(.2,.8,.2,1), opacity .5s ease;
    }}
    .envelope-wrap.hide {{ opacity:0; transform:scale(.94) translateY(-16px); pointer-events:none; position:absolute; inset:0; }}
    .eyebrow {{
      font-family: ui-sans-serif, system-ui, sans-serif; font-size:11px;
      letter-spacing:.24em; text-transform:uppercase; color:var(--soft); font-weight:700;
    }}
    .envelope-wrap h1 {{ font-size:clamp(28px,5vw,46px); margin:14px 0 12px; font-weight:600; line-height:1.12; }}
    .envelope-wrap p {{ font-family:ui-sans-serif,system-ui,sans-serif; color:rgba(255,255,255,.76); max-width:440px; margin:0 auto 28px; line-height:1.65; }}
    .seal-btn {{
      position:relative; display:inline-flex; align-items:center; gap:12px;
      border:0; border-radius:999px; padding:15px 30px; cursor:pointer;
      background:linear-gradient(135deg, var(--accent), var(--soft)); color:#160810;
      font:700 15px ui-sans-serif,system-ui,sans-serif;
      box-shadow:0 12px 35px rgba(251,113,133,.35);
      animation:pulse 2.2s infinite;
    }}
    .seal-btn:hover {{ transform:translateY(-2px) scale(1.02); }}
    @keyframes pulse {{ 0%,100%{{box-shadow:0 0 0 0 rgba(251,113,133,.45)}} 60%{{box-shadow:0 0 0 18px rgba(251,113,133,0)}} }}

    .letter-card {{
      display:none; opacity:0; transform:translateY(28px) scale(.97);
      background:var(--paper); color:#27151f; border-radius:26px; padding:clamp(26px,5vw,52px);
      box-shadow:0 40px 100px rgba(0,0,0,.55); border:1px solid rgba(255,255,255,.7);
      transition:opacity .8s ease, transform .8s cubic-bezier(.16,1,.3,1);
    }}
    .letter-card.open {{ display:block; }}
    .letter-card.visible {{ opacity:1; transform:translateY(0) scale(1); }}
    .letter-top {{ display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(39,21,31,.12); padding-bottom:14px; margin-bottom:24px; font-family:ui-sans-serif,system-ui,sans-serif; font-size:12px; letter-spacing:.12em; text-transform:uppercase; color:#8a4962; }}
    .letter-card h2 {{ margin:0 0 20px; font-size:clamp(26px,4.5vw,38px); line-height:1.15; color:#220d18; }}
    .letter-body p {{ font-size:clamp(16px,2.2vw,19px); line-height:1.82; margin:0 0 18px; color:#3d2130; opacity:0; transform:translateY(10px); transition:opacity .7s ease, transform .7s ease; }}
    .letter-body p.show {{ opacity:1; transform:translateY(0); }}
    .sign {{ margin-top:26px; font-style:italic; font-size:21px; color:#7c2648; }}
    .proposal-box {{
      margin-top:32px; padding:24px; border-radius:18px; text-align:center;
      background:linear-gradient(145deg, rgba(251,113,133,.13), rgba(253,164,175,.2));
      border:1px solid rgba(225,29,72,.22);
    }}
    .proposal-box h3 {{ margin:0 0 16px; font-size:clamp(20px,3.2vw,26px); color:#220d18; }}
    .actions {{ display:flex; flex-wrap:wrap; justify-content:center; gap:12px; }}
    .yes-btn {{
      border:0; border-radius:999px; padding:13px 28px; cursor:pointer;
      background:var(--accent); color:#fff; font:700 15px ui-sans-serif,system-ui,sans-serif;
      box-shadow:0 10px 26px rgba(225,29,72,.3); transition:transform .2s;
    }}
    .yes-btn:hover {{ transform:scale(1.05); }}
    .dodge-btn {{
      border:1px solid rgba(39,21,31,.2); border-radius:999px; padding:13px 22px; cursor:pointer;
      background:#fff; color:#5e394a; font:600 14px ui-sans-serif,system-ui,sans-serif; transition:transform .18s ease;
    }}
    .finale {{ margin-top:16px; font-family:ui-sans-serif,system-ui,sans-serif; font-weight:700; color:#be123c; font-size:16px; min-height:24px; }}
  </style>
</head>
<body>
  <canvas id="sky"></canvas>
  <main class="stage">
    <section class="envelope-wrap" id="envelope">
      <div class="eyebrow">Hidden inside this photo</div>
      <h1>For {escape(recipient)}</h1>
      <p>{escape(headline)}</p>
      <button class="seal-btn" id="openBtn"><span>♥</span> Open Your Letter</button>
    </section>

    <article class="letter-card" id="letter">
      <div class="letter-top">
        <span>Dear {escape(recipient)}</span>
        <span>PixLocket Keepsake</span>
      </div>
      <h2>{escape(headline)}</h2>
      <div class="letter-body" id="letterBody">{paragraphs}</div>
      <div class="sign">— {escape(sender)}</div>

      <div class="proposal-box">
        <h3>{escape(question)}</h3>
        <div class="actions">
          <button class="yes-btn" id="yesBtn">Yes, Forever ♥</button>
          <button class="dodge-btn" id="noBtn">Let me think…</button>
        </div>
        <div class="finale" id="finaleText"></div>
      </div>
    </article>
  </main>
<script>
(() => {{
  const canvas = document.getElementById('sky');
  const ctx = canvas.getContext('2d');
  let W = canvas.width = window.innerWidth;
  let H = canvas.height = window.innerHeight;
  window.addEventListener('resize', () => {{ W = canvas.width = window.innerWidth; H = canvas.height = window.innerHeight; }});

  const petals = Array.from({{length: 55}}, () => ({{
    x: Math.random() * W, y: Math.random() * H, r: 3 + Math.random() * 5,
    vx: (Math.random() - 0.5) * 0.8, vy: 0.5 + Math.random() * 1.1,
    rot: Math.random() * Math.PI * 2, vr: (Math.random() - 0.5) * 0.03,
    a: 0.28 + Math.random() * 0.55
  }}));
  const sparks = [];

  function burst(cx, cy, count = 85) {{
    const cols = ['#fb7185', '#fda4af', '#fde047', '#f472b6', '#ffffff'];
    for (let i = 0; i < count; i++) {{
      const ang = Math.random() * Math.PI * 2;
      const spd = 2 + Math.random() * 8;
      sparks.push({{
        x: cx, y: cy, vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd - 2,
        life: 1, decay: 0.011 + Math.random() * 0.014,
        color: cols[i % cols.length], size: 2.5 + Math.random() * 3.5
      }});
    }}
  }}

  function tick() {{
    ctx.clearRect(0, 0, W, H);
    for (const p of petals) {{
      p.x += p.vx + Math.sin(p.y * 0.01) * 0.35; p.y += p.vy; p.rot += p.vr;
      if (p.y > H + 20) {{ p.y = -20; p.x = Math.random() * W; }}
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot);
      ctx.fillStyle = 'rgba(251,113,133,' + p.a + ')';
      ctx.beginPath(); ctx.ellipse(0, 0, p.r, p.r * 0.58, 0, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }}
    for (let i = sparks.length - 1; i >= 0; i--) {{
      const s = sparks[i];
      s.x += s.vx; s.y += s.vy; s.vy += 0.14; s.life -= s.decay;
      if (s.life <= 0) {{ sparks.splice(i, 1); continue; }}
      ctx.globalAlpha = s.life; ctx.fillStyle = s.color;
      ctx.beginPath(); ctx.arc(s.x, s.y, s.size, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 1;
    }}
    requestAnimationFrame(tick);
  }}
  tick();

  const env = document.getElementById('envelope');
  const letter = document.getElementById('letter');
  document.getElementById('openBtn').addEventListener('click', () => {{
    burst(W / 2, H / 2, 65);
    env.classList.add('hide');
    letter.classList.add('open');
    requestAnimationFrame(() => letter.classList.add('visible'));
    const ps = document.querySelectorAll('#letterBody p');
    ps.forEach((p, idx) => setTimeout(() => p.classList.add('show'), 250 + idx * 320));
  }});

  const noBtn = document.getElementById('noBtn');
  noBtn.addEventListener('pointerenter', () => {{
    noBtn.style.transform = 'translate(' + ((Math.random() - 0.5) * 160) + 'px,' + ((Math.random() - 0.5) * 60) + 'px)';
  }});
  document.getElementById('yesBtn').addEventListener('click', () => {{
    document.getElementById('finaleText').textContent = 'Locked in forever! ♥ Thank you for making my world brighter.';
    noBtn.style.display = 'none';
    burst(W * 0.3, H * 0.4, 90);
    setTimeout(() => burst(W * 0.7, H * 0.35, 90), 220);
    setTimeout(() => burst(W * 0.5, H * 0.5, 110), 460);
  }});
}})();
</script>
</body>
</html>"""


def _render_vinyl_mixtape(raw: dict[str, Any]) -> str:
    recipient = _safe_text(raw.get("recipient"), "Harshi", 60)
    sender = _safe_text(raw.get("sender"), "Side A · Yours", 60)
    headline = _safe_text(raw.get("headline"), "Late Night Frequencies", 80)
    tracks_raw = _safe_text(
        raw.get("tracks"),
        "01. First Coffee - Couldn't stop talking for three hours\n"
        "02. Rainy Drive - Singing every wrong lyric at midnight\n"
        "03. Quiet Sunday - Still my favorite place to be",
        1200,
    )
    message = _safe_text(raw.get("message"), "Press play on the turntable whenever you miss me.", 1000)
    tracks = [line.strip() for line in tracks_raw.splitlines() if line.strip()][:8]
    tracks_json = _safe_json_for_script(tracks)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(headline)} · For {escape(recipient)}</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;background:radial-gradient(circle at 30% 20%,#261317,#0c0c0f 65%);color:#faf7f2;font-family:system-ui,-apple-system,sans-serif;display:grid;place-items:center;padding:22px}}
    .deck{{width:min(100%,860px);display:grid;grid-template-columns:1fr 1fr;gap:28px;align-items:center;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.12);border-radius:24px;padding:clamp(22px,4vw,38px)}}
    .turntable{{position:relative;display:grid;place-items:center;padding:12px}}
    .vinyl{{
      width:min(270px,68vw);aspect-ratio:1/1;border-radius:50%;
      background:repeating-radial-gradient(circle at center,#111 0,#111 3px,#1e1f24 4px,#111 6px);
      box-shadow:0 24px 60px rgba(0,0,0,.7),inset 0 0 0 2px rgba(255,255,255,.08);
      display:grid;place-items:center;animation:spin 5.5s linear infinite;animation-play-state:paused;
    }}
    .vinyl.playing{{animation-play-state:running}}
    .label{{
      width:38%;aspect-ratio:1/1;border-radius:50%;background:radial-gradient(circle,#ff6a45,#c83312);
      display:grid;place-items:center;text-align:center;padding:10px;color:#fff;font-weight:800;font-size:11px;
      box-shadow:inset 0 0 0 3px rgba(0,0,0,.3);
    }}
    .spindle{{width:12px;height:12px;border-radius:50%;background:#faf7f2;margin:4px auto 0}}
    .arm{{
      position:absolute;right:18px;top:16px;width:90px;height:8px;background:#d1d5db;border-radius:99px;
      transform-origin:82px 4px;transform:rotate(-24deg);transition:transform .6s cubic-bezier(.2,.8,.2,1);
    }}
    .arm.on{{transform:rotate(14deg)}}
    @keyframes spin{{to{{transform:rotate(360deg)}}}}
    .kicker{{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:#ff8566;font-weight:700}}
    h1{{margin:8px 0 6px;font-size:clamp(24px,4vw,34px)}}
    .note{{color:#cbd5e1;font-size:14px;line-height:1.6;margin:0 0 18px}}
    .tracks{{display:flex;flex-direction:column;gap:8px;margin-bottom:20px}}
    .track{{padding:10px 12px;border-radius:10px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);font-size:13px;cursor:pointer;transition:.15s}}
    .track.active,.track:hover{{border-color:#ff6a45;background:rgba(224,62,26,.16)}}
    button{{border:0;border-radius:999px;padding:12px 24px;background:#e03e1a;color:#fff;font-weight:700;cursor:pointer;font-size:14px}}
    @media(max-width:700px){{.deck{{grid-template-columns:1fr}}}}
  </style>
</head>
<body>
  <main class="deck">
    <div class="turntable">
      <div class="arm" id="arm"></div>
      <div class="vinyl" id="vinyl">
        <div class="label"><span>{escape(recipient)}<div class="spindle"></div></span></div>
      </div>
    </div>
    <div>
      <div class="kicker">For {escape(recipient)} · {escape(sender)}</div>
      <h1>{escape(headline)}</h1>
      <p class="note">{escape(message)}</p>
      <div class="tracks" id="trackList"></div>
      <button id="toggleBtn">▶ Drop Needle &amp; Play</button>
    </div>
  </main>
<script>
(() => {{
  const tracks = {tracks_json};
  const list = document.getElementById('trackList');
  const vinyl = document.getElementById('vinyl');
  const arm = document.getElementById('arm');
  const btn = document.getElementById('toggleBtn');
  let playing = false, activeIdx = 0, ctx = null, timer = null;

  function renderTracks() {{
    list.innerHTML = '';
    tracks.forEach((t, i) => {{
      const d = document.createElement('div');
      d.className = 'track' + (i === activeIdx ? ' active' : '');
      d.textContent = t;
      d.addEventListener('click', () => {{ activeIdx = i; renderTracks(); if (!playing) toggle(); }});
      list.appendChild(d);
    }});
  }}
  function chime() {{
    if (!ctx) return;
    const notes = [261.63, 329.63, 392.0, 493.88, 392.0, 329.63];
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.value = notes[Math.floor(Math.random() * notes.length)];
    gain.gain.setValueAtTime(0.001, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.04, ctx.currentTime + 0.15);
    gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 1.4);
    osc.connect(gain); gain.connect(ctx.destination);
    osc.start(); osc.stop(ctx.currentTime + 1.45);
  }}
  function toggle() {{
    playing = !playing;
    vinyl.classList.toggle('playing', playing);
    arm.classList.toggle('on', playing);
    btn.textContent = playing ? '❚❚ Lift Needle' : '▶ Drop Needle & Play';
    if (playing) {{
      if (!ctx && (window.AudioContext || window.webkitAudioContext)) {{
        const AC = window.AudioContext || window.webkitAudioContext;
        ctx = new AC();
      }}
      if (ctx && ctx.state === 'suspended') ctx.resume();
      chime();
      timer = setInterval(chime, 1300);
    }} else if (timer) {{ clearInterval(timer); timer = null; }}
  }}
  btn.addEventListener('click', toggle);
  renderTracks();
}})();
</script>
</body>
</html>"""


def _render_midnight_fireworks(raw: dict[str, Any]) -> str:
    recipient = _safe_text(raw.get("recipient"), "Us", 60)
    sender = _safe_text(raw.get("sender"), "Forever", 60)
    headline = _safe_text(raw.get("headline"), "Every wish rises higher with you.", 100)
    special_date = _safe_text(raw.get("special_date"), "2024-02-14", 20)
    message = _safe_text(
        raw.get("message"),
        "May every year bring louder laughs and softer mornings.\n\nTap anywhere in the sky to launch another firework.",
        1500,
    )
    wishes = [p.strip() for p in message.split("\n\n") if p.strip()] or [message]
    data_json = _safe_json_for_script({"date": special_date, "wishes": wishes})
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Sky Lanterns · {escape(recipient)}</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;background:radial-gradient(circle at bottom,#1f1635,#060812 75%);color:#fff;font-family:system-ui,sans-serif;overflow:hidden;display:grid;place-items:center;padding:24px;cursor:crosshair}}
    canvas{{position:fixed;inset:0;width:100%;height:100%}}
    .hud{{position:relative;z-index:2;max-width:560px;width:100%;text-align:center;background:rgba(8,10,20,.6);border:1px solid rgba(255,255,255,.15);border-radius:24px;padding:30px;backdrop-filter:blur(12px);pointer-events:auto}}
    .tag{{font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:#fcd34d;font-weight:700}}
    h1{{margin:10px 0;font-size:clamp(26px,4.5vw,40px)}}
    .days{{display:inline-block;margin:8px 0 18px;padding:8px 16px;border-radius:999px;background:rgba(245,158,11,.18);border:1px solid rgba(252,211,77,.35);font-family:monospace;font-size:13px;color:#fde68a}}
    .wish{{font-size:16px;line-height:1.7;color:#e2e8f0;min-height:56px;margin-bottom:18px}}
    button{{border:0;border-radius:999px;padding:11px 22px;background:#f59e0b;color:#1c1102;font-weight:800;cursor:pointer}}
    .from{{margin-top:16px;font-size:12px;color:#94a3b8}}
  </style>
</head>
<body>
  <canvas id="sky"></canvas>
  <main class="hud">
    <div class="tag">For {escape(recipient)}</div>
    <h1>{escape(headline)}</h1>
    <div class="days" id="daysCounter"></div>
    <div class="wish" id="wishBox"></div>
    <button id="nextWish">Next Lantern Wish ✨</button>
    <div class="from">Tap anywhere in the sky · From {escape(sender)}</div>
  </main>
<script>
(() => {{
  const DATA = {data_json};
  let wIdx = 0;
  const wishEl = document.getElementById('wishBox');
  const daysEl = document.getElementById('daysCounter');
  const parsedDate = new Date(DATA.date);
  if (!isNaN(parsedDate.getTime())) {{
    const diff = Math.max(0, Math.floor((Date.now() - parsedDate.getTime()) / 86400000));
    daysEl.textContent = diff + ' days since ' + DATA.date;
  }} else {{
    daysEl.textContent = DATA.date;
  }}
  function showWish() {{ wishEl.textContent = DATA.wishes[wIdx % DATA.wishes.length]; }}
  showWish();

  const c = document.getElementById('sky'), ctx = c.getContext('2d');
  let W = c.width = innerWidth, H = c.height = innerHeight;
  addEventListener('resize', () => {{ W = c.width = innerWidth; H = c.height = innerHeight; }});
  const lanterns = Array.from({{length:18}}, () => ({{x:Math.random()*W,y:Math.random()*H,w:14+Math.random()*12,s:0.4+Math.random()*0.7,sw:Math.random()*6}}));
  const sparks = [], cols = ['#fde047','#fb7185','#38bdf8','#34d399','#fb923c'];
  function boom(x, y) {{
    const col = cols[Math.floor(Math.random()*cols.length)];
    for (let i = 0; i < 65; i++) {{
      const a = Math.random()*Math.PI*2, sp = 1.5 + Math.random()*6.5;
      sparks.push({{x,y,vx:Math.cos(a)*sp,vy:Math.sin(a)*sp,life:1,col}});
    }}
  }}
  addEventListener('pointerdown', (e) => {{ if (e.target.tagName !== 'BUTTON') boom(e.clientX, e.clientY); }});
  document.getElementById('nextWish').addEventListener('click', () => {{ wIdx++; showWish(); boom(W*0.5, H*0.28); }});

  function loop() {{
    ctx.fillStyle = 'rgba(6,8,18,0.22)'; ctx.fillRect(0,0,W,H);
    for (const l of lanterns) {{
      l.y -= l.s; l.sw += 0.02; l.x += Math.sin(l.sw)*0.4;
      if (l.y < -40) {{ l.y = H + 30; l.x = Math.random()*W; }}
      ctx.save(); ctx.shadowColor = '#fb923c'; ctx.shadowBlur = 18;
      ctx.fillStyle = 'rgba(253,186,116,0.85)';
      ctx.fillRect(l.x, l.y, l.w, l.w*1.3); ctx.restore();
    }}
    for (let i = sparks.length - 1; i >= 0; i--) {{
      const s = sparks[i]; s.x += s.vx; s.y += s.vy; s.vy += 0.08; s.life -= 0.015;
      if (s.life <= 0) {{ sparks.splice(i,1); continue; }}
      ctx.globalAlpha = s.life; ctx.fillStyle = s.col;
      ctx.beginPath(); ctx.arc(s.x,s.y,2.4,0,Math.PI*2); ctx.fill(); ctx.globalAlpha = 1;
    }}
    requestAnimationFrame(loop);
  }}
  loop(); boom(W*0.25, H*0.3); setTimeout(() => boom(W*0.75, H*0.32), 350);
}})();
</script>
</body>
</html>"""


def _render_polaroid_wall(raw: dict[str, Any]) -> str:
    recipient = _safe_text(raw.get("recipient"), "Our Story", 60)
    sender = _safe_text(raw.get("sender"), "With Love", 60)
    headline = _safe_text(raw.get("headline"), "Tap any Polaroid to flip it over.", 100)
    cards_raw = _safe_text(
        raw.get("cards"),
        "Day One | The moment everything quietly changed.\n"
        "Midnight Walk | Cold air, warm hands, zero rush to go home.\n"
        "Next Chapter | Wherever we go next, I'm all in.",
        1800,
    )
    items = []
    for line in cards_raw.splitlines():
        if not line.strip():
            continue
        if "|" in line:
            front, back = line.split("|", 1)
        else:
            front, back = line, "Always my favorite memory."
        items.append({"front": front.strip(), "back": back.strip()})
    if not items:
        items = [{"front": "Us", "back": "Favorite memory."}]
    cards_json = _safe_json_for_script(items[:9])
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(recipient)} — Polaroid Table</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;background:#121318;color:#faf9f6;font-family:system-ui,sans-serif;padding:32px 20px}}
    .wrap{{max-width:960px;margin:0 auto;text-align:center}}
    .tag{{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:#38bdf8;font-weight:700}}
    h1{{margin:10px 0 8px;font-size:clamp(26px,4vw,40px)}}
    .sub{{color:#94a3b8;font-size:14px;margin:0 0 32px}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:24px}}
    .card-wrap{{perspective:1000px;height:280px;cursor:pointer}}
    .card{{position:relative;width:100%;height:100%;transform-style:preserve-3d;transition:transform .65s cubic-bezier(.22,1,.36,1)}}
    .card-wrap.flipped .card{{transform:rotateY(180deg)}}
    .face{{
      position:absolute;inset:0;backface-visibility:hidden;background:#faf8f3;color:#141720;
      padding:16px 16px 24px;border-radius:4px;box-shadow:0 18px 40px rgba(0,0,0,.45);
      display:flex;flex-direction:column;justify-content:space-between;
    }}
    .photo-box{{flex:1;background:linear-gradient(135deg,#0ea5e9,#1e293b);border-radius:2px;display:grid;place-items:center;color:#fff;font-weight:800;font-size:20px;padding:16px}}
    .caption{{padding-top:14px;font-family:Georgia,serif;font-size:15px;font-weight:700}}
    .back{{transform:rotateY(180deg);background:#1c1e26;color:#f1f5f9;border:1px solid rgba(56,189,248,.35);justify-content:center;align-items:center;padding:24px;text-align:center}}
    .back p{{font-family:Georgia,serif;font-size:17px;line-height:1.65;margin:0}}
    .hint{{margin-top:12px;font-size:11px;color:#38bdf8;letter-spacing:.1em;text-transform:uppercase}}
    .foot{{margin-top:32px;font-size:12px;color:#64748b}}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="tag">For {escape(recipient)} · Curated by {escape(sender)}</div>
    <h1>{escape(headline)}</h1>
    <p class="sub">Click any card on the table to turn it over.</p>
    <div class="grid" id="grid"></div>
    <div class="foot">PixLocket Polaroid Keepsake</div>
  </div>
<script>
(() => {{
  const cards = {cards_json};
  const cols = ['#0284c7,#0f172a','#e11d48,#1e1b2e','#d97706,#1c1917','#059669,#06201a'];
  const grid = document.getElementById('grid');
  cards.forEach((c, idx) => {{
    const wrap = document.createElement('div');
    wrap.className = 'card-wrap';
    wrap.style.transform = 'rotate(' + ((idx % 2 === 0 ? -1.5 : 1.5)) + 'deg)';
    wrap.innerHTML = '<div class="card"><div class="face"><div class="photo-box" style="background:linear-gradient(135deg,' + cols[idx % cols.length] + ')"></div><div class="caption"></div></div><div class="face back"><p></p><div class="hint">Tap to flip back</div></div></div>';
    wrap.querySelector('.photo-box').textContent = '#' + String(idx + 1).padStart(2, '0');
    wrap.querySelector('.caption').textContent = c.front;
    wrap.querySelector('.back p').textContent = c.back;
    wrap.addEventListener('click', () => wrap.classList.toggle('flipped'));
    grid.appendChild(wrap);
  }});
}})();
</script>
</body>
</html>"""


def _render_treasure_quiz(raw: dict[str, Any]) -> str:
    recipient = _safe_text(raw.get("recipient"), "You", 60)
    sender = _safe_text(raw.get("sender"), "Your Secret Keeper", 60)
    message = _safe_text(
        raw.get("message"),
        "You got every single one right! Pack something nice — dinner is on me this Friday at 8 PM.",
        1500,
    )

    def _split_qa(val: Any, fallback: str) -> dict[str, str]:
        txt = _safe_text(val, fallback, 140)
        if "|" in txt:
            q, a = txt.split("|", 1)
        else:
            q, a = txt, "yes"
        return {"q": q.strip(), "a": a.strip().lower()}

    qa = [
        _split_qa(raw.get("q1"), "What is my favorite drink? | coffee"),
        _split_qa(raw.get("q2"), "Which month did we meet? | october"),
        _split_qa(raw.get("q3"), "Say the magic word to unlock | forever"),
    ]
    qa_json = _safe_json_for_script({"qa": qa, "reward": message})
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Heartlock Quiz · {escape(recipient)}</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;background:#071310;color:#ecfdf5;font-family:system-ui,sans-serif;display:grid;place-items:center;padding:24px}}
    .box{{width:min(100%,520px);background:#0c1f1a;border:1px solid rgba(16,185,129,.3);border-radius:22px;padding:32px;box-shadow:0 28px 70px rgba(0,0,0,.5)}}
    .step{{font-family:monospace;font-size:11px;color:#34d399;letter-spacing:.12em}}
    h1{{margin:10px 0 8px;font-size:26px}}
    .q{{font-size:17px;color:#d1fae5;margin:18px 0 14px;line-height:1.5}}
    input{{width:100%;padding:12px 14px;border-radius:10px;border:1px solid rgba(16,185,129,.4);background:#050e0c;color:#fff;font-size:15px;outline:none}}
    button{{margin-top:14px;width:100%;border:0;border-radius:10px;padding:12px;background:#10b981;color:#032219;font-weight:800;font-size:14px;cursor:pointer}}
    .err{{margin-top:10px;font-size:12px;color:#fca5a5;min-height:18px}}
    .reward{{font-size:18px;line-height:1.7;color:#ecfdf5;margin-top:14px;white-space:pre-wrap}}
  </style>
</head>
<body>
  <main class="box">
    <div class="step" id="step">LOCK 1 OF 3 · FOR {escape(recipient.upper())}</div>
    <h1 id="title">Answer to unlock</h1>
    <div class="q" id="question"></div>
    <div id="formWrap">
      <input id="ans" type="text" placeholder="Type your answer…" />
      <button id="submit">Unlock Next →</button>
      <div class="err" id="err"></div>
    </div>
    <div class="reward" id="reward" hidden></div>
    <div style="margin-top:18px;font-size:12px;color:#6ee7b7">— {escape(sender)}</div>
  </main>
<script>
(() => {{
  const DATA = {qa_json};
  let idx = 0;
  const stepEl = document.getElementById('step'), qEl = document.getElementById('question'),
        ans = document.getElementById('ans'), err = document.getElementById('err'),
        formWrap = document.getElementById('formWrap'), reward = document.getElementById('reward');
  function render() {{
    stepEl.textContent = 'LOCK ' + (idx + 1) + ' OF ' + DATA.qa.length;
    qEl.textContent = DATA.qa[idx].q;
    ans.value = ''; err.textContent = ''; ans.focus();
  }}
  function check() {{
    const v = ans.value.trim().toLowerCase();
    if (v === DATA.qa[idx].a || DATA.qa[idx].a === '*') {{
      idx++;
      if (idx >= DATA.qa.length) {{
        stepEl.textContent = 'UNLOCKED ✓';
        document.getElementById('title').textContent = 'You unlocked the surprise!';
        qEl.hidden = true; formWrap.hidden = true;
        reward.textContent = DATA.reward; reward.hidden = false;
      }} else render();
    }} else {{
      err.textContent = 'Not quite! Hint: "' + DATA.qa[idx].a.slice(0, 2) + '..."';
    }}
  }}
  document.getElementById('submit').addEventListener('click', check);
  ans.addEventListener('keydown', (e) => {{ if (e.key === 'Enter') check(); }});
  render();
}})();
</script>
</body>
</html>"""


def _render_celebration(raw: dict[str, Any]) -> str:
    recipient = _safe_text(raw.get("recipient"), "Birthday Star", 60)
    sender = _safe_text(raw.get("sender"), "With Love", 60)
    occasion = _safe_text(raw.get("occasion"), "Happy Birthday", 50)
    headline = _safe_text(raw.get("headline"), "A secret celebration just for you.", 100)
    message = _safe_text(
        raw.get("message"),
        "Wishing you a year filled with bold leaps, late-night laughs, and moments you never want to forget.",
        2000,
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(occasion)} · {escape(recipient)}</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;color:#fff;font-family:system-ui,sans-serif;background:radial-gradient(circle at top,#281c45,#0d0b1a 70%);overflow-x:hidden}}
    canvas{{position:fixed;inset:0;width:100%;height:100%;pointer-events:none}}
    .card{{position:relative;z-index:2;max-width:620px;width:100%;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.16);border-radius:26px;padding:clamp(24px,5vw,44px);backdrop-filter:blur(14px);text-align:center;box-shadow:0 30px 90px rgba(0,0,0,.45)}}
    .badge{{display:inline-block;padding:6px 14px;border-radius:999px;background:rgba(245,158,11,.2);border:1px solid rgba(251,191,36,.45);color:#fde68a;font-size:11px;font-weight:700;letter-spacing:.16em;text-transform:uppercase}}
    h1{{font-size:clamp(30px,5vw,48px);margin:14px 0 8px;letter-spacing:-.03em}}
    .sub{{color:#e5e7eb;font-size:17px;margin:0 0 22px}}
    .msg{{text-align:left;background:rgba(0,0,0,.28);border-radius:16px;padding:20px;line-height:1.75;color:#f3f4f6;margin-bottom:24px}}
    .msg p{{margin:0 0 12px}}.msg p:last-child{{margin:0}}
    button{{border:0;border-radius:999px;padding:13px 28px;background:linear-gradient(135deg,#f59e0b,#fbbf24);color:#1d1202;font:800 14px system-ui,sans-serif;cursor:pointer;box-shadow:0 12px 30px rgba(245,158,11,.35)}}
    button:hover{{transform:translateY(-2px)}}
    .from{{margin-top:18px;font-size:13px;color:#cbd5e1}}
  </style>
</head>
<body>
  <canvas id="fx"></canvas>
  <main class="card">
    <span class="badge">{escape(occasion)}</span>
    <h1>{escape(recipient)}</h1>
    <p class="sub">{escape(headline)}</p>
    <div class="msg">{_paragraphs_html(message)}</div>
    <button id="boom">Launch Confetti Cannon</button>
    <div class="from">Sent with joy by {escape(sender)}</div>
  </main>
<script>
(() => {{
  const c = document.getElementById('fx'), ctx = c.getContext('2d');
  let W = c.width = innerWidth, H = c.height = innerHeight;
  addEventListener('resize', () => {{ W = c.width = innerWidth; H = c.height = innerHeight; }});
  const bits = [], cols = ['#fbbf24','#fb7185','#38bdf8','#34d399','#a78bfa','#fff'];
  function fire() {{
    for (let i = 0; i < 110; i++) {{
      const a = -Math.PI/2 + (Math.random() - 0.5) * 1.4, s = 5 + Math.random() * 11;
      bits.push({{x:W/2,y:H*0.65,vx:Math.cos(a)*s,vy:Math.sin(a)*s,w:6+Math.random()*6,h:4+Math.random()*4,r:Math.random()*6,vr:(Math.random()-0.5)*0.2,col:cols[i%cols.length],life:1}});
    }}
  }}
  function loop() {{
    ctx.clearRect(0,0,W,H);
    for (let i = bits.length - 1; i >= 0; i--) {{
      const b = bits[i]; b.x += b.vx; b.y += b.vy; b.vy += 0.22; b.r += b.vr; b.life -= 0.008;
      if (b.life <= 0 || b.y > H + 30) {{ bits.splice(i,1); continue; }}
      ctx.save(); ctx.globalAlpha = b.life; ctx.translate(b.x,b.y); ctx.rotate(b.r);
      ctx.fillStyle = b.col; ctx.fillRect(-b.w/2,-b.h/2,b.w,b.h); ctx.restore();
    }}
    requestAnimationFrame(loop);
  }}
  loop(); fire();
  document.getElementById('boom').addEventListener('click', fire);
}})();
</script>
</body>
</html>"""


def _render_cipher_vault(raw: dict[str, Any]) -> str:
    recipient = _safe_text(raw.get("recipient"), "AGENT_01", 60)
    sender = _safe_text(raw.get("sender"), "NODE_ZERO", 60)
    headline = _safe_text(raw.get("headline"), "DECRYPTED PAYLOAD // EYES ONLY", 100)
    secret_code = _safe_text(raw.get("secret_code"), "", 40)
    message = _safe_text(
        raw.get("message"),
        "Coordinates confirmed: Meet at the rooftop overlooking the city lights at 19:30.\n\n"
        "This dossier traveled inside an ordinary PNG image without touching a single server.",
        2000,
    )
    payload_json = _safe_json_for_script(
        {"recipient": recipient, "sender": sender, "headline": headline, "message": message, "code": secret_code}
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(headline)}</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;background:#040806;color:#a7f3d0;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;display:grid;place-items:center;padding:20px;overflow-x:hidden}}
    canvas{{position:fixed;inset:0;width:100%;height:100%;opacity:.22;pointer-events:none}}
    .term{{position:relative;z-index:2;width:min(100%,680px);border:1px solid rgba(16,185,129,.4);border-radius:16px;background:rgba(4,12,9,.92);padding:26px;box-shadow:0 0 60px rgba(16,185,129,.14)}}
    .bar{{display:flex;justify-content:space-between;font-size:11px;color:#34d399;border-bottom:1px solid rgba(16,185,129,.22);padding-bottom:10px;margin-bottom:18px}}
    h1{{margin:0 0 14px;font-size:clamp(18px,3vw,24px);color:#ecfdf5}}
    pre{{white-space:pre-wrap;line-height:1.7;font-size:14px;margin:0;color:#d1fae5;min-height:110px}}
    .gate{{margin-top:16px;display:flex;gap:10px;flex-wrap:wrap}}
    input{{flex:1;min-width:180px;background:#020604;border:1px solid rgba(16,185,129,.45);border-radius:8px;padding:10px 12px;color:#ecfdf5;font:inherit}}
    button{{background:#10b981;color:#022c22;border:0;border-radius:8px;padding:10px 18px;font:700 13px inherit;cursor:pointer}}
    .foot{{margin-top:18px;font-size:11px;color:#6ee7b7}}
  </style>
</head>
<body>
  <canvas id="rain"></canvas>
  <main class="term">
    <div class="bar"><span>TARGET: {escape(recipient)}</span><span>ORIGIN: {escape(sender)}</span></div>
    <h1 id="head">INITIALIZING iTXt DECRYPTOR...</h1>
    <pre id="out"></pre>
    <div class="gate" id="gate" hidden>
      <input id="pass" type="password" placeholder="Enter passphrase to decrypt" />
      <button id="unlock">DECRYPT</button>
    </div>
    <div class="foot" id="status">STATUS: STANDBY</div>
  </main>
<script>
(() => {{
  const DATA = {payload_json};
  const c = document.getElementById('rain'), ctx = c.getContext('2d');
  let W = c.width = innerWidth, H = c.height = innerHeight;
  const cols = Math.floor(W / 16), drops = Array(cols).fill(1);
  setInterval(() => {{
    ctx.fillStyle = 'rgba(4,8,6,0.12)'; ctx.fillRect(0,0,W,H);
    ctx.fillStyle = '#10b981'; ctx.font = '14px monospace';
    for (let i = 0; i < drops.length; i++) {{
      const ch = String.fromCharCode(0x30A0 + Math.random() * 96);
      ctx.fillText(ch, i * 16, drops[i] * 16);
      if (drops[i] * 16 > H && Math.random() > 0.975) drops[i] = 0;
      drops[i]++;
    }}
  }}, 45);

  const head = document.getElementById('head'), out = document.getElementById('out'), status = document.getElementById('status');
  function scramble(el, target) {{
    const glyphs = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*';
    let step = 0;
    const timer = setInterval(() => {{
      el.textContent = target.split('').map((ch, idx) => (ch === '\\n' || idx < step) ? ch : glyphs[Math.floor(Math.random()*glyphs.length)]).join('');
      step += Math.max(1, Math.ceil(target.length / 28));
      if (step > target.length) {{ clearInterval(timer); el.textContent = target; }}
    }}, 28);
  }}
  function reveal() {{
    document.getElementById('gate').hidden = true;
    status.textContent = 'STATUS: DECRYPTION COMPLETE';
    scramble(head, DATA.headline);
    scramble(out, DATA.message);
  }}
  if (DATA.code) {{
    document.getElementById('gate').hidden = false;
    head.textContent = 'LOCKED TRANSMISSION';
    out.textContent = 'Enter passphrase to decode embedded payload.';
    status.textContent = 'STATUS: PASSPHRASE REQUIRED';
    document.getElementById('unlock').addEventListener('click', () => {{
      if (document.getElementById('pass').value === DATA.code) reveal();
      else status.textContent = 'STATUS: INVALID PASSPHRASE';
    }});
  }} else {{
    reveal();
  }}
}})();
</script>
</body>
</html>"""


def _render_keepsake_reel(raw: dict[str, Any]) -> str:
    recipient = _safe_text(raw.get("recipient"), "Us", 60)
    sender = _safe_text(raw.get("sender"), "Yours Truly", 60)
    headline = _safe_text(raw.get("headline"), "Moments Worth Keeping Forever", 100)
    message = _safe_text(
        raw.get("message"),
        "Chapter 01 — The first conversation where hours disappeared in minutes.\n\n"
        "Chapter 02 — Getting caught in the rain and laughing the entire walk back.\n\n"
        "Chapter 03 — Still discovering new reasons to smile every single day.",
        2000,
    )
    cards = [p.strip() for p in message.split("\n\n") if p.strip()] or [message]
    cards_json = _safe_json_for_script(cards)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(headline)}</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;background:#070916;color:#f8fafc;font-family:Inter,system-ui,sans-serif;display:grid;place-items:center;padding:24px;overflow:hidden}}
    canvas{{position:fixed;inset:0;width:100%;height:100%;pointer-events:none}}
    .wrap{{position:relative;z-index:2;max-width:560px;width:100%;text-align:center}}
    .tag{{font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:#5eead4;font-weight:700}}
    h1{{margin:10px 0 24px;font-size:clamp(24px,4.5vw,36px)}}
    .card{{min-height:230px;padding:32px;border-radius:24px;background:linear-gradient(155deg,rgba(255,255,255,.11),rgba(255,255,255,.04));border:1px solid rgba(255,255,255,.18);backdrop-filter:blur(14px);display:grid;place-items:center;box-shadow:0 30px 80px rgba(0,0,0,.5);transition:transform .2s ease}}
    .card p{{font-size:19px;line-height:1.7;margin:0;color:#eef2ff}}
    .controls{{margin-top:20px;display:flex;justify-content:center;align-items:center;gap:14px}}
    button{{border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.08);color:#fff;border-radius:999px;padding:10px 20px;font-weight:600;cursor:pointer}}
    button:hover{{background:rgba(255,255,255,.18)}}
    .meta{{margin-top:18px;font-size:12px;color:#94a3b8}}
  </style>
</head>
<body>
  <canvas id="stars"></canvas>
  <main class="wrap">
    <div class="tag">For {escape(recipient)} · From {escape(sender)}</div>
    <h1>{escape(headline)}</h1>
    <div class="card" id="card"><p id="cardText"></p></div>
    <div class="controls">
      <button id="prev">← Prev</button>
      <span id="counter" style="font-size:12px;color:#5eead4"></span>
      <button id="next">Next →</button>
    </div>
    <div class="meta">Embedded inside a PixLocket PNG</div>
  </main>
<script>
(() => {{
  const cards = {cards_json};
  let idx = 0;
  const textEl = document.getElementById('cardText'), ctr = document.getElementById('counter'), card = document.getElementById('card');
  function show() {{ textEl.textContent = cards[idx]; ctr.textContent = (idx + 1) + ' / ' + cards.length; }}
  document.getElementById('prev').addEventListener('click', () => {{ idx = (idx - 1 + cards.length) % cards.length; show(); }});
  document.getElementById('next').addEventListener('click', () => {{ idx = (idx + 1) % cards.length; show(); }});
  card.addEventListener('pointermove', (e) => {{
    const r = card.getBoundingClientRect();
    const rx = ((e.clientY - r.top) / r.height - 0.5) * -10;
    const ry = ((e.clientX - r.left) / r.width - 0.5) * 10;
    card.style.transform = 'perspective(800px) rotateX(' + rx + 'deg) rotateY(' + ry + 'deg)';
  }});
  card.addEventListener('pointerleave', () => card.style.transform = '');
  show();

  const c = document.getElementById('stars'), ctx = c.getContext('2d');
  let W = c.width = innerWidth, H = c.height = innerHeight;
  const stars = Array.from({{length:90}}, () => ({{x:Math.random()*W,y:Math.random()*H,r:Math.random()*1.8+0.4,s:0.2+Math.random()*0.6}}));
  function tick() {{
    ctx.clearRect(0,0,W,H); ctx.fillStyle = '#99f6e4';
    for (const st of stars) {{
      st.y -= st.s; if (st.y < 0) {{ st.y = H; st.x = Math.random()*W; }}
      ctx.beginPath(); ctx.arc(st.x,st.y,st.r,0,Math.PI*2); ctx.fill();
    }}
    requestAnimationFrame(tick);
  }}
  tick();
}})();
</script>
</body>
</html>"""


def _render_studio_card(raw: dict[str, Any]) -> str:
    name = _safe_text(raw.get("recipient"), "Alex Rivera", 60)
    role = _safe_text(raw.get("sender"), "Design Engineer · Creative Coder", 80)
    headline = _safe_text(raw.get("headline"), "Building tactile web experiences", 100)
    bio = _safe_text(
        raw.get("message"),
        "Crafting fast interfaces, playful binary experiments, and interactive graphics that live right in the browser.",
        1000,
    )
    contact = _safe_text(raw.get("contact"), "hello@example.com", 80)
    contact_json = _safe_json_for_script(contact)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(name)} — Card</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;background:#090d16;color:#f1f5f9;font-family:Inter,system-ui,sans-serif;display:grid;place-items:center;padding:24px;overflow:hidden}}
    canvas{{position:fixed;inset:0;width:100%;height:100%;pointer-events:none}}
    .card{{position:relative;z-index:2;max-width:480px;width:100%;padding:34px;border-radius:24px;background:rgba(15,23,42,.78);border:1px solid rgba(56,189,248,.25);backdrop-filter:blur(16px);box-shadow:0 30px 80px rgba(0,0,0,.5)}}
    .pill{{display:inline-block;padding:5px 12px;border-radius:999px;background:rgba(14,165,233,.15);color:#7dd3fc;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase}}
    h1{{margin:14px 0 4px;font-size:32px;letter-spacing:-.03em}}
    .role{{color:#94a3b8;font-size:14px;margin-bottom:18px}}
    .bio{{line-height:1.7;color:#cbd5e1;font-size:15px;margin-bottom:24px}}
    .row{{display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
    button{{border:0;border-radius:12px;padding:11px 18px;background:#38bdf8;color:#082f49;font-weight:700;cursor:pointer}}
    .note{{font-size:12px;color:#7dd3fc}}
  </style>
</head>
<body>
  <canvas id="mesh"></canvas>
  <main class="card">
    <span class="pill">{escape(headline)}</span>
    <h1>{escape(name)}</h1>
    <div class="role">{escape(role)}</div>
    <div class="bio">{_paragraphs_html(bio)}</div>
    <div class="row">
      <button id="copyBtn">Copy {escape(contact)}</button>
      <span class="note" id="copied"></span>
    </div>
  </main>
<script>
(() => {{
  const CONTACT = {contact_json};
  document.getElementById('copyBtn').addEventListener('click', () => {{
    if (navigator.clipboard) navigator.clipboard.writeText(CONTACT).catch(() => {{}});
    document.getElementById('copied').textContent = 'Copied!';
  }});
  const c = document.getElementById('mesh'), ctx = c.getContext('2d');
  let W = c.width = innerWidth, H = c.height = innerHeight;
  const pts = Array.from({{length:45}}, () => ({{x:Math.random()*W,y:Math.random()*H,vx:(Math.random()-0.5)*0.6,vy:(Math.random()-0.5)*0.6}}));
  function tick() {{
    ctx.clearRect(0,0,W,H);
    for (const p of pts) {{
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0 || p.x > W) p.vx *= -1;
      if (p.y < 0 || p.y > H) p.vy *= -1;
    }}
    ctx.strokeStyle = 'rgba(56,189,248,0.16)';
    for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) {{
      const d = Math.hypot(pts[i].x - pts[j].x, pts[i].y - pts[j].y);
      if (d < 140) {{ ctx.beginPath(); ctx.moveTo(pts[i].x, pts[i].y); ctx.lineTo(pts[j].x, pts[j].y); ctx.stroke(); }}
    }}
    ctx.fillStyle = '#38bdf8';
    for (const p of pts) {{ ctx.beginPath(); ctx.arc(p.x,p.y,2,0,Math.PI*2); ctx.fill(); }}
    requestAnimationFrame(tick);
  }}
  tick();
}})();
</script>
</body>
</html>"""


def _render_breakout(clean_title: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(clean_title, quote=True)}</title>
  <style>
    :root {{ color-scheme: dark; --ink:#f3f5ff; --muted:#aab2cb; --line:rgba(255,255,255,.12); }}
    * {{ box-sizing:border-box; }}
    body {{
      margin:0; min-height:100vh; display:grid; place-items:center; padding:24px;
      color:var(--ink); font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
      background:radial-gradient(ellipse at 50% -20%,#303a69 0%,#171d35 42%,#0d1020 100%);
    }}
    .shell {{ width:min(100%,980px); }}
    header {{ display:flex; justify-content:space-between; align-items:end; gap:20px; margin:0 0 16px; }}
    .eyebrow {{ color:#aab8ff; font-size:11px; letter-spacing:.19em; font-weight:800; text-transform:uppercase; }}
    h1 {{ margin:6px 0 0; font-size:clamp(24px,4vw,38px); letter-spacing:-.045em; }}
    .stats {{ display:flex; gap:20px; color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.1em; }}
    .stats strong {{ display:block; color:var(--ink); font-size:21px; letter-spacing:0; margin-top:3px; }}
    .frame {{ position:relative; overflow:hidden; border:1px solid var(--line); border-radius:22px; background:#11182c; box-shadow:0 28px 90px rgba(0,0,0,.38); }}
    canvas {{ display:block; width:100%; height:auto; aspect-ratio:5/3; touch-action:none; }}
    .overlay {{ position:absolute; inset:0; display:grid; place-items:center; padding:24px; text-align:center; background:rgba(9,13,29,.62); backdrop-filter:blur(7px); }}
    .overlay[hidden] {{ display:none; }}
    .dialog {{ max-width:440px; }}
    .dialog h2 {{ margin:0 0 8px; font-size:clamp(23px,4vw,34px); letter-spacing:-.04em; }}
    .dialog p {{ margin:0 0 20px; color:#c0c8df; line-height:1.6; }}
    button {{ border:0; border-radius:999px; padding:12px 22px; color:#101425; background:#d8e1ff; font:700 14px system-ui,sans-serif; cursor:pointer; }}
    button:hover {{ background:#fff; transform:translateY(-1px); }}
    footer {{ display:flex; justify-content:space-between; gap:16px; margin-top:13px; color:#aab2cb; font-size:12px; }}
    @media(max-width:560px) {{ body{{padding:14px}}.stats{{gap:12px}}.stats strong{{font-size:17px}}header{{align-items:start;flex-direction:column}}footer{{flex-direction:column}} }}
  </style>
</head>
<body>
  <main class="shell">
    <header>
      <div><div class="eyebrow">Arcade / 001</div><h1>{escape(clean_title, quote=True)}</h1></div>
      <div class="stats" aria-live="polite">
        <div>Score<strong id="score">0000</strong></div>
        <div>Lives<strong id="lives">3</strong></div>
        <div>Level<strong id="level">01</strong></div>
      </div>
    </header>
    <section class="frame" aria-label="Breakout game">
      <canvas id="game" width="900" height="540" aria-label="Breakout play field"></canvas>
      <div class="overlay" id="overlay">
        <div class="dialog"><div class="eyebrow">Ready when you are</div><h2 id="message">Clear the field.</h2>
          <p id="detail">Move the paddle with your mouse, touch, or arrow keys. Keep the ball in play and clear every brick.</p>
          <button id="start">Start game</button></div>
      </div>
    </section>
    <footer><span>Move: mouse / touch / ← → &nbsp;·&nbsp; Launch: Space</span><span>Self-contained HTML5 game · no external assets</span></footer>
  </main>
<script>
(() => {{
  const canvas = document.getElementById('game');
  const ctx = canvas.getContext('2d');
  const scoreEl = document.getElementById('score');
  const livesEl = document.getElementById('lives');
  const levelEl = document.getElementById('level');
  const overlay = document.getElementById('overlay');
  const message = document.getElementById('message');
  const detail = document.getElementById('detail');
  const startButton = document.getElementById('start');
  const W = canvas.width, H = canvas.height;
  const keys = new Set();
  const palette = ['#8ea4ff','#a68cff','#d18cff','#ff9ab7','#ffc18c'];
  const sparks = [];
  let paddle, ball, bricks, score, lives, level, state, lastTime, animationId;

  function resetBall() {{ ball = {{ x: W/2, y: H-72, r: 9, vx: 210, vy: -300, stuck: true }}; }}
  function buildBricks() {{
    bricks = [];
    const rows = Math.min(4 + level, 7), cols = 10, gap = 9;
    const left = 42, top = 74, bw = (W - left*2 - gap*(cols-1))/cols, bh = 22;
    for (let r=0; r<rows; r++) for (let c=0; c<cols; c++) {{
      bricks.push({{ x:left+c*(bw+gap), y:top+r*(bh+gap), w:bw, h:bh, hp:1+(r===0 && level>1 ? 1:0), color:palette[r%palette.length], alive:true }});
    }}
  }}
  function emitSparks(x, y, col) {{
    for (let i=0; i<12; i++) {{
      const a = Math.random()*Math.PI*2, s = 60 + Math.random()*170;
      sparks.push({{x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s,life:1,col}});
    }}
  }}
  function newGame() {{
    score=0; lives=3; level=1; paddle={{x:W/2-64,y:H-38,w:128,h:13,speed:620}};
    buildBricks(); resetBall(); state='ready'; updateHud(); showOverlay('Ready when you are','Move the paddle with your mouse, touch, or arrow keys. Keep the ball in play and clear every brick.','Start game');
    draw();
  }}
  function updateHud() {{
    scoreEl.textContent=String(score).padStart(4,'0');
    livesEl.textContent=String(lives); levelEl.textContent=String(level).padStart(2,'0');
  }}
  function showOverlay(title, copy, buttonText) {{
    message.textContent=title; detail.textContent=copy; startButton.textContent=buttonText; overlay.hidden=false;
  }}
  function hideOverlay(){{ overlay.hidden=true; }}
  function launch() {{
    if (state==='ready') {{ state='playing'; ball.stuck=false; hideOverlay(); lastTime=performance.now(); cancelAnimationFrame(animationId); animationId=requestAnimationFrame(frame); }}
    else if (state==='playing' && ball.stuck) ball.stuck=false;
  }}
  function finish(won) {{
    state=won?'won':'over';
    showOverlay(won?'Field cleared.':'Out of lives.', won?'Beautiful run. Start again and beat your score.':'The next run is yours. Give it another shot.','Play again');
  }}
  function nextLevel() {{
    level++; paddle.w=Math.max(88,128-(level-1)*8); paddle.x=(W-paddle.w)/2; buildBricks(); resetBall(); state='ready';
    showOverlay('Level '+String(level).padStart(2,'0'),'A little faster this time. Launch when ready.','Continue'); updateHud();
  }}
  function movePaddle(targetX) {{ paddle.x=Math.max(14,Math.min(W-paddle.w-14,targetX-paddle.w/2)); if(ball.stuck) ball.x=paddle.x+paddle.w/2; }}
  canvas.addEventListener('pointermove', event => {{
    const rect=canvas.getBoundingClientRect();
    movePaddle((event.clientX-rect.left)*(W/rect.width));
  }});
  canvas.addEventListener('pointerdown',()=>{{ if(state==='ready') launch(); }});
  window.addEventListener('keydown',event=>{{
    if(['ArrowLeft','ArrowRight',' '].includes(event.key)) event.preventDefault();
    keys.add(event.key.toLowerCase()); if(event.code==='Space') launch();
  }});
  window.addEventListener('keyup',event=>keys.delete(event.key.toLowerCase()));
  startButton.addEventListener('click',()=>{{ if(state==='over'||state==='won') newGame(); launch(); }});

  function update(dt) {{
    const direction=(keys.has('arrowright')||keys.has('d')?1:0)-(keys.has('arrowleft')||keys.has('a')?1:0);
    if(direction) movePaddle(paddle.x+paddle.w/2+direction*paddle.speed*dt);
    for(let i=sparks.length-1;i>=0;i--){{const s=sparks[i];s.x+=s.vx*dt;s.y+=s.vy*dt;s.life-=dt*2.4;if(s.life<=0)sparks.splice(i,1);}}
    if(state!=='playing') return;
    if(ball.stuck){{ball.x=paddle.x+paddle.w/2;return;}}
    ball.x+=ball.vx*dt; ball.y+=ball.vy*dt;
    if(ball.x<ball.r+8){{ball.x=ball.r+8;ball.vx=Math.abs(ball.vx);}}
    if(ball.x>W-ball.r-8){{ball.x=W-ball.r-8;ball.vx=-Math.abs(ball.vx);}}
    if(ball.y<ball.r+8){{ball.y=ball.r+8;ball.vy=Math.abs(ball.vy);}}
    if(ball.vy>0 && ball.y+ball.r>=paddle.y && ball.y-ball.r<=paddle.y+paddle.h && ball.x>=paddle.x && ball.x<=paddle.x+paddle.w){{
      const hit=(ball.x-(paddle.x+paddle.w/2))/(paddle.w/2);
      const speed=Math.min(570,Math.hypot(ball.vx,ball.vy)*1.025);
      const angle=hit*1.02; ball.vx=Math.sin(angle)*speed; ball.vy=-Math.cos(angle)*speed; ball.y=paddle.y-ball.r-1;
    }}
    for(const brick of bricks){{ if(!brick.alive) continue;
      if(ball.x+ball.r>brick.x && ball.x-ball.r<brick.x+brick.w && ball.y+ball.r>brick.y && ball.y-ball.r<brick.y+brick.h){{
        brick.hp--; if(brick.hp<=0){{brick.alive=false;score+=100;emitSparks(brick.x+brick.w/2,brick.y+brick.h/2,brick.color);}} else {{score+=35;}}
        ball.vy*=-1; updateHud(); break;
      }}
    }}
    if(ball.y-ball.r>H){{ lives--; updateHud(); if(lives<=0){{finish(false);}} else {{resetBall(); state='ready';showOverlay('One more serve.','You have '+lives+' '+(lives===1?'life':'lives')+' left.','Continue');}} }}
    if(bricks.every(brick=>!brick.alive)) nextLevel();
  }}
  function roundedRect(x,y,w,h,r){{ctx.beginPath();ctx.roundRect(x,y,w,h,r);}}
  function draw() {{
    const bg=ctx.createLinearGradient(0,0,0,H); bg.addColorStop(0,'#171f3a');bg.addColorStop(1,'#0f1429');ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);
    ctx.save();ctx.strokeStyle='rgba(255,255,255,.045)';ctx.lineWidth=1;
    for(let x=30;x<W;x+=30){{ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke();}}
    for(let y=30;y<H;y+=30){{ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();}}ctx.restore();
    for(const b of bricks){{if(!b.alive)continue;ctx.save();ctx.shadowColor=b.color;ctx.shadowBlur=13;roundedRect(b.x,b.y,b.w,b.h,6);ctx.fillStyle=b.hp>1?'#f7d0ff':b.color;ctx.fill();ctx.restore();}}
    for(const s of sparks){{ctx.globalAlpha=s.life;ctx.fillStyle=s.col;ctx.fillRect(s.x,s.y,4,4);ctx.globalAlpha=1;}}
    ctx.save();ctx.shadowColor='#a9b9ff';ctx.shadowBlur=20;roundedRect(paddle.x,paddle.y,paddle.w,paddle.h,8);ctx.fillStyle='#e1e7ff';ctx.fill();ctx.restore();
    ctx.save();ctx.shadowColor='#fff2b7';ctx.shadowBlur=24;ctx.beginPath();ctx.arc(ball.x,ball.y,ball.r,0,Math.PI*2);ctx.fillStyle='#fff7d7';ctx.fill();ctx.restore();
    ctx.fillStyle='rgba(255,255,255,.22)';ctx.fillRect(0,H-8,W,1);
  }}
  function frame(now){{const dt=Math.min((now-lastTime)/1000,.025);lastTime=now;update(dt);draw();if(state==='playing')animationId=requestAnimationFrame(frame);}}
  newGame();
}})();
</script>
</body>
</html>"""
