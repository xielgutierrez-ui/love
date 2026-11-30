const $ = id => document.getElementById(id);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

async function init() {
  let C;
  try {
    C = await (await fetch("/api/config")).json();
  } catch (err) {
    document.body.innerHTML = "<p style='padding:2rem'>Start the server first: <code>python app.py</code></p>";
    return;
  }
  const start = new Date(C.startDate);
  const unlock = new Date(
    C.unlockYear,
    C.unlockMonth - 1,
    C.unlockDay,
    C.unlockHour,
    C.unlockMinute,
    0
  );
  let unlocked = false;

  function showCelebration() {
    const celebration = $("celebration");
    const canvas = $("celebrationCanvas");
    const context = canvas.getContext("2d");
    celebration.hidden = false;
    document.documentElement.classList.add("celebrating");
    document.body.classList.add("celebrating");

    if (context && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const colors = ["#2f73b9", "#6fa9df", "#dce8f5", "#ffffff", "#18324a", "#9dbfe7"];
      const width = window.innerWidth;
      const height = window.innerHeight;
      const scale = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = width * scale;
      canvas.height = height * scale;
      context.scale(scale, scale);
      const started = performance.now();
      let lastBurst = 0;
      let particles = [];

      function animateConfetti(now) {
        const elapsed = now - started;
        context.clearRect(0, 0, width, height);
        if (elapsed < 15000 && now - lastBurst >= 250) {
          for (let i = 0; i < 14; i++) {
            particles.push({
              x: Math.random() * width,
              y: -Math.random() * 80,
              vx: (Math.random() - 0.5) * 3,
              vy: Math.random() * 2 + 1.5,
              size: Math.random() * 9 + 8,
              spin: (Math.random() - 0.5) * 0.2,
              angle: Math.random() * Math.PI,
              color: colors[Math.floor(Math.random() * colors.length)],
            });
          }
          lastBurst = now;
        }
        particles.forEach(particle => {
          particle.x += particle.vx;
          particle.y += particle.vy;
          particle.vy += 0.035;
          particle.angle += particle.spin;
          context.save();
          context.translate(particle.x, particle.y);
          context.rotate(particle.angle);
          context.fillStyle = particle.color;
          context.fillRect(-particle.size / 2, -particle.size / 2, particle.size, particle.size * 0.65);
          context.restore();
        });
        particles = particles.filter(particle => particle.y < height + 40);
        if (elapsed < 15000) requestAnimationFrame(animateConfetti);
        else context.clearRect(0, 0, width, height);
      }
      requestAnimationFrame(animateConfetti);
    }

    window.setTimeout(() => celebration.classList.add("is-ending"), 14000);
    window.setTimeout(() => {
      celebration.hidden = true;
      celebration.classList.remove("is-ending");
      document.documentElement.classList.remove("celebrating");
      document.body.classList.remove("celebrating");
    }, 15000);
  }

  function unlockSite(celebrate) {
    if (unlocked) return;
    unlocked = true;
    document.body.classList.remove("locked");
    if (celebrate) showCelebration();
  }

  const initialNow = Date.now();
  const unlockTime = unlock.getTime();
  document.body.classList.toggle("locked", initialNow < unlockTime);
  if (initialNow >= unlockTime) {
    unlockSite(initialNow < unlockTime + 24 * 60 * 60 * 1000);
  } else {
    window.setTimeout(() => unlockSite(true), unlockTime - initialNow);
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden && Date.now() >= unlockTime) unlockSite(true);
    });
  }

  $("names").textContent = C.names;
  $("since").textContent = "Together since " + start.toLocaleDateString(undefined, { year: "numeric", month: "long", day: "numeric" });
  $("foot").textContent = "Made with love, Chi ♥";
  document.title = C.names + " | Anniversary";

  // Live counter
  function tick() {
    const n = new Date();
    let y = n.getFullYear() - start.getFullYear(), m = n.getMonth() - start.getMonth(),
        d = n.getDate() - start.getDate(), h = n.getHours() - start.getHours(),
        mi = n.getMinutes() - start.getMinutes(), s = n.getSeconds() - start.getSeconds();
    if (s < 0) { s += 60; mi--; }
    if (mi < 0) { mi += 60; h--; }
    if (h < 0) { h += 24; d--; }
    if (d < 0) { d += new Date(n.getFullYear(), n.getMonth(), 0).getDate(); m--; }
    if (m < 0) { m += 12; y--; }
    const localDate = [
      n.getFullYear(),
      String(n.getMonth() + 1).padStart(2, "0"),
      String(n.getDate()).padStart(2, "0"),
    ].join("-");
    if (C.counterDays != null && localDate === C.counterDaysDate) {
      d = C.counterDays;
      if (C.counterHours != null) h = C.counterHours;
    }
    $("counter").innerHTML = "";
    [[y, "years"], [m, "months"], [d, "days"], [h, "hours"], [mi, "minutes"], [s, "seconds"]].forEach(([v, l]) => {
      const box = el("div"); box.append(el("span", "num", v), el("span", "l", l)); $("counter").append(box);
    });
  }
  tick(); setInterval(tick, 1000);

  // Polaroids (a blue placeholder shows if the photo file is missing)
  const memories = (C.memories || []).slice(0, 8);
  memories.forEach((m, index) => {
    const fig = el("figure", "polaroid"), frame = el("div", "frame"), img = el("img");
    if (index >= 4) fig.classList.add("extra");
    img.src = m.image; img.alt = "Polaroid memory"; img.loading = "lazy";
    img.onerror = () => frame.classList.add("nophoto");
    frame.append(img);
    fig.append(frame);
    $("polaroids").append(fig);
  });
  $("seeMoreMemories").hidden = memories.length <= 4;
  $("seeMoreMemories").onclick = e => {
    const expanded = $("polaroids").classList.toggle("expanded");
    e.currentTarget.classList.toggle("expanded", expanded);
    e.currentTarget.innerHTML = expanded ? 'Show less <span>↑</span>' : 'See all <span>→</span>';
  };

  const carouselPhotos = (C.tapPhotos || []).slice(0, 15);
  carouselPhotos.forEach((photo, index) => {
    const card = el("figure", "memory-carousel-card");
    card.style.setProperty("--angle", (360 * index / carouselPhotos.length) + "deg");
    const img = el("img");
    img.src = photo.image;
    img.alt = "Anniversary photo";
    card.append(img);
    $("memoryCarousel").append(card);
  });

  // Reasons
  let last = -1;
  function nextReason() {
    const reasons = C.reasons || [];
    if (!reasons.length) {
      $("modalEyebrow").textContent = "Reason";
      $("modalBody").innerHTML = "";
      $("modalBody").append(el("p", "", "I love you."));
      return;
    }
    let i; do { i = Math.floor(Math.random() * reasons.length); } while (i === last && reasons.length > 1);
    last = i;
    $("modalEyebrow").textContent = "Reason #" + (i + 1);
    $("modalBody").innerHTML = "";
    $("modalBody").append(el("p", "", reasons[i]));
  }
  $("reasonEnvelope").onclick = e => {
    if ((C.reasons || []).length) nextReason();
    $("modalNext").hidden = false;
    openModal();
  };
  $("modalNext").onclick = nextReason;

  // Featured song and letter
  if (C.song && C.song.audioUrl) {
    const trackMatch = C.song.audioUrl.match(/track\/([A-Za-z0-9]+)/);
    if (trackMatch) {
      const player = el("iframe", "spotify-embed featured-spotify");
      player.src = "https://open.spotify.com/embed/track/" + trackMatch[1] + "?utm_source=generator";
      player.width = "100%";
      player.height = "152";
      player.frameBorder = "0";
      player.allow = "autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture";
      player.loading = "lazy";
      player.title = "Palayo sa Mundo on Spotify";
      $("featuredSpotify").append(player);
    }
  }
  $("songStory").textContent = C.songStory;

  function createSongCard(song) {
    const card = el("article", "music-card");
    if (song.audioUrl && song.audioUrl.includes("open.spotify.com/track/")) {
      const trackMatch = song.audioUrl.match(/track\/([A-Za-z0-9]+)/);
      if (trackMatch) {
        card.classList.add("spotify-card");
        const player = el("iframe", "spotify-embed");
        player.src = "https://open.spotify.com/embed/track/" + trackMatch[1] + "?utm_source=generator";
        player.width = "100%";
        player.height = "152";
        player.frameBorder = "0";
        player.allow = "autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture";
        player.loading = "lazy";
        player.title = song.title + " on Spotify";
        card.append(player);
      }
    } else if (song.youtubeUrl) {
      const videoMatch = song.youtubeUrl.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|embed\/))([A-Za-z0-9_-]+)/);
      if (videoMatch) {
        card.classList.add("youtube-card");
        const player = el("iframe", "youtube-embed");
        player.src = "https://www.youtube-nocookie.com/embed/" + videoMatch[1]
          + "?start=" + (song.youtubeStart || 0)
          + "&end=" + (song.youtubeEnd || 0)
          + "&autoplay=0&controls=1&rel=0&modestbranding=1&playsinline=1&loop=1&playlist=" + videoMatch[1];
        player.width = "100%";
        player.height = "240";
        player.frameBorder = "0";
        player.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
        player.allowFullscreen = true;
        player.loading = "lazy";
        player.title = song.title + " chorus";
        card.append(player);
      }
    } else if (song.audioUrl) {
      card.append(el("span", "music-cover", song.icon || "♪"));
      const info = el("div");
      info.append(el("h3", "", song.title), el("p", "music-artist", song.artist));
      card.append(info);
      const audio = el("audio");
      audio.preload = "none";
      audio.src = song.audioUrl;
      card.append(audio);
      const play = el("button", "spotify-play", "▶");
      play.type = "button";
      play.setAttribute("aria-label", "Play " + song.title);
      play.onclick = () => {
        document.querySelectorAll(".spotify-play.playing").forEach(button => {
          if (button !== play) {
            button.classList.remove("playing");
            button.textContent = "▶";
            button.previousElementSibling?.pause();
          }
        });
        if (audio.paused) {
          audio.play();
          play.classList.add("playing");
          play.textContent = "Ⅱ";
        } else {
          audio.pause();
          play.classList.remove("playing");
          play.textContent = "▶";
        }
      };
      audio.onended = () => { play.classList.remove("playing"); play.textContent = "▶"; };
      card.append(play);
    } else {
      card.append(el("span", "music-cover", song.icon || "♪"));
      const info = el("div");
      info.append(el("h3", "", song.title), el("p", "music-artist", song.artist));
      card.append(info);
    }
    return card;
  }

  const songs = C.songs || C.playlist || [];
  songs.slice(0, 4).forEach(song => {
    const card = createSongCard(song);
    $("songGrid").append(card);
  });
  $("songGrid").append($("seeAllSongs"));
  $("seeAllSongs").hidden = songs.length <= 4;
  let songsExpanded = false;
  $("seeAllSongs").onclick = e => {
    songsExpanded = !songsExpanded;
    if (songsExpanded) {
      songs.slice(4).forEach(song => $("songGrid").append(createSongCard(song)));
      $("songGrid").append(e.currentTarget);
      e.currentTarget.innerHTML = 'Show less <span>↑</span>';
    } else {
      Array.from($("songGrid").querySelectorAll(".music-card")).slice(4).forEach(card => card.remove());
      e.currentTarget.innerHTML = 'See all <span>→</span>';
    }
  };

  // Letter
  $("envelopeName").textContent = C.letterRecipient;
  $("openLetter").onclick = () => openLetterModal("A letter for you", C.letter || [], C.signoff, C.signer);

  // Mood letters
  (C.moodLetters || []).forEach(item => {
    const button = el("button", "mood-envelope");
    button.type = "button";
    button.append(el("small", "", item.icon), el("span", "", item.title));
    button.onclick = () => openLetterModal(item.title, item.letter, item.signoff, C.signer);
    $("moodGrid").append(button);
  });
  $("openSorryLetter").onclick = () => {
    const sorry = C.sorryLetter || {};
    openLetterModal(sorry.title || "A Sorry Letter", sorry.letter || [], sorry.signoff || C.signoff, C.signer);
  };

  // Reusable message popup
  function openModal() {
    $("messageModal").hidden = false;
    document.body.style.overflow = "hidden";
  }
  function closeModal() {
    $("messageModal").hidden = true;
    $("modalNext").hidden = true;
    document.body.style.overflow = "";
  }
  function openLetterModal(title, paragraphs, signoff, signer) {
    $("modalEyebrow").textContent = "For Jeylog";
    $("modalTitle").textContent = title;
    $("modalBody").innerHTML = "";
    paragraphs.forEach(p => $("modalBody").append(el("p", "", p)));
    const sign = el("p", "sign", signoff); sign.append(document.createElement("br"), signer);
    $("modalBody").append(sign);
    $("modalNext").hidden = true;
    openModal();
  }
  $("modalBackdrop").onclick = closeModal;
  document.querySelector(".message-paper").onclick = e => e.stopPropagation();
  document.addEventListener("keydown", e => { if (e.key === "Escape") closeModal(); });

  // Promises
  for (let i = 0; i < (C.promises || []).length; i += 5) {
    const garland = el("div", "promise-garland");
    const string = el("span", "promise-string");
    string.setAttribute("aria-hidden", "true");
    const row = el("ul", "promise-row");
    C.promises.slice(i, i + 5).forEach(promise => row.append(el("li", "promise-card", promise)));
    garland.append(string, row);
    $("promiseGarlands").append(garland);
  }
  if ("IntersectionObserver" in window) {
    const promiseCards = document.querySelectorAll(".promise-card");
    const promisesObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        entry.target.classList.toggle("is-visible", entry.isIntersecting);
      });
    }, { threshold: 0.15 });
    promiseCards.forEach(card => {
      card.classList.add("reveal-on-scroll");
      promisesObserver.observe(card);
    });

    const revealStyles = ["reveal-up", "reveal-left", "reveal-scale", "reveal-right"];
    const sections = document.querySelectorAll("#anniversaryContent > section:not(.promises)");
    const sectionObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        entry.target.classList.toggle("is-revealed", entry.isIntersecting);
      });
    }, { threshold: 0.12 });
    sections.forEach((section, index) => {
      section.classList.add("section-reveal", revealStyles[index % revealStyles.length]);
      sectionObserver.observe(section);
    });
  }
}
init();
