import json, os, random, time
import gradio as gr
import requests

BB_HOST = "my-banking-app-85dfc-default-rtdb.asia-southeast1.firebasedatabase.app"
BB_DB_URL = "https://" + BB_HOST
BB_GAME_DB = BB_DB_URL + "/blind_bag_mp"

W1 = "🌍 World 1: Classic Valley (50 Packs | 1.0x $/s)"
W2 = "🌌 World 2: Astral Dimension ($1B Cash OR Rebirth 3 | 1.5x $/s)"
W3 = "👑 World 3: Omni-God Realm ($100T Cash OR Rebirth 6 | 2.5x $/s)"

BB_WORLDS = {
    W1: {"req_reb": 0, "req_cash": 0, "mult": 1.0, "bg": "#312e81"},
    W2: {"req_reb": 3, "req_cash": 1000000000, "mult": 1.5, "bg": "#4c0519"},
    W3: {"req_reb": 6, "req_cash": 100000000000000, "mult": 2.5, "bg": "#422006"},
}


def fmt_num(n):
  for unit, div in [
      ("Sx", 1e21),
      ("Qi", 1e18),
      ("Qa", 1e15),
      ("T", 1e12),
      ("B", 1e9),
      ("M", 1e6),
      ("K", 1e3),
  ]:
    if n >= div:
      val = n / div
      return f"{val:.1f}{unit}".replace(".0", "")
  return f"{int(n):,}"


