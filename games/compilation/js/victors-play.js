/* Ultimate Victors play + credits (dog caption locked). */
(function () {
  const CAPTION = "Viber Coder: Ryan Fisher";

  const tables = [
    { id: "btm.jolly_joker", name: "Jolly Joker", game: "Behind the Mask", year: 1993 },
    { id: "btm.blackbeard", name: "Blackbeard and Ironmen", game: "Behind the Mask", year: 1993 },
    { id: "btm.wizard", name: "Wizard", game: "Behind the Mask", year: 1993 },
    { id: "sp2.space_sister", name: "Space Sister", game: "Super Pinball II", year: 1995 },
    { id: "sp2.spy_eyes", name: "The Spy Eyes", game: "Super Pinball II", year: 1995 },
    { id: "sp2.show_time", name: "Show Time", game: "Super Pinball II", year: 1995 },
    { id: "lg.glad", name: "Gladiators", game: "Last Gladiators", year: 1995 },
    { id: "lg.rose", name: "Knight of the Roses", game: "Last Gladiators", year: 1995 },
    { id: "lg.drago", name: "Dragon Showdown", game: "Last Gladiators", year: 1995 },
    { id: "lg.war", name: "Warlock", game: "Last Gladiators", year: 1995 },
    { id: "lg.victors", name: "Victors", game: "Last Gladiators", year: 1995, alt: "lg.ultimate_victors" },
    { id: "necro.arkham", name: "Arkham", game: "Necronomicon", year: 1996 },
    { id: "necro.bloody", name: "Cult of the Bloody Tongue", game: "Necronomicon", year: 1996 },
    { id: "necro.dreamlands", name: "Dreamlands", game: "Necronomicon", year: 1996 }
  ];

  const TABLE_AUDIO = {
    "btm.jolly_joker": "assets/audio/btm_table_jj.ogg",
    "btm.blackbeard": "assets/audio/btm_table_bb.ogg",
    "btm.wizard": "assets/audio/btm_table_wz.ogg",
    "sp2.space_sister": "assets/audio/sp2_table_ss.ogg",
    "sp2.spy_eyes": "assets/audio/sp2_table_se.ogg",
    "sp2.show_time": "assets/audio/sp2_table_st.ogg",
    "lg.glad": "assets/audio/lg_table_glad.ogg",
    "lg.rose": "assets/audio/lg_table_rose.ogg",
    "lg.drago": "assets/audio/lg_table_drago.ogg",
    "lg.war": "assets/audio/lg_table_war.ogg",
    "lg.victors": "assets/audio/credits_lg.ogg",
    "lg.ultimate_victors": "assets/audio/credits_lg.ogg",
    "necro.arkham": "assets/audio/necro_arkham.ogg",
    "necro.bloody": "assets/audio/necro_bloody.ogg",
    "necro.dreamlands": "assets/audio/necro_dreamlands.ogg"
  };

  const TABLE_FMV = {
    "necro.arkham": "assets/fmv/necro_realms_1.webm",
    "necro.bloody": "assets/fmv/necro_realms_2.webm",
    "necro.dreamlands": "assets/fmv/necro_outro.webm",
    "lg.war": "assets/fmv/lg_opening.webm"
  };

  const CREDITS_AUDIO = [
    "assets/audio/credits_btm.ogg",
    "assets/audio/credits_sp2.ogg",
    "assets/audio/credits_lg.ogg",
    "assets/audio/credits_necro.ogg"
  ];

  const UC_CHAIN = [
    { audio: "assets/audio/btm_table_jj.ogg" },
    { audio: "assets/audio/btm_table_bb.ogg" },
    { audio: "assets/audio/btm_table_wz.ogg" },
    { fmv: "assets/fmv/btm_ending.webm" },
    { audio: "assets/audio/sp2_table_ss.ogg" },
    { audio: "assets/audio/sp2_table_se.ogg" },
    { audio: "assets/audio/sp2_table_st.ogg" },
    { fmv: "assets/fmv/sp2_ending.webm" },
    { audio: "assets/audio/lg_table_glad.ogg" },
    { audio: "assets/audio/lg_table_rose.ogg" },
    { audio: "assets/audio/lg_table_drago.ogg" },
    { audio: "assets/audio/lg_table_war.ogg" },
    { fmv: "assets/fmv/lg_opening.webm" },
    { audio: "assets/audio/necro_arkham.ogg", fmv: "assets/fmv/necro_realms_1.webm" },
    { audio: "assets/audio/necro_bloody.ogg", fmv: "assets/fmv/necro_realms_2.webm" },
    { audio: "assets/audio/necro_dreamlands.ogg", fmv: "assets/fmv/necro_outro.webm" }
  ];

  const DARK_KNOWLEDGE = "assets/audio/necro_clip_dark_knowledge.ogg";

  const OPT_KEY = "kaze.compilation.options.v1";
  function loadOptions() {
    try {
      return JSON.parse(localStorage.getItem(OPT_KEY) || "{}");
    } catch (_) {
      return {};
    }
  }
  function saveOptions(o) {
    localStorage.setItem(OPT_KEY, JSON.stringify(o));
  }

  let selected = 10;
  let uvUnlocked = false;
  let harness = null;
  let raf = 0;
  let creditsIdx = 0;
  let ucIdx = 0;
  let ucPlaying = false;

  function $(sel) { return document.querySelector(sel); }

  function bedEl() { return $("#bgm-audio"); }
  function clipEl() { return $("#clip-audio"); }
  function fmvEl() { return $("#fmv-video"); }

  function stopFmv() {
    const v = fmvEl();
    if (!v) return;
    v.pause();
    v.removeAttribute("src");
    v.load();
    $("#fmv-stage").classList.remove("on");
  }

  function stopBeds() {
    const a = bedEl();
    if (a) {
      a.pause();
      a.removeAttribute("src");
    }
    stopFmv();
    ucPlaying = false;
  }

  function playAudio(el, src, loop) {
    if (!el || !src) return Promise.resolve(false);
    el.loop = !!loop;
    el.src = src;
    return el.play().then(() => true).catch(() => false);
  }

  function playFmv(src) {
    const v = fmvEl();
    if (!v || !src) return Promise.resolve(false);
    $("#fmv-stage").classList.add("on");
    const reveal = () => $("#fmv-stage").scrollIntoView({ behavior: "smooth", block: "center" });
    v.src = src;
    v.addEventListener("loadedmetadata", reveal, { once: true });
    requestAnimationFrame(reveal);
    return v.play().then(() => true).catch(() => {
      stopFmv();
      return false;
    });
  }

  function playTableBed(id) {
    stopFmv();
    const src = TABLE_AUDIO[id];
    playAudio(bedEl(), src, true);
  }

  function renderList() {
    const ul = $("#table-list");
    ul.innerHTML = "";
    tables.forEach((t, i) => {
      const li = document.createElement("li");
      let label = t.name;
      if (t.id === "lg.victors" && uvUnlocked) label = "Ultimate Victors";
      li.innerHTML = `<span>${label}</span><span class="meta">${t.game}</span>`;
      if (i === selected) li.classList.add("active");
      li.addEventListener("click", () => {
        selected = i;
        renderList();
        playTableBed(t.id === "lg.victors" && uvUnlocked ? "lg.ultimate_victors" : t.id);
      });
      ul.appendChild(li);
    });
  }

  function applyPortraitClass(on) {
    document.documentElement.classList.toggle("portrait-res", !!on);
    document.body.classList.toggle("portrait-res", !!on);
  }

  function playCreditsTrack() {
    const src = CREDITS_AUDIO[creditsIdx % CREDITS_AUDIO.length];
    playAudio(bedEl(), src, false);
  }

  function showCredits() {
    stopBeds();
    $("#menu-panel").style.display = "none";
    $("#play-panel").style.display = "none";
    const c = $("#credits-stage");
    c.classList.add("on");
    $("#credits-caption").textContent = CAPTION;
    creditsIdx = 0;
    playCreditsTrack();
  }

  function showMenu() {
    stopBeds();
    $("#credits-stage").classList.remove("on");
    $("#play-panel").style.display = "none";
    $("#menu-panel").style.display = "block";
    playTableBed(tables[selected].id);
  }

  async function startVictors() {
    stopBeds();
    $("#menu-panel").style.display = "none";
    $("#credits-stage").classList.remove("on");
    $("#play-panel").style.display = "block";
    $("#hud-score").textContent = "SCORE 0";
    $("#hud-title").textContent = uvUnlocked ? "ULTIMATE VICTORS" : "VICTORS";
    playTableBed(uvUnlocked ? "lg.ultimate_victors" : "lg.victors");

    if (!harness) harness = await LgPhysicsHarness.createHarness();
    const world = harness.world;
    world.ball.x = 0x2000;
    world.ball.y = 0x2000;
    world.ball.vel_x = 0x40;
    world.ball.vel_y = 0;

    const canvas = $("#play-canvas");
    const ctx = canvas.getContext("2d");
    const W = canvas.width, H = canvas.height;

    function draw() {
      harness.tick(0, 0);
      ctx.fillStyle = "#0c141c";
      ctx.fillRect(0, 0, W, H);
      /* Playfield frame */
      ctx.strokeStyle = "#3ad0c8";
      ctx.strokeRect(8, 8, W - 16, H - 16);
      /* Flippers — shell pivots mapped into canvas */
      const sx = (x) => ((x - 0x0800) / 0x3000) * W;
      const sy = (y) => ((y - 0x1000) / 0x7000) * H;
      ctx.fillStyle = "#f0b43a";
      ctx.fillRect(sx(world.flip_lx) - 18, sy(world.flip_ly), 36, 8);
      ctx.fillRect(sx(world.flip_rx) - 18, sy(world.flip_ry), 36, 8);
      /* Ball */
      ctx.beginPath();
      ctx.arc(sx(world.ball.x), sy(world.ball.y), 5, 0, Math.PI * 2);
      ctx.fillStyle = "#e8eef6";
      ctx.fill();
      raf = requestAnimationFrame(draw);
    }
    cancelAnimationFrame(raf);
    draw();
  }

  async function playSelectedMedia() {
    const t = tables[selected];
    const id = t.id === "lg.victors" && uvUnlocked ? "lg.ultimate_victors" : t.id;
    playTableBed(id);
    if (TABLE_FMV[t.id]) await playFmv(TABLE_FMV[t.id]);
  }

  async function playUcStep() {
    if (!ucPlaying) return;
    if (ucIdx >= UC_CHAIN.length) {
      ucPlaying = false;
      uvUnlocked = true;
      selected = tables.findIndex((t) => t.id === "lg.victors");
      renderList();
      startVictors();
      return;
    }
    const step = UC_CHAIN[ucIdx++];
    if (step.audio) playAudio(bedEl(), step.audio, true);
    if (step.fmv) {
      const ok = await playFmv(step.fmv);
      if (!ok) playUcStep();
    } else {
      /* Table beds loop; advance UC after a short preview window. */
      setTimeout(playUcStep, 8000);
    }
  }

  function startUltimateConquest() {
    stopBeds();
    ucPlaying = true;
    ucIdx = 0;
    $("#unlock-note").textContent = "Ultimate Conquest playlist preview";
    playUcStep();
  }

  function unlockWithClip() {
    uvUnlocked = true;
    renderList();
    const clip = $("#unlock-note");
    clip.textContent = "It's Dark Knowledge, beware. — Ultimate Victors unlocked";
    playAudio(clipEl(), DARK_KNOWLEDGE, false);
  }

  function wireKonami() {
    const seq = ["ArrowUp","ArrowUp","ArrowDown","ArrowDown","ArrowLeft","ArrowRight","ArrowLeft","ArrowRight","KeyB","KeyA","Enter"];
    let i = 0;
    window.addEventListener("keydown", (e) => {
      if (e.code === seq[i]) {
        i++;
        if (i === seq.length) {
          i = 0;
          unlockWithClip();
        }
      } else {
        i = e.code === seq[0] ? 1 : 0;
      }
      if (e.code === "ArrowRight" && tables[selected].id === "lg.victors") {
        uvUnlocked = true;
        renderList();
      }
      if (e.code === "Digit4") {
        const o = loadOptions();
        o.portrait_resolution = !o.portrait_resolution;
        saveOptions(o);
        applyPortraitClass(o.portrait_resolution);
      }
      if (e.code === "Escape") stopFmv();
    });
  }

  document.addEventListener("DOMContentLoaded", async () => {
    const o = loadOptions();
    if (o.physics_pack_global == null) o.physics_pack_global = "lg-97";
    if (o.portrait_resolution == null) o.portrait_resolution = false;
    saveOptions(o);
    applyPortraitClass(o.portrait_resolution);

    renderList();
    wireKonami();
    $("#btn-play").addEventListener("click", startVictors);
    $("#btn-credits").addEventListener("click", showCredits);
    $("#btn-media").addEventListener("click", playSelectedMedia);
    $("#btn-uc").addEventListener("click", startUltimateConquest);
    $("#btn-menu").addEventListener("click", () => {
      cancelAnimationFrame(raf);
      showMenu();
    });
    $("#btn-credits-back").addEventListener("click", showMenu);
    $("#btn-fmv-skip").addEventListener("click", () => {
      stopFmv();
      if (ucPlaying) playUcStep();
    });

    const bed = bedEl();
    bed.addEventListener("ended", () => {
      if ($("#credits-stage").classList.contains("on")) {
        creditsIdx = (creditsIdx + 1) % CREDITS_AUDIO.length;
        playCreditsTrack();
      }
    });
    fmvEl().addEventListener("ended", () => {
      stopFmv();
      if (ucPlaying) playUcStep();
    });

    $("#credits-caption").textContent = CAPTION;
  });

  /* Export for smoke */
  globalThis.UV_CREDITS_CAPTION = CAPTION;
  globalThis.KAZE_TABLES = tables;
  globalThis.KAZE_TABLE_AUDIO = TABLE_AUDIO;
  globalThis.KAZE_UC_CHAIN = UC_CHAIN;
  globalThis.KAZE_DARK_KNOWLEDGE = DARK_KNOWLEDGE;
})();
