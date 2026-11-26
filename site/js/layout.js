/*
 * Shared header + footer, injected into every page so they live in one place.
 * Pages provide <header id="site-header"></header> and <footer id="site-footer"></footer>.
 * Nested pages set <html data-base="../"> so links resolve from the site root.
 * Strings are grouped per locale so FR/ES can be added later.
 */
(function () {
  const cfg = window.AMARU_CONFIG || {};
  const base = document.documentElement.dataset.base || "";
  const locale = document.documentElement.lang || cfg.defaultLocale || "en";
  const page = document.body.dataset.page || "";

  const STRINGS = {
    en: {
      skip: "Skip to content",
      nav: [
        { key: "home", href: "index.html", label: "Home" },
        { key: "shop", href: "shop.html", label: "Pre-order" },
        { key: "cultures", href: "cultures.html", label: "Cultures" },
        {
          key: "story",
          href: "our-story.html",
          label: "Our Story",
          children: [
            { key: "ethos", href: "our-ethos.html", label: "Our Ethos" },
            { key: "founders", href: "founders.html", label: "Founders" },
          ],
        },
      ],
      bag: "Bag",
      footer: [
        { href: "shipping-returns.html#delivery", label: "Delivery" },
        { href: "shipping-returns.html#returns", label: "Returns" },
        { href: "shipping-returns.html#care", label: "Care" },
        { href: "mailto:" + cfg.email, label: "Contact" },
        { href: "privacy.html", label: "Privacy" },
      ],
      follow: "Follow us on:",
      rights: "Amaru Collections",
    },
  };
  const t = STRINGS[locale] || STRINGS.en;

  /* ---- Logo: the wordmark only, set in Cardo ---- */
  const logo = (sub = true) =>
    `<a class="logo" href="${base}index.html" aria-label="Amaru Collections, home">
      <span class="logo__word">AMARU</span>
      ${sub ? '<span class="logo__sub">Collections</span>' : ""}
    </a>`;

  // Handbag: rounded body, slightly wider at the base, arched handle
  const bagIcon =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M6.6 9.25h10.8c.5 0 .9.37.95.86l.95 9.1a1.2 1.2 0 0 1-1.2 1.32H5.9a1.2 1.2 0 0 1-1.2-1.32l.95-9.1c.05-.49.45-.86.95-.86Z"/>' +
    '<path d="M8.75 9.25V7.5a3.25 3.25 0 0 1 6.5 0v1.75"/></svg>';
  const chev =
    '<svg class="chev" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1" aria-hidden="true"><path d="M1.5 3.5 5 7l3.5-3.5"/></svg>';

  const current = (key) => (key === page ? ' aria-current="page"' : "");

  const navItems = t.nav
    .map((n) => {
      if (!n.children) {
        return `<li><a class="main-nav__link" href="${base}${n.href}"${current(n.key)}>${n.label}</a></li>`;
      }
      const subs = n.children
        .map((c) => `<li><a href="${base}${c.href}"${current(c.key)}>${c.label}</a></li>`)
        .join("");
      // The label opens its own page; hovering (or tapping the arrow) shows the sub-pages.
      const inSection = n.key === page || n.children.some((c) => c.key === page);
      return `<li class="has-sub">
          <a class="main-nav__link" href="${base}${n.href}"${inSection ? ' aria-current="page"' : ""}>${n.label}</a><button class="sub-toggle" type="button" aria-expanded="false" aria-controls="sub-${n.key}" aria-label="More from ${n.label}">${chev}</button>
          <ul class="submenu" id="sub-${n.key}">${subs}</ul>
        </li>`;
    })
    .join("");

  const header = document.getElementById("site-header");
  if (header) {
    header.outerHTML = `
      <a class="skip-link" href="#main">${t.skip}</a>
      <header class="site-header" id="site-nav">
        <div class="header-top">
          <div class="header-top__left"></div>
          ${logo()}
          <div class="header-top__right">
            <a class="icon-btn" href="${base}bag.html" aria-label="${t.bag}">
              ${bagIcon}<span class="bag-count" data-bag-count hidden>0</span>
            </a>
          </div>
        </div>
        <nav class="main-nav" aria-label="Main"><ul>${navItems}</ul></nav>
      </header>`;
  }

  /* ---- Footer ---- */
  const S = (p) =>
    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
  const socials = [
    {
      label: "Instagram",
      href: cfg.instagram,
      icon: S('<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="0.6" fill="currentColor"/>'),
    },
    {
      label: "TikTok",
      href: cfg.tiktok,
      icon: S('<path d="M14 3.5v11.2a3.8 3.8 0 1 1-3.8-3.8"/><path d="M14 3.5c.4 2.6 2.2 4.4 4.8 4.6"/>'),
    },
    {
      label: "Pinterest",
      href: cfg.pinterest,
      icon: S('<circle cx="12" cy="12" r="8.5"/><path d="M10.6 20.2 12.4 12.9"/><path d="M9.4 13.4c-.7-2.9 1-5.2 3.5-5.2 2.2 0 3.5 1.5 3.5 3.5 0 2.4-1.4 4.2-3.1 4.2-1 0-1.7-.7-1.5-1.6"/>'),
    },
    {
      label: "WhatsApp",
      href: cfg.whatsapp,
      icon: S('<path d="M4.2 19.8 5.3 16a8.3 8.3 0 1 1 3 3Z"/><path d="M9.2 8.6c.2 2.9 2.4 5.6 5.4 6.3l1.1-1.3-1.7-.9-.8.8c-1.1-.5-2-1.4-2.5-2.5l.8-.8-.9-1.7Z"/>'),
    },
  ].filter((s) => s.href);

  const footer = document.getElementById("site-footer");
  if (footer) {
    footer.outerHTML = `
      <footer class="site-footer">
        <ul class="footer-links">
          ${t.footer.map((l) => `<li><a href="${l.href.startsWith("mailto:") ? l.href : base + l.href}">${l.label}</a></li>`).join("")}
        </ul>
        <div class="bottom-line">
          ${logo(false)}
          <div class="follow">
            <span class="follow__label">${t.follow}</span>
            <ul>${socials
              .map((s) => `<li><a class="icon-btn" href="${s.href}" target="_blank" rel="noopener" aria-label="${s.label}">${s.icon}</a></li>`)
              .join("")}</ul>
          </div>
          <p class="copyright">Copyright ${new Date().getFullYear()}, ${t.rights}</p>
        </div>
      </footer>`;
  }
})();