def build_150_series():
  series = {}
  w_configs = [
      (
          W1,
          15,
          250000000,
          ["🛍️", "👾", "🍣", "🌌", "🌋", "🌊", "⚡", "🏛️", "⏳", "👑"],
          [
              "Cozy",
              "Retro",
              "Kawaii",
              "Cosmic",
              "Magma",
              "Abyssal",
              "Cyber",
              "Mythic",
              "Chrono",
              "Imperial",
          ],
          [
              "Critters",
              "Arcade",
              "Cafe",
              "Vault",
              "Core",
              "Trench",
              "Matrix",
              "Olympus",
              "Rift",
              "Kingdom",
          ],
          [
              ("Pebble", "🪨", 0x94A3B8),
              ("Sprout", "🌱", 0x4ADE80),
              ("Bunny", "🐰", 0xF9A8D4),
              ("Bear", "🧸", 0xD97706),
              ("Fox", "🦊", 0xF43F5E),
              ("Axolotl", "🦎", 0xFACC15),
          ],
      ),
      (
          W2,
          1000000000,
          25000000000000,
          ["☄️", "🔮", "🕳️", "🧬", "⛩️", "🧪", "❄️", "🎭", "🐉", "💎"],
          [
              "Meteor",
              "Nebula",
              "Void",
              "Celestial",
              "Spirit",
              "Quantum",
              "Glacial",
              "Phantom",
              "Dragon",
              "Sovereign",
          ],
          [
              "Pod",
              "Prism",
              "Core",
              "Forge",
              "Shrine",
              "Lab",
              "Citadel",
              "Opera",
              "Sanctuary",
              "Dimension",
          ],
          [
              ("Wisp", "✨", 0xFDA4AF),
              ("Jelly", "🪼", 0xD8B4FE),
              ("Moth", "🦋", 0xFBBF24),
              ("Wyrm", "🐉", 0x38BDF8),
              ("Knight", "⚔️", 0xC084FC),
              ("Overlord", "☄️", 0xFFFFFF),
          ],
      ),
      (
          W3,
          100000000000000,
          5000000000000000000,
          ["🌞", "🌿", "⚔️", "🪐", "🕰️", "💠", "🔥", "👁️", "👑", "🌟"],
          [
              "Solar",
              "Divine",
              "Valhalla",
              "Zodiac",
              "Eternity",
              "Astral",
              "Nirvana",
              "Eldritch",
              "Apex",
              "Omni",
          ],
          [
              "Flare",
              "Helix",
              "Arsenal",
              "Cosmos",
              "Loom",
              "Diamond",
              "Phoenix",
              "Abyss",
              "Throne",
              "Creator",
          ],
          [
              ("Mote", "🔅", 0xFED7AA),
              ("Hawk", "🦅", 0xFBBF24),
              ("Stag", "🦌", 0x22C55E),
              ("Titan", "🗿", 0x38BDF8),
              ("Seraph", "👼", 0xE879F9),
              ("God", "🌟", 0xFFFFFF),
          ],
      ),
  ]
  rarities = [
      ("Common", 1.0),
      ("Common", 1.2),
      ("Uncommon", 1.8),
      ("Rare", 3.0),
      ("Ultra Rare", 6.0),
      ("1-of-1 Mythic", 30.0),
  ]

  for w_key, p_start, p_end, icons, adjs, nouns, creatures in w_configs:
    ratio = (p_end / p_start) ** (1 / 49.0)
    for i in range(50):
      raw_cost = p_start * (ratio**i)
      mag = 10 ** max(0, len(str(int(raw_cost))) - 2)
      cost = (
          int(round(raw_cost / mag) * mag)
          if raw_cost >= 100
          else int(round(raw_cost))
      )
      icon = icons[i % 10]
      adj = adjs[i % 10]
      noun = nouns[(i // 5) % 10]
      tier_tag = f"#{i + 1}"
      title = f"{icon} {tier_tag} {adj} {noun} (${fmt_num(cost)})"
      bcol = creatures[i % 6][2]
      pool = []
      for idx_c, (c_name, c_icon, c_col) in enumerate(creatures):
        r_name, r_mult = rarities[idx_c]
        pool.append((f"{adj} {c_name} {tier_tag}", r_name, r_mult, c_icon, c_col))
      series[title] = (cost, bcol, w_key, pool)
  return series


BB_SERIES = build_150_series()
BB_WEIGHTS = {
    "Common": 70,
    "Uncommon": 55,
    "Rare": 45,
    "Ultra Rare": 30,
    "Secret": 25,
    "1-of-1 Mythic": 20,
}
BB_FINISHES = [
    ("Standard", 1.0, 82),
    ("✨ Holo Foil", 1.8, 12),
    ("☢️ Glow", 2.5, 4.5),
    ("👑 24K Gold", 4.5, 1.5),
]
HELPER_ANIM_CSS = """
<style>
@keyframes r6PointArm {
  0%, 100% { transform: rotateX(72deg) translateY(0px) translateZ(14px); }
  50% { transform: rotateX(82deg) translateY(-6px) translateZ(20px); }
}
@keyframes r6BodyBob {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-3px); }
}
@keyframes helperSlideIn {
  from { opacity: 0; transform: translateX(14px); }
  to { opacity: 1; transform: translateX(0px); }
}
.r6-stage {
  width: 84px;
  height: 96px;
  perspective: 320px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: radial-gradient(circle, rgba(99,102,241,0.28), rgba(15,23,42,0.9));
  border-radius: 14px;
  border: 2px solid #facc15;
  overflow: visible;
}
.r6-rig {
  position: relative;
  width: 56px;
  height: 78px;
  transform-style: preserve-3d;
  transform: rotateY(-22deg);
  animation: r6BodyBob 2s ease-in-out infinite;
}
.r6-head {
  position: absolute;
  top: 2px;
  left: 14px;
  width: 28px;
  height: 28px;
  border-radius: 5px;
  overflow: hidden;
  border: 1.5px solid #0f172a;
  background: #f5cd30;
  z-index: 3;
}
.r6-head img {
  width: 145%;
  height: 145%;
  margin: -18% 0 0 -22%;
  object-fit: cover;
}
.r6-torso {
  position: absolute;
  top: 31px;
  left: 13px;
  width: 30px;
  height: 28px;
  border-radius: 3px;
  border: 1.5px solid #0f172a;
  z-index: 2;
}
.r6-arm-left {
  position: absolute;
  top: 31px;
  left: 1px;
  width: 11px;
  height: 27px;
  border-radius: 3px;
  border: 1.5px solid #0f172a;
  transform: rotateZ(8deg);
  z-index: 1;
}
.r6-arm-right {
  position: absolute;
  top: 31px;
  right: 1px;
  width: 11px;
  height: 30px;
  border-radius: 3px;
  border: 1.5px solid #facc15;
  transform-origin: top center;
  animation: r6PointArm 0.75s ease-in-out infinite;
  box-shadow: 0 0 10px rgba(250, 204, 21, 0.75);
  z-index: 4;
}
.r6-leg-l, .r6-leg-r {
  position: absolute;
  top: 60px;
  width: 13px;
  height: 17px;
  border-radius: 2px;
  border: 1.5px solid #0f172a;
}
.r6-leg-l { left: 14px; }
.r6-leg-r { right: 14px; }
.helper-text-anim {
  animation: helperSlideIn 0.35s ease-out forwards;
}
</style>
"""


def _roblox_brick_hex(brick_id, default_hex):
  palette = {
      1: "#f2f3f5", 5: "#f5cd30", 21: "#c4281c", 23: "#0d69ac", 24: "#f5cd30",
      26: "#1b2a35", 28: "#287f47", 37: "#4b974b", 102: "#6e99ca", 104: "#6b327c",
      106: "#da8541", 119: "#a4bd47", 192: "#694028", 194: "#a3a2a5", 199: "#635f62",
      208: "#e5e4df", 217: "#7c5c46", 1001: "#f8f8f8", 1003: "#111111", 1004: "#ff0000",
      1009: "#ffff00", 1010: "#0000ff", 1020: "#00ff00",
  }
  return palette.get(brick_id, default_hex)


def get_helper_avatar_html(border_color="#facc15"):
  head_url = "https://dicebear.com"
  c_head, c_torso, c_rarm, c_larm, c_lleg, c_rleg = (
      "#f5cd30", "#1e293b", "#f5cd30", "#f5cd30", "#0f172a", "#0f172a"
  )
  try:
    u_res = requests.post(
        "https://roblox.com",
        json={"usernames": ["AsthePrincipalofC"], "excludeBannedUsers": False},
        timeout=5,
    ).json()
    users = u_res.get("data", [])
    if users:
      uid = users[0]["id"]
      t_res = requests.get(
          f"https://roblox.com{uid}&size=150x150&format=Png&isCircular=false",
          timeout=5,
      ).json()
      thumbs = t_res.get("data", [])
      if thumbs and thumbs[0].get("imageUrl"):
        head_url = thumbs[0]["imageUrl"]

      av_res = requests.get(
          f"https://roblox.com{uid}/avatar", timeout=5
      ).json()
      bc = av_res.get("bodyColors", {})
      if bc:
        c_head = _roblox_brick_hex(bc.get("headColorId"), c_head)
        c_torso = _roblox_brick_hex(bc.get("torsoColorId"), c_torso)
        c_rarm = _roblox_brick_hex(bc.get("rightArmColorId"), c_rarm)
        c_larm = _roblox_brick_hex(bc.get("leftArmColorId"), c_larm)
        c_lleg = _roblox_brick_hex(bc.get("leftLegColorId"), c_lleg)
        c_rleg = _roblox_brick_hex(bc.get("rightLegColorId"), c_rleg)
  except Exception:
    pass

  return f"""
  <div class='r6-stage' style='border-color:{border_color};'>
    <div class='r6-rig'>
      <div class='r6-head' style='background:{c_head};'><img src='{head_url}'/></div>
      <div class='r6-arm-left' style='background:{c_larm};'></div>
      <div class='r6-torso' style='background:{c_torso};'></div>
      <div class='r6-arm-right' style='background:{c_rarm};'></div>
      <div class='r6-leg-l' style='background:{c_lleg};'></div>
      <div class='r6-leg-r' style='background:{c_rleg};'></div>
    </div>
  </div>
  """


BB_TUTORIAL_STEPS = [
    ("Step 1/5 — Welcome to Blind Bag Studio!", "Yo! I'm <b>Helper</b>, your official guide! First, open the <b>Cloud Bank Vault</b> app to register a free account, then log in right above with that exact Username & Password so your progress auto-saves."),
    ("Step 2/5 — Ripping Blind Bags & 3D Reveals", "Pick a Blind Bag from the dropdown and click <b>✂️ Rip 1x</b> or <b>🔥 Rip 5x</b>! Watch the 3D bag tear open to reveal <b>Common, Uncommon, Rare, Ultra Rare, Secret, or 1-of-1 Mythic</b> toys—plus <b>✨ Holo, ☢️ Glow, and 👑 24K Gold</b> finishes!"),
    ("Step 3/5 — Passive $/sec & Bulk Selling", "Every card on your Display Shelf earns <b>$/sec automatically</b>—even while you're offline (up to 10 mins)! Need fast cash for the next pack? Use <b>💸 Sell 1x</b>, <b>🧹 Sell All Commons</b>, or <b>♻️ Sell Extra Duplicates</b> for an instant <b>3x $/s</b> payout."),
    ("Step 4/5 — Unlocking World 2 & World 3 (150 Packs!)", "World 1 has 50 packs ($15 to $250M). Once you reach <b>$1B Cash (or Rebirth 3)</b>, travel to <b>🌌 World 2: Astral Dimension (1.5x $/s)</b>! At <b>$100T Cash (or Rebirth 6)</b>, unlock <b>👑 World 3: Omni-God Realm (2.5x $/s)</b>!"),
    ("Step 5/5 — Cloud Bank Multiplier & Collection Index", "Click <b>💰 Deposit All Game Coins -> Cloud Bank</b> to multiply your cash by your Bank Tier (up to <b>100x+</b>) and boost your rare card Luck! Don't forget to check your <b>📖 Collection Index (900 Cards)</b>—discoveries stay unlocked forever even if you sell the card!"),
]


def bb_render_tut(step_idx):
  idx = max(0, min(len(BB_TUTORIAL_STEPS) - 1, int(step_idx)))
  title, body = BB_TUTORIAL_STEPS[idx]
  avatar_block = get_helper_avatar_html("#facc15")
  html = f"""
  {HELPER_ANIM_CSS}
  <div style='display:flex;align-items:center;gap:14px;padding:16px;border-radius:14px;background:linear-gradient(135deg,#1e1b4b,#312e81);color:#f8fafc;border:1px solid #818cf8;overflow:hidden;'>
    {avatar_block}
    <div class='helper-text-anim'>
      <div style='font-size:12px;color:#facc15;font-weight:bold;letter-spacing:0.5px;'>🎓 TUTORIAL GUIDE • Helper</div>
      <div style='font-size:16px;font-weight:bold;margin:2px 0 6px;color:#ffffff;'>{title}</div>
      <div style='font-size:13.5px;line-height:1.45;color:#e2e8f0;'>{body}</div>
    </div>
  </div>
  """
  return idx, html


BB_JS_3D = """
const s = document.createElement('script');
s.src = 'https://cloudflare.com';
s.onload = () => {
  const host = document.querySelector('.gradio-container') || document.body;
  let box = document.getElementById('bb-3d');
  if (!box) { box = document.createElement('div'); box.id = 'bb-3d'; host.prepend(box); }
  box.innerHTML = '';
  box.style.cssText = 'position:relative;width:100%;height:300px;border-radius:14px;overflow:hidden;margin-bottom:10px;background:radial-gradient(#312e81,#0f172a);transition:background 0.5s;';
  const banner = document.createElement('div');
  banner.style.cssText = 'position:absolute;bottom:10px;left:50%;transform:translateX(-50%);background:rgba(0,0,0,0.7);color:#fef08a;padding:5px 16px;border-radius:20px;font-weight:bold;font-size:13px;';
  banner.innerText = '🎁 Log in & Rip a Blind Bag for 3D Reveal!';
  box.appendChild(banner);

  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(45, (box.clientWidth || 900) / 300, 0.1, 100);
  camera.position.set(0, 1.8, 8); camera.lookAt(0, 0.3, 0);
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setSize(box.clientWidth || 900, 300); box.appendChild(renderer.domElement);
  scene.add(new THREE.AmbientLight(0xffffff, 0.85));
  const dir = new THREE.DirectionalLight(0xffffff, 1.0); dir.position.set(5, 10, 7); scene.add(dir);

  const bag = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(2.3, 2.7, 0.6), new THREE.MeshLambertMaterial({ color: 0xec4899 }));
  const top = new THREE.Mesh(new THREE.BoxGeometry(2.35, 0.5, 0.65), new THREE.MeshLambertMaterial({ color: 0xfef08a }));
  top.position.y = 1.6; bag.add(body, top); scene.add(bag);

  const toy = new THREE.Group();
  const tBody = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.8, 1.2, 16), new THREE.MeshLambertMaterial({ color: 0xfbbf24 }));
  const tHead = new THREE.Mesh(new THREE.SphereGeometry(0.7, 20, 20), new THREE.MeshLambertMaterial({ color: 0xfbbf24 }));
  tHead.position.y = 1.0; toy.add(tBody, tHead); toy.visible = false; scene.add(toy);

  let seq = -1, phase = 'idle', t = 0, fin = 'Standard';
  function loop() {
    requestAnimationFrame(loop);
    const el = document.querySelector('#bb-bridge textarea');
    if (el && el.value) {
      try {
        const d = JSON.parse(el.value);
        if (d.bg) box.style.background = `radial-gradient(${d.bg}, #0f172a)`;
        if (d.seq !== seq) {
          seq = d.seq; phase = 'rip'; t = 0; fin = d.fin;
          body.material.color.setHex(d.bcol); tBody.material.color.setHex(d.tcol); tHead.material.color.setHex(d.tcol);
          bag.visible = true; top.position.set(0, 1.6, 0); top.rotation.z = 0; toy.visible = false;
          banner.innerText = '✂️ Ripping ' + d.series + '...';
        }
      } catch (e) {}
    }
    if (phase === 'idle') bag.rotation.y += 0.015;
    else if (phase === 'rip') {
t++; bag.rotation.z = Math.sin(t * 0.7) * 0.14;
if (t > 20) { top.position.x += 0.18; top.position.y += 0.12; top.rotation.z -= 0.15; }
if (t > 40) {
phase = 'show'; bag.visible = false; toy.visible = true;
const el = document.querySelector('#bb-bridge textarea');
if (el && el.value) banner.innerText = JSON.parse(el.value).label;
}
} else {
toy.rotation.y += 0.025;
if (fin.includes('Holo')) { const h = (Date.now() * 0.001) % 1; tBody.material.color.setHSL(h, 0.85, 0.6); tHead.material.color.setHSL(h, 0.85, 0.6); }
else if (fin.includes('24K')) { tBody.material.color.setHex(0xffd700); tHead.material.color.setHex(0xffd700); }
}
renderer.render(scene, camera);
}
loop();
};
"""
t++; bag.rotation.z = Math.sin(t * 0.7) * 0.14;
if (t > 20) { top.position.x += 0.18; top.position.y += 0.12; top.rotation.z -= 0.15; }
if (t > 40) {
phase = 'show'; bag.visible = false; toy.visible = true;
const el = document.querySelector('#bb-bridge textarea');
if (el && el.value) banner.innerText = JSON.parse(el.value).label;
}
} else {
toy.rotation.y += 0.025;
if (fin.includes('Holo')) { const h = (Date.now() * 0.001) % 1; tBody.material.color.setHSL(h, 0.85, 0.6); tHead.material.color.setHSL(h, 0.85, 0.6); }
else if (fin.includes('24K')) { tBody.material.color.setHex(0xffd700); tHead.material.color.setHex(0xffd700); }
}
renderer.render(scene, camera);
}
loop();
};
"""

---

### `blind-bag-studio` — `main.py` (Part 3 of 4: Core Game, World Travel, Ripping & Index)
*(Paste directly underneath Part 2)*

```python
def bb_get(url, default):
  try:
    r = requests.get(url, timeout=6).json()
    return r if isinstance(r, type(default)) else default
  except Exception:
    return default


def bb_feed(msg):
  try:
    f = bb_get(f"{BB_GAME_DB}/feed.json", []) + [msg]
    requests.put(f"{BB_GAME_DB}/feed.json", json=f[-20:], timeout=6)
  except Exception:
    pass


def bb_world_mult(s):
  return BB_WORLDS.get(s.get("world", W1), {"mult": 1.0})["mult"]


def bb_cps(s):
  base = sum(
      it.get("cps", 0) * it.get("qty", 1)
      for it in s.get("shelf", {}).values()
      if isinstance(it, dict)
  )
  return base * bb_world_mult(s)


def bb_tick(s):
  if not s.get("logged_in"):
    return s
  now = time.time()
  dt = min(600, max(0.0, now - s.get("tick", now)))
  s["tick"] = now
  s["coins"] = round(s.get("coins", 0) + bb_cps(s) * dt, 2)
  return s


def bb_init():
  return {
      "logged_in": False,
      "player": "",
      "pw": "",
      "coins": 25,
      "opened": 0,
      "luck": 0.2,
      "rebirths": 0,
      "bank_bal": 0,
      "world": W1,
      "seq": 0,
      "tick": time.time(),
      "shelf": {},
      "dex": [],
      "pull": "🔒 Log in with your Cloud Bank account above to play & auto-save!",
      "d3": '{"seq":0,"bg":"#312e81"}',
      "log": [],
  }


def bb_save(s):
  if s.get("logged_in") and s.get("player"):
    try:
      save_copy = {k: v for k, v in s.items() if k != "pw"}
      requests.put(
          f"{BB_GAME_DB}/saves/{s['player']}.json", json=save_copy, timeout=6
      )
      requests.patch(
          f"{BB_GAME_DB}/players/{s['player']}.json",
          json={"cps": round(bb_cps(s), 2), "rips": s["opened"]},
          timeout=6,
      )
    except Exception:
      pass


def bb_render(s, save=True):
  s = bb_tick(s)
  if save:
    bb_save(s)

  w_name = s.get("world", W1)
  w_bags = [k for k, v in BB_SERIES.items() if v[2] == w_name]
  if not w_bags:
    w_bags = [k for k, v in BB_SERIES.items() if v[2] == W1]

  pl = bb_get(f"{BB_GAME_DB}/players.json", {})
  fd = bb_get(f"{BB_GAME_DB}/feed.json", [])
  lb = sorted(
      [(v.get("cps", 0), k) for k, v in pl.items() if isinstance(v, dict)],
      reverse=True,
  )[:6]
  mp_txt = (
      "🏆 TOP $/SEC SHELVES:\n"
      + (
          "\n".join(
              [f"#{i} {k} — ⚡ +${fmt_num(c)}/s" for i, (c, k) in enumerate(lb, 1)]
          )
          or "No players yet"
      )
      + "\n\n🌍 LIVE PULLS & CHAT:\n"
      + "\n".join([str(x) for x in fd[-7:]])
  )

  if not s.get("logged_in"):
    my_txt = (
        "🔒 LOCKED — Log in with your Cloud Bank Username & Password above!\n"
        "(Register in the Cloud Bank Vault app first!)"
    )
    return (
        s,
        my_txt,
        mp_txt,
        s["d3"],
        gr.Dropdown(choices=w_bags, value=w_bags[0]),
        gr.Dropdown(choices=["None"], value="None"),
    )

  top = sorted(
      [v for v in s["shelf"].values() if isinstance(v, dict)],
      key=lambda x: x.get("cps", 0),
      reverse=True,
  )[:8]
  w_mult = bb_world_mult(s)
  shelf_txt = (
      "\n".join([
          f" • {i['icon']} {i['name']} [{i['rarity']}] ({i['fin']}) x{i['qty']} — +${fmt_num(i['cps']*i['qty']*w_mult)}/s"
          for i in top
      ])
      or " (Shelf empty — rip a bag!)"
  )
  my_txt = (
      f"👤 {s['player']} (🔄 R{s.get('rebirths', 0)}) | 📍 {w_name.split(' (')[0]}\n"
      f"💰 Game: ${fmt_num(s['coins'])} | 🏦 Bank: ${fmt_num(s.get('bank_bal', 0))} | ⚡ +${fmt_num(bb_cps(s))}/s ({w_mult}x) | 🍀 {s['luck']}x\n"
      f"=================================================\n{s['pull']}\n=================================================\n"
      f"🗄️ DISPLAY SHELF:\n{shelf_txt}\n-------------------------------------------------\n"
      + "\n".join(s["log"][-3:])
  )
  gifts = [
      f"{k} (x{v['qty']})"
      for k, v in s["shelf"].items()
      if isinstance(v, dict) and v.get("qty", 0) > 0
  ] or ["None"]
  return (
      s,
      my_txt,
      mp_txt,
      s["d3"],
      gr.Dropdown(choices=w_bags, value=w_bags[0]),
      gr.Dropdown(choices=gifts, value=gifts[0]),
  )


def bb_travel(s, target_world):
  if not s.get("logged_in"):
    return bb_render(s, False)
  s = bb_tick(s)
  bk = bb_get(f"{BB_DB_URL}/accounts/{s['player']}.json", {})
  if isinstance(bk, dict):
    s["bank_bal"] = bk.get("balance", s.get("bank_bal", 0))
    if isinstance(bk.get("perks"), dict):
      s["rebirths"] = bk["perks"].get("rebirths", s.get("rebirths", 0))
      s["luck"] = bk["perks"].get("luck", s.get("luck", 0.2))

  w_info = BB_WORLDS[target_world]
  max_cash = max(s.get("coins", 0), s.get("bank_bal", 0))
  if s.get("rebirths", 0) < w_info["req_reb"] and max_cash < w_info["req_cash"]:
    s["pull"] = (
        f"🔒 LOCKED! {target_world} requires ${fmt_num(w_info['req_cash'])} cash OR Rebirth {w_info['req_reb']}!"
    )
    return bb_render(s)

  s["world"] = target_world
  d3 = json.loads(s.get("d3", '{"seq":0}'))
  d3["bg"] = w_info["bg"]
  s["d3"] = json.dumps(d3)
  s["pull"] = (
      f"🚀 Traveled to {target_world}! 50 new packs unlocked & {w_info['mult']}x $/s active!"
  )
  s["log"].append(f"🚀 Entered {target_world.split(' (')[0]}")
  return bb_render(s)


def bb_login(u, pw):
  name, p = (u or "").strip(), (pw or "").strip()
  w1_first = [k for k, v in BB_SERIES.items() if v[2] == W1][0]
  if not name or not p:
    s = bb_init()
    return (
        s,
        "❌ Enter both your Cloud Bank Username and Password!",
        bb_render(s, False)[2],
        s["d3"],
        gr.Dropdown(choices=[w1_first], value=w1_first),
        gr.Dropdown(choices=["None"], value="None"),
    )

  bk = bb_get(f"{BB_DB_URL}/accounts/{name}.json", {})
  if not bk or str(bk.get("password", "")) != p:
    s = bb_init()
    return (
        s,
        "❌ Invalid Cloud Bank Username or Password!",
        bb_render(s, False)[2],
        s["d3"],
        gr.Dropdown(choices=[w1_first], value=w1_first),
        gr.Dropdown(choices=["None"], value="None"),
    )

  sv = bb_get(f"{BB_GAME_DB}/saves/{name}.json", {})
  s = sv if isinstance(sv, dict) and sv.get("player") == name else bb_init()
  s["logged_in"] = True
  s["player"] = name
  s["pw"] = p
  s["bank_bal"] = bk.get("balance", 0)
  s.setdefault("shelf", {})
  s.setdefault("dex", [])
  s.setdefault("log", [])
  s.setdefault("tick", time.time())
  if s.get("world") not in BB_WORLDS:
    s["world"] = W1
  if "perks" in bk and isinstance(bk["perks"], dict):
    s["luck"] = bk["perks"].get("luck", 0.2)
    s["rebirths"] = bk["perks"].get("rebirths", 0)
  s["log"].append(
      f"☁️ Loaded {name} (Rebirth {s['rebirths']} | {s['luck']}x Luck)!"
  )
  bb_feed(f"🌍 {name} logged into Blind Bag Studio!")
  return bb_render(s)


def bb_rip(s, b_name, n=1):
  if not s.get("logged_in") or b_name not in BB_SERIES:
    return bb_render(s, False)
  s = bb_tick(s)
  cost, bcol, req_world, pool = BB_SERIES[b_name]
  if s["coins"] < cost * n:
    s["pull"] = f"❌ Need ${fmt_num(cost * n)}!"
    return bb_render(s)
  s["coins"] -= cost * n
  s["opened"] += n
  lines, best = [], None

  luck_factor = 1.0 + max(0.0, (s["luck"] - 1.0) * 0.22)
  rarity_scale = {
      "Common": 2.2,
      "Uncommon": 1.4,
      "Rare": 0.65,
      "Ultra Rare": 0.30,
      "Secret": 0.14,
      "1-of-1 Mythic": 0.05,
  }

  for _ in range(n):
    w = [
        BB_WEIGHTS[x[1]]
        * rarity_scale[x[1]]
        * (luck_factor if x[1] not in ("Common", "Uncommon") else 1.0)
        for x in pool
    ]
    pk = random.choices(pool, weights=w, k=1)[0]
    fn = random.choices(
        BB_FINISHES, weights=[f[2] for f in BB_FINISHES], k=1
    )[0]
    cps = round((cost / 25.0) * pk[2] * fn[1], 2)
    key = f"{pk[0]}|{fn[0]}"
    if key not in s["shelf"]:
      s["shelf"][key] = {
          "name": pk[0],
          "rarity": pk[1],
          "icon": pk[3],
          "fin": fn[0],
          "cps": cps,
          "qty": 1,
      }
    else:
      s["shelf"][key]["qty"] += 1
    if not best or cps > best[0]:
      best = (cps, pk, fn[0])
    lines.append(f"• {pk[3]} {pk[0]} [{pk[1]}] ({fn[0]}) -> +${fmt_num(cps)}/s")
    if pk[1] in ("Ultra Rare", "Secret", "1-of-1 Mythic") or "24K" in fn[0]:
      bb_feed(
          f"🚨 {s['player']} pulled {pk[3]} {pk[0]} [{pk[1]}] ({fn[0]}) (+${fmt_num(cps)}/s)!"
      )
  s["pull"] = "🎊 UNBOXED:\n" + "\n".join(lines)
  s["seq"] = s.get("seq", 0) + 1
  bg_hex = BB_WORLDS.get(s.get("world", W1), {"bg": "#312e81"})["bg"]
  s["d3"] = json.dumps({
      "seq": s["seq"],
      "bg": bg_hex,
      "series": b_name,
      "bcol": bcol,
      "tcol": best[1][4],
      "fin": best[2],
      "label": f"{best[1][3]} {best[1][0]} • +${fmt_num(best[0])}/s",
  })
  return bb_render(s)


def bb_sync_dex(s):
  dex = set(s.get("dex", []))
  for k, v in s.get("shelf", {}).items():
    if isinstance(v, dict) and v.get("name"):
      dex.add(v["name"])
    elif "|" in k:
      dex.add(k.split("|")[0])
  s["dex"] = sorted(dex)
  return s


def bb_build_dex_text(s, filter_mode="🌍 World 1"):
  if not s.get("logged_in"):
    return "🔒 Log in above to view your 900-card Collection Index!"
  s = bb_sync_dex(s)
  owned = set(s.get("dex", []))
  total_all = sum(len(v[3]) for v in BB_SERIES.values())

  w_stats = []
  for w_label in [W1, W2, W3]:
    w_cards = [c[0] for v in BB_SERIES.values() if v[2] == w_label for c in v[3]]
    w_hits = sum(1 for c in w_cards if c in owned)
    pct = int((w_hits / len(w_cards)) * 100) if w_cards else 0
    w_stats.append(f"{w_label.split(':')[0]}: {w_hits}/{len(w_cards)} ({pct}%)")

  header = [
      f"📖 TOTAL INDEX: {len(owned)} / {total_all} ({int((len(owned)/total_all)*100)}%) | "
      + " | ".join(w_stats),
      "--------------------------------------------------------------------------------",
  ]

  target_worlds = [W1, W2, W3]
  if filter_mode == "🌍 World 1":
    target_worlds = [W1]
elif filter_mode == "🌌 World 2":
target_worlds = [W2]
elif filter_mode == "👑 World 3":
target_worlds = [W3]
body = []
for w_label in target_worlds:
if filter_mode == "✅ Discovered Only":
body.append(f"=== {w_label.split(' (')[0]} ===")
for bag_name, (_, _, b_world, pool) in BB_SERIES.items():
if b_world != w_label:
continue
bag_hits = sum(1 for c in pool if c[0] in owned)
if filter_mode == "✅ Discovered Only" and bag_hits == 0:
continue
if bag_hits == 0:
body.append(f"  🔒 {bag_name.split(' ($')[0]} [0/6]: (Undiscovered)")
else:
found = [f"{c[3]} {c[0].split(' #')[0]}" for c in pool if c[0] in owned]
missing = 6 - bag_hits
tail = f" + {missing} 🔒" if missing > 0 else " 🌟 COMPLETE!"
body.append(
f"  ✅ {bag_name.split(' ($')[0]} [{bag_hits}/6]: {', '.join(found)}{tail}"
)
if len(body) <= 3 and filter_mode == "✅ Discovered Only" and len(owned) == 0:
body.append("  (No cards discovered yet — rip a Blind Bag!)")
return "\n".join(header + body)

---

### `blind-bag-studio` — `main.py` (Part 4 of 4: Selling, Gifting, Gradio UI & Railway Launch)
*(Paste directly underneath Part 3, then click **Commit changes** on GitHub)*

```python
def bb_sell(s, choice, mode=1):
  if not s.get("logged_in"):
    return bb_render(s, False)
  s = bb_sync_dex(bb_tick(s))
  if not choice or " (" not in choice or choice.startswith("None"):
    s["log"].append("❌ Select a card from your shelf to sell!")
    return bb_render(s)

  key = choice.split(" (x")[0]
  if key not in s["shelf"] or s["shelf"][key].get("qty", 0) <= 0:
    s["log"].append("❌ You don't own that card!")
    return bb_render(s)

  card = s["shelf"][key]
  owned = int(card.get("qty", 1))
  sell_qty = owned if mode == "all" else 1
  unit_val = max(1, int(round(card.get("cps", 0) * 3)))
  total_earned = unit_val * sell_qty

  s["coins"] = round(s.get("coins", 0) + total_earned, 2)
  s["shelf"][key]["qty"] -= sell_qty
  if s["shelf"][key]["qty"] <= 0:
    del s["shelf"][key]

  s["pull"] = (
      f"💸 SOLD {sell_qty}x {card['icon']} {card['name']} [{card['rarity']}] ({card['fin']}) for +${fmt_num(total_earned)}!"
  )
  s["log"].append(f"💸 Sold {sell_qty}x {card['name']} (+${fmt_num(total_earned)})")
  return bb_render(s)


def bb_sell_bulk(s, filter_type):
  if not s.get("logged_in"):
    return bb_render(s, False)
  s = bb_sync_dex(bb_tick(s))
  total_sold, total_earned = 0, 0

  for key in list(s["shelf"].keys()):
    card = s["shelf"][key]
    if not isinstance(card, dict):
      continue
    qty = int(card.get("qty", 0))
    unit_val = max(1, int(round(card.get("cps", 0) * 3)))

    if filter_type == "commons" and card.get("rarity") == "Common" and qty > 0:
      total_sold += qty
      total_earned += unit_val * qty
      del s["shelf"][key]
    elif filter_type == "dupes" and qty > 1:
      extra = qty - 1
      total_sold += extra
      total_earned += unit_val * extra
      s["shelf"][key]["qty"] = 1

  if total_sold == 0:
    msg = (
        "No Common cards to sell!"
        if filter_type == "commons"
        else "No extra duplicates to sell!"
    )
    s["log"].append(f"ℹ️ {msg}")
    return bb_render(s)

  s["coins"] = round(s.get("coins", 0) + total_earned, 2)
  label = (
      "Common cards"
      if filter_type == "commons"
      else "extra duplicates (kept 1 of each)"
  )
  s["pull"] = f"🧹 BULK SOLD {total_sold}x {label} for +${fmt_num(total_earned)}!"
  s["log"].append(f"🧹 Bulk sold {total_sold}x {label} (+${fmt_num(total_earned)})")
  return bb_render(s)


def bb_gift(s, friend, choice):
  if not s.get("logged_in"):
    return bb_render(s, False)
  s = bb_sync_dex(s)
  fr = (friend or "").strip()
  if not fr or fr == s["player"] or " (" not in (choice or ""):
    return bb_render(s)
  key = choice.split(" (x")[0]
  f_sv = bb_get(f"{BB_GAME_DB}/saves/{fr}.json", {})
  if key not in s["shelf"] or not f_sv:
    s["log"].append("❌ Invalid friend or card!")
    return bb_render(s)
  card = dict(s["shelf"][key])
  s["shelf"][key]["qty"] -= 1
  if s["shelf"][key]["qty"] <= 0:
    del s["shelf"][key]
  fs = f_sv.setdefault("shelf", {})
  fs[key] = {**card, "qty": fs.get(key, {}).get("qty", 0) + 1}
  f_dex = set(f_sv.get("dex", []))
  f_dex.add(card["name"])
  f_sv["dex"] = sorted(f_dex)
  requests.put(f"{BB_GAME_DB}/saves/{fr}.json", json=f_sv, timeout=6)
  bb_feed(f"💝 {s['player']} gifted {card['icon']} {card['name']} to {fr}!")
  return bb_render(s)


def bb_chat(s, m):
  if s.get("logged_in") and (m or "").strip():
    bb_feed(f"💬 {s['player']}: {m.strip()}")
  return bb_render(s)


def bb_deposit(s):
  if not s.get("logged_in"):
    return s, bb_render(s, False)[1], "🔒 Log in first!"
  s = bb_sync_dex(bb_tick(s))
  u, c = s["player"], int(s["coins"])
  accs = bb_get(f"{BB_DB_URL}/accounts.json", {})
  if u not in accs or c <= 0 or s["opened"] < 1:
    return s, bb_render(s, False)[1], "❌ Rip >=1 bag and have >$0 coins to deposit!"
  pk = accs[u].get("perks", {"pay_mult": 0.5, "cap": 10000})
  mult, cap, bal = (
      pk.get("pay_mult", 0.5),
      pk.get("cap", 10000),
      accs[u].get("balance", 0),
  )
  if bal >= cap:
    return (
        s,
        bb_render(s, False)[1],
        f"🚨 BANK WALLET FULL (${fmt_num(bal)}/${fmt_num(cap)})! Upgrade or Rebirth in Bank!",
    )
  dep = min(cap - bal, int(c * mult))
  s["coins"] = max(0, s["coins"] - max(1, int(dep / mult)))
  accs[u]["balance"] = bal + dep
  s["bank_bal"] = accs[u]["balance"]
  accs[u].setdefault("notifications", []).append(
      f"🎁 Blind Bag Payout: +${fmt_num(dep)} ({mult}x Tier)"
  )
  requests.put(f"{BB_DB_URL}/accounts.json", json=accs, timeout=6)
  return (
      s,
      bb_render(s)[1],
      f"✅ Deposited +${fmt_num(dep)} ({mult}x)! Bank: ${fmt_num(accs[u]['balance'])}/${fmt_num(cap)}",
  )


def bb_render_full(s, dex_filter="🌍 World 1", save=True):
  s = bb_sync_dex(s)
  s, my_t, mp_t, d3_t, b_up, g_up = bb_render(s, save)
  total_cards = sum(len(v[3]) for v in BB_SERIES.values())
  if s.get("logged_in") and " | 🍀" in my_t:
    my_t = my_t.replace(
        " | 🍀", f" | 📖 Index: {len(s.get('dex', []))}/{total_cards} | 🍀", 1
    )
  sell_choices = [
      f"{k} (x{v['qty']} | ${fmt_num(max(1, int(round(v.get('cps', 0) * 3))))} ea)"
      for k, v in s.get("shelf", {}).items()
      if isinstance(v, dict) and v.get("qty", 0) > 0
  ] or ["None"]
  dex_txt = bb_build_dex_text(s, dex_filter)
  return (
      s,
      my_t,
      mp_t,
      d3_t,
      b_up,
      g_up,
      gr.Dropdown(choices=sell_choices, value=sell_choices[0]),
      dex_txt,
  )


bb_s0 = bb_init()
w1_bags0 = [k for k, v in BB_SERIES.items() if v[2] == W1]
_, bb_my0, bb_mp0, bb_d30, _, _, _, bb_dex0 = bb_render_full(
    bb_s0, "🌍 World 1", False
)

with gr.Blocks(
    title="Blind Bag Studio", theme=gr.themes.Soft(primary_hue="purple")
) as bb_app:
  st = gr.State(bb_s0)
  d3_box = gr.Textbox(value=bb_d30, elem_id="bb-bridge", visible=False)
  gr.Markdown(
      "# 🎁 Blind Bag Studio — 3 Worlds (150 Packs), Compact Index & $/sec Tycoon"
  )

  tut_step = gr.State(0)
  with gr.Accordion("🎓 How to Play — Tutorial with Helper", open=True):
    tut_html = gr.HTML(value=bb_render_tut(0)[1])
    with gr.Row():
      tut_prev = gr.Button("⬅️ Previous Tip")
      tut_next = gr.Button("Next Tip ➡️", variant="primary")
  tut_prev.click(
      lambda i: bb_render_tut(i - 1), [tut_step], [tut_step, tut_html]
  )
  tut_next.click(
      lambda i: bb_render_tut(i + 1), [tut_step], [tut_step, tut_html]
  )

  with gr.Row():
    u_in = gr.Textbox(
        label="Cloud Bank Username", placeholder="Enter username"
    )
    p_in = gr.Textbox(
        label="Cloud Bank Password", type="password", placeholder="••••••••"
    )
    j_btn = gr.Button("🔓 Log In & Load Save", variant="primary")
    r_btn = gr.Button("💾 Save & Refresh")
  with gr.Row():
    w_dd = gr.Dropdown(
        list(BB_WORLDS.keys()),
        value=W1,
        label="Select World (50 Unique Packs per World)",
    )
    w_btn = gr.Button("🚀 Travel to World", variant="primary")
  with gr.Row():
    my_b = gr.Textbox(
        value=bb_my0, lines=13, interactive=False, label="Your $/sec Shelf"
    )
    mp_b = gr.Textbox(
        value=bb_mp0,
        lines=13,
        interactive=False,
        label="Live Leaderboard & Pulls",
    )
  with gr.Row():
    b_dd = gr.Dropdown(
        w1_bags0,
        value=w1_bags0[0],
        label="Current World's Blind Bags (50 Packs)",
    )
    o1 = gr.Button("✂️ Rip 1x", variant="primary")
    o5 = gr.Button("🔥 Rip 5x", variant="primary")
  with gr.Row():
    sell_dd = gr.Dropdown(
        choices=["None"],
        value="None",
        label="Select Card to Sell (3x $/s Value)",
    )
    sell1_btn = gr.Button("💸 Sell 1x", variant="secondary")
    sell_all_btn = gr.Button("🔥 Sell Selected All", variant="stop")
    sell_com_btn = gr.Button("🧹 Sell All Commons", variant="secondary")
    sell_dup_btn = gr.Button("♻️ Sell Extra Duplicates", variant="secondary")
  with gr.Accordion(
      "📖 Collection Index (900 Cards Across 150 Packs)", open=False
  ):
    dex_radio = gr.Radio(
        ["🌍 World 1", "🌌 World 2", "👑 World 3", "✅ Discovered Only"],
        value="🌍 World 1",
        label="Filter Index View",
    )
    dex_box = gr.Textbox(
        value=bb_dex0,
        lines=14,
        interactive=False,
        label="Permanent Discovery Checklist",
    )
  with gr.Row():
    ch_in = gr.Textbox(label="Server Chat")
    ch_btn = gr.Button("💬 Send")
    gf_u = gr.Textbox(label="Gift to Friend")
    gf_dd = gr.Dropdown(choices=["None"], value="None", label="Card to Gift")
    gf_btn = gr.Button("🎁 Gift")
  with gr.Row():
    dp_btn = gr.Button(
        "💰 Deposit All Game Coins -> Cloud Bank", variant="primary"
    )
    dp_out = gr.Textbox(interactive=False, label="Bank Deposit Status")

  gr.Timer(2).tick(
      lambda s, df: (bb_tick(s), bb_render_full(s, df, False)[1]),
      [st, dex_radio],
      [st, my_b],
  )
  gr.Timer(15).tick(lambda s: (bb_save(s), s)[1], [st], [st])
  outs = [st, my_b, mp_b, d3_box, b_dd, gf_dd, sell_dd, dex_box]
  j_btn.click(
      lambda u, p, df: bb_render_full(bb_login(u, p)[0], df, True),
      [u_in, p_in, dex_radio],
      outs,
  )
  r_btn.click(bb_render_full, [st, dex_radio], outs)
  dex_radio.change(
      lambda s, df: bb_build_dex_text(s, df), [st, dex_radio], [dex_box]
  )
  w_btn.click(
      lambda s, w, df: bb_render_full(bb_travel(s, w)[0], df, True),
      [st, w_dd, dex_radio],
      outs,
  )
  o1.click(
      lambda s, b, df: bb_render_full(bb_rip(s, b, 1)[0], df, True),
      [st, b_dd, dex_radio],
      outs,
  )
  o5.click(
      lambda s, b, df: bb_render_full(bb_rip(s, b, 5)[0], df, True),
      [st, b_dd, dex_radio],
      outs,
  )
  sell1_btn.click(
      lambda s, c, df: bb_render_full(bb_sell(s, c, 1)[0], df, True),
      [st, sell_dd, dex_radio],
      outs,
  )
  sell_all_btn.click(
      lambda s, c, df: bb_render_full(bb_sell(s, c, "all")[0], df, True),
[st, sell_dd, dex_radio],
outs,
)
sell_com_btn.click(
lambda s, df: bb_render_full(bb_sell_bulk(s, "commons")[0], df, True),
[st, dex_radio],
outs,
)
sell_dup_btn.click(
lambda s, df: bb_render_full(bb_sell_bulk(s, "dupes")[0], df, True),
[st, dex_radio],
outs,
)
ch_btn.click(
lambda s, m, df: bb_render_full(bb_chat(s, m)[0], df, True),
[st, ch_in, dex_radio],
outs,
)
gf_btn.click(
lambda s, f, c, df: bb_render_full(bb_gift(s, f, c)[0], df, True),
[st, gf_u, gf_dd, dex_radio],
outs,
)
dp_btn.click(bb_deposit, [st], [st, my_b, dp_out])
bb_app.load(None, None, None, js=BB_JS_3D)
bb_app.launch(
server_name="0.0.0.0",
server_port=int(os.environ.get("PORT", 8080)),
ssr_mode=False,
)

