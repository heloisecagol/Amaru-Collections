/*
 * Shared behaviour: header, menus, bag, product cards, opening film,
 * product gallery, reveal-on-scroll and the waitlist form.
 */
(function () {
  const cfg = window.AMARU_CONFIG || {};
  const locale = document.documentElement.lang || cfg.defaultLocale || "en";
  const base = document.documentElement.dataset.base || "";
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const tr = (field) => (field && (field[locale] || field.en)) || "";
  const money = new Intl.NumberFormat(locale, {
    style: "currency",
    currency: cfg.currency || "EUR",
    maximumFractionDigits: 0,
  });
  const products = window.AMARU_PRODUCTS || [];
  const byId = (id) => products.find((p) => p.id === id);

  document.documentElement.classList.remove("no-js");

  /* ---- Header: transparent over the film, solid once you scroll ---- */
  const header = document.getElementById("site-nav");
  if (document.querySelector(".film")) document.body.classList.add("has-film");
  function updateHeader() {
    if (header) header.classList.toggle("is-solid", window.scrollY > 40);
  }
  updateHeader();
  window.addEventListener("scroll", updateHeader, { passive: true });

  /* ---- Our Story dropdown (hover on desktop; tap the arrow on phones) ---- */
  document.querySelectorAll(".has-sub").forEach((item) => {
    const btn = item.querySelector(".sub-toggle");
    const sub = item.querySelector(".submenu");
    let closeTimer;
    let openedAt = 0;
    const set = (open) => {
      if (open && btn.getAttribute("aria-expanded") !== "true") openedAt = Date.now();
      btn.setAttribute("aria-expanded", String(open));
      sub.classList.toggle("is-open", open);
    };
    btn.addEventListener("click", () => {
      const isOpen = btn.getAttribute("aria-expanded") === "true";
      // A click right after hover-open (or a tap, which also fires mouseenter) keeps it open.
      if (isOpen && Date.now() - openedAt < 500) return;
      set(!isOpen);
    });
    item.addEventListener("mouseenter", () => {
      clearTimeout(closeTimer);
      set(true);
    });
    item.addEventListener("mouseleave", () => (closeTimer = setTimeout(() => set(false), 150)));
    item.addEventListener("focusout", (e) => !item.contains(e.relatedTarget) && set(false));
    document.addEventListener("keydown", (e) => e.key === "Escape" && set(false));
  });

  /* ---- Bag (localStorage until Stripe checkout is connected) ---- */
  const BAG_KEY = "amaru-cart";
  const readBag = () => {
    try {
      return JSON.parse(localStorage.getItem(BAG_KEY) || "[]");
    } catch (_) {
      return [];
    }
  };
  const writeBag = (bag) => {
    localStorage.setItem(BAG_KEY, JSON.stringify(bag));
    updateBagCount();
  };
  function updateBagCount() {
    const count = readBag().reduce((n, item) => n + (item.qty || 0), 0);
    document.querySelectorAll("[data-bag-count]").forEach((el) => {
      el.textContent = count;
      el.hidden = count === 0;
    });
  }
  function addToBag(id) {
    const bag = readBag();
    const line = bag.find((item) => item.id === id);
    if (line) line.qty += 1;
    else bag.push({ id, qty: 1 });
    writeBag(bag);
  }
  updateBagCount();
  window.addEventListener("storage", updateBagCount);

  document.querySelectorAll("[data-add-to-bag]").forEach((btn) => {
    const status = document.querySelector("[data-bag-status]");
    btn.addEventListener("click", () => {
      addToBag(btn.dataset.addToBag);
      if (status) {
        status.hidden = false;
        status.innerHTML = "";
        requestAnimationFrame(
          () => (status.innerHTML = `Added to your bag. <a href="${base}bag.html">View bag</a>`)
        );
      }
    });
  });

  /* ---- Product cards (Ruby Jack): black tile, name centred underneath ---- */
  function card(p) {
    const name = tr(p.name);
    const culture = p.culture ? tr(p.culture) : "";
    const alt = p.hover; // worn photo, if there is one
    return `
      <article class="card reveal">
        <div class="card__media">
          <a class="card__cover" href="${base}${p.url}" tabindex="-1" aria-hidden="true">
            <img src="${base}${p.images[0].src}" alt="" loading="lazy" width="${p.images[0].w}" height="${p.images[0].h}">
            ${alt ? `<img class="card__alt" src="${base}${alt.src}" alt="" loading="lazy" width="${alt.w}" height="${alt.h}">` : ""}
          </a>
          <span class="card__badge">Pre-order</span>
        </div>
        <a class="card__text" href="${base}${p.url}">
          <h3 class="card__name">${name}</h3>
          ${culture ? `<p class="card__culture">${culture}</p>` : ""}
          <p class="card__price">${money.format(p.price)}</p>
        </a>
      </article>`;
  }
  document.querySelectorAll("[data-products]").forEach((el) => {
    const skip = el.dataset.products;
    const culture = el.dataset.culture; // e.g. "Zenú" on the Cultures page
    el.innerHTML = products
      .filter((p) => p.id !== skip)
      .filter((p) => !culture || (p.culture && tr(p.culture).startsWith(culture)))
      .map(card)
      .join("");
  });

  /* ---- Bag page ---- */
  const bagList = document.querySelector("[data-bag]");
  if (bagList) {
    const render = () => {
      const bag = readBag().filter((l) => byId(l.id));
      const empty = document.querySelector("[data-bag-empty]");
      const totalEl = document.querySelector("[data-bag-total]");
      empty.hidden = bag.length > 0;
      totalEl.closest("div").hidden = bag.length === 0;
      bagList.innerHTML = bag
        .map((l) => {
          const p = byId(l.id);
          return `<div class="bag-line">
              <img src="${base}${p.images[0].src}" alt="">
              <div><p>${tr(p.name)}</p>${p.culture ? `<p class="card__culture">${tr(p.culture)}</p>` : ""}
                <p class="card__price">Qty ${l.qty} · ${money.format(p.price * l.qty)}</p></div>
              <button type="button" data-remove="${p.id}">Remove</button>
            </div>`;
        })
        .join("");
      totalEl.textContent = money.format(bag.reduce((s, l) => s + byId(l.id).price * l.qty, 0));
      bagList.querySelectorAll("[data-remove]").forEach((b) =>
        b.addEventListener("click", () => {
          writeBag(readBag().filter((l) => l.id !== b.dataset.remove));
          render();
        })
      );
    };
    render();
  }

  /* ---- Opening film: landscapes that follow one another, like an Apple TV screensaver ---- */
  const film = document.querySelector("[data-film]");
  if (film && cfg.film && cfg.film.length) {
    const video = film.querySelector("video");
    const credit = film.querySelector(".film__credit");
    const pauseBtn = film.querySelector(".film__toggle");
    const clips = cfg.film;
    const MAX = 12; // seconds of footage per clip
    let i = 0;
    let switching = false;
    const endOf = (c) => Math.min(c.end || MAX, video.duration || Infinity);
    const load = (n) => {
      i = (n + clips.length) % clips.length;
      switching = false;
      video.src = clips[i].src;
      if (credit) credit.textContent = clips[i].credit;
    };
    const next = () => {
      if (switching) return;
      switching = true;
      video.classList.remove("is-playing"); // fade out, then change
      setTimeout(() => {
        load(i + 1);
        if (!video.paused || !pauseBtn.classList.contains("is-paused")) video.play().catch(() => {});
      }, 900);
    };
    video.muted = true;
    video.addEventListener("playing", () => {
      video.playbackRate = clips[i].rate || 0.7; // slower than life: calmer
      video.classList.add("is-playing");
    });
    video.addEventListener("timeupdate", () => {
      if (video.duration && video.currentTime >= endOf(clips[i]) - 0.2) next();
    });
    video.addEventListener("ended", next);
    load(0);
    if (!reduceMotion) video.play().catch(() => {});
    else pauseBtn.classList.add("is-paused");

    pauseBtn.addEventListener("click", () => {
      if (video.paused) {
        video.play().catch(() => {});
        pauseBtn.classList.remove("is-paused");
        pauseBtn.setAttribute("aria-label", "Pause the film");
      } else {
        video.pause();
        pauseBtn.classList.add("is-paused");
        pauseBtn.setAttribute("aria-label", "Play the film");
      }
    });
  }

  /* ---- Product gallery: swipe/scroll down through images, or click a thumbnail ---- */
  document.querySelectorAll("[data-gallery]").forEach((gallery) => {
    const viewer = gallery.querySelector(".viewer");
    const slides = Array.from(viewer.querySelectorAll(".viewer__slide"));
    const thumbs = Array.from(gallery.querySelectorAll(".thumbs button"));
    const hint = gallery.querySelector(".viewer__hint");
    const go = (n) =>
      viewer.scrollTo({ top: slides[n].offsetTop, behavior: reduceMotion ? "auto" : "smooth" });

    thumbs.forEach((b, n) => b.addEventListener("click", () => go(n)));
    viewer.addEventListener(
      "scroll",
      () => {
        const n = Math.round(viewer.scrollTop / viewer.clientHeight);
        thumbs.forEach((b, j) => b.setAttribute("aria-current", String(n === j)));
        if (hint && viewer.scrollTop > 10) hint.style.opacity = 0;
      },
      { passive: true }
    );
    viewer.addEventListener("keydown", (e) => {
      const n = Math.round(viewer.scrollTop / viewer.clientHeight);
      if (e.key === "ArrowDown" && n < slides.length - 1) (e.preventDefault(), go(n + 1));
      if (e.key === "ArrowUp" && n > 0) (e.preventDefault(), go(n - 1));
    });
    if (hint && slides.length < 2) hint.hidden = true;
  });

  /* ---- Image slideshows (Our Ethos): arrows scroll by one image ---- */
  document.querySelectorAll("[data-slider]").forEach((slider) => {
    const track = slider.querySelector(".slider__track");
    const prev = slider.querySelector(".slider__btn--prev");
    const next = slider.querySelector(".slider__btn--next");
    const step = () => (track.firstElementChild ? track.firstElementChild.offsetWidth + 4 : track.clientWidth);
    const update = () => {
      prev.disabled = track.scrollLeft < 4;
      next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
    };
    prev.addEventListener("click", () => track.scrollBy({ left: -step(), behavior: reduceMotion ? "auto" : "smooth" }));
    next.addEventListener("click", () => track.scrollBy({ left: step(), behavior: reduceMotion ? "auto" : "smooth" }));
    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  });

  /* ---- Reveal on scroll ---- */
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    const io = new IntersectionObserver(
      (entries) =>
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        }),
      { rootMargin: "0px 0px -6% 0px", threshold: 0.06 }
    );
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("is-visible"));
  }

  /* ---- Waitlist form → Supabase ---- */
  document.querySelectorAll("[data-waitlist]").forEach((form) => {
    const error = form.querySelector(".form__error");
    const button = form.querySelector("button[type=submit]");
    const emailInput = form.querySelector("input[name=email]");
    const done = document.getElementById(form.dataset.waitlist);

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      error.textContent = "";
      emailInput.removeAttribute("aria-invalid");

      const data = new FormData(form);
      if (data.get("company")) return; // honeypot: silently drop bots

      const email = String(data.get("email") || "").trim();
      const name = String(data.get("name") || "").trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        emailInput.setAttribute("aria-invalid", "true");
        error.textContent = "Please enter a valid email address.";
        emailInput.focus();
        return;
      }

      button.disabled = true;
      const original = button.textContent;
      button.textContent = "Sending…";

      try {
        await saveSignup({ email, name: name || null, locale, source: form.dataset.source || "landing" });
        if (name && done) {
          const greet = done.querySelector("[data-greet]");
          if (greet) greet.textContent = `Thank you, ${name}.`;
        }
        form.hidden = true;
        if (done) {
          done.hidden = false;
          done.focus();
        }
      } catch (err) {
        console.error(err);
        error.textContent = "Something went wrong on our side. Please try again in a moment.";
        button.disabled = false;
        button.textContent = original;
      }
    });
  });

  async function saveSignup(row) {
    if (!cfg.supabaseUrl || !cfg.supabaseAnonKey) {
      // Not connected yet: keep sign-ups locally so the flow can be tested.
      console.warn("[Amaru] Supabase is not configured in js/config.js — sign-up stored locally only.", row);
      const list = JSON.parse(localStorage.getItem("amaru-waitlist-dev") || "[]");
      list.push({ ...row, created_at: new Date().toISOString() });
      localStorage.setItem("amaru-waitlist-dev", JSON.stringify(list));
      return;
    }
    const res = await fetch(`${cfg.supabaseUrl}/rest/v1/waitlist`, {
      method: "POST",
      headers: {
        apikey: cfg.supabaseAnonKey,
        Authorization: `Bearer ${cfg.supabaseAnonKey}`,
        "Content-Type": "application/json",
        Prefer: "return=minimal",
      },
      body: JSON.stringify(row),
    });
    // 409 = email already on the list: treat as success.
    if (!res.ok && res.status !== 409) {
      throw new Error(`Supabase insert failed: ${res.status} ${await res.text()}`);
    }
  }
})();
