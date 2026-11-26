/*
 * Map of the four cultures behind our designs.
 * The torn-paper country and the gold drawings (traced from our own earrings) are images
 * made by scripts/build_map.py; this file places them and adds names and links on top.
 * Each drawing opens its earring's page; each name opens the culture on cultures.html.
 * Projection must match scripts/build_map.py (S, LON0, LAT0).
 */
(function () {
  const S = 52;
  const LON0 = -79.6, LAT0 = 12.9;
  const W = Math.round((-66.4 - LON0) * S);
  const H = Math.round((LAT0 - -4.7) * S);
  const px = (lon, lat) => [(lon - LON0) * S, (LAT0 - lat) * S];
  const base = document.documentElement.dataset.base || "";

  // h = drawing height in map units; label offset from the point (lx, ly)
  const CULTURES = [
    { key: "tairona", name: "Tairona", product: "earring-01", lon: -73.75, lat: 10.95, h: 84, aspect: 226 / 360, lx: 0, ly: 70, anchor: "middle" },
    { key: "zenu", name: "Zenú", product: "earring-06", lon: -75.5, lat: 8.6, h: 74, aspect: 312 / 360, lx: 44, ly: 10 },
    { key: "quimbaya", name: "Quimbaya", product: "earring-03", lon: -75.8, lat: 5.15, h: 90, aspect: 137 / 360, lx: 26, ly: 2 },
    { key: "calima", name: "Calima", product: "calima-nariguera", lon: -76.5, lat: 3.55, h: 70, aspect: 311 / 360, lx: 40, ly: 18 },
  ];
  function render(el) {
    const sites = CULTURES.map((c) => {
      const [x, y] = px(c.lon, c.lat);
      const w = c.h * c.aspect;
      return `<g class="map-site">
          <a href="${base}shop/${c.product}.html" aria-label="${c.name} earrings">
            <image href="${base}assets/map/${c.key}.png" x="${(x - w / 2).toFixed(1)}" y="${(y - c.h / 2).toFixed(1)}" width="${w.toFixed(1)}" height="${c.h}"/>
          </a>
          <a href="${base}cultures.html#${c.key}" aria-label="About the ${c.name} culture">
            <text x="${(x + c.lx).toFixed(1)}" y="${(y + c.ly).toFixed(1)}" text-anchor="${c.anchor || "start"}">${c.name}</text>
          </a>
        </g>`;
    }).join("");

    el.innerHTML = `
      <svg class="atlas__map" viewBox="0 0 ${W} ${H}" role="group" aria-labelledby="atlas-title">
        <image href="${base}assets/map/colombia-torn.webp" x="0" y="0" width="${W}" height="${H}"/>
        ${sites}
      </svg>`;
  }

  document.querySelectorAll("[data-map]").forEach(render);
})();
