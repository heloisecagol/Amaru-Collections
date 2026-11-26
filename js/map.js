/*
 * Map of the four cultures behind our designs.
 * The grey stone country and the ochre drawings (traced from our own earrings) are images
 * made by scripts/build_map.py; this file places them and adds names and links on top.
 * Each drawing opens its earring's page (except on <div data-map="static">).
 * Projection must match scripts/build_map.py (S, LON0, LAT0).
 */
(function () {
  const S = 52;
  const LON0 = -79.6, LAT0 = 12.9;
  const W = Math.round((-66.4 - LON0) * S);
  const H = Math.round((LAT0 - -4.7) * S);
  const px = (lon, lat) => [(lon - LON0) * S, (LAT0 - lat) * S];
  const base = document.documentElement.dataset.base || "";

  // All drawings share one height so no piece looks bigger than another.
  const SIZE = 74;
  // label offset from the point (lx, ly)
  const CULTURES = [
    { key: "tairona", name: "Tairona", product: "earring-01", lon: -73.75, lat: 10.95, aspect: 226 / 360, lx: 0, ly: 60, anchor: "middle" },
    { key: "zenu", name: "Zenú", product: "earring-06", lon: -75.5, lat: 8.6, aspect: 312 / 360, lx: 42, ly: 8 },
    { key: "quimbaya", name: "Quimbaya", product: "earring-03", lon: -75.75, lat: 5.1, aspect: 137 / 360, lx: 22, ly: 6 },
    { key: "calima", name: "Calima", product: "calima-nariguera", lon: -76.5, lat: 3.6, aspect: 192 / 360, lx: 28, ly: 12 },
  ];
  function render(el) {
    const linked = el.dataset.map !== "static"; // <div data-map="static"> = no links
    const sites = CULTURES.map((c) => {
      const [x, y] = px(c.lon, c.lat);
      const w = SIZE * c.aspect;
      const img = `<image href="${base}assets/map/${c.key}.png" x="${(x - w / 2).toFixed(1)}" y="${(y - SIZE / 2).toFixed(1)}" width="${w.toFixed(1)}" height="${SIZE}"/>`;
      return `<g class="map-site">
          ${linked ? `<a href="${base}shop/${c.product}.html" aria-label="${c.name} earrings">${img}</a>` : img}
          <text x="${(x + c.lx).toFixed(1)}" y="${(y + c.ly).toFixed(1)}" text-anchor="${c.anchor || "start"}">${c.name}</text>
        </g>`;
    }).join("");

    el.innerHTML = `
      <svg class="atlas__map" viewBox="0 0 ${W} ${H}" role="group" aria-labelledby="atlas-title">
        <image href="${base}assets/map/colombia-stone.webp" x="0" y="0" width="${W}" height="${H}"/>
        ${sites}
      </svg>`;
  }

  document.querySelectorAll("[data-map]").forEach(render);
})();
