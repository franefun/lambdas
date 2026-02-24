import json


HTML = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>EV Charge Map — Estaciones USA</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet" />
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --bg: #080c10;
      --surface: #0d1318;
      --card: #111820;
      --border: #1e2d3d;
      --accent: #00e5ff;
      --accent2: #39ff14;
      --text: #c8d8e8;
      --muted: #4a6070;
      --danger: #ff4444;
    }

    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'DM Sans', sans-serif;
      min-height: 100vh;
      overflow-x: hidden;
    }

    /* Animated grid background */
    body::before {
      content: '';
      position: fixed;
      inset: 0;
      background-image:
        linear-gradient(rgba(0,229,255,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0,229,255,0.03) 1px, transparent 1px);
      background-size: 40px 40px;
      pointer-events: none;
      z-index: 0;
    }

    /* Glow blob */
    body::after {
      content: '';
      position: fixed;
      top: -200px;
      left: 50%;
      transform: translateX(-50%);
      width: 800px;
      height: 400px;
      background: radial-gradient(ellipse, rgba(0,229,255,0.08) 0%, transparent 70%);
      pointer-events: none;
      z-index: 0;
    }

    header {
      position: relative;
      z-index: 1;
      padding: 48px 40px 32px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 24px;
      flex-wrap: wrap;
    }

    .logo {
      display: flex;
      align-items: baseline;
      gap: 12px;
    }

    .logo-title {
      font-family: 'Bebas Neue', sans-serif;
      font-size: 3rem;
      letter-spacing: 4px;
      color: #fff;
      line-height: 1;
    }

    .logo-title span {
      color: var(--accent);
    }

    .logo-sub {
      font-family: 'DM Mono', monospace;
      font-size: 0.7rem;
      color: var(--muted);
      letter-spacing: 3px;
      text-transform: uppercase;
      border: 1px solid var(--border);
      padding: 3px 8px;
    }

    .header-meta {
      font-family: 'DM Mono', monospace;
      font-size: 0.75rem;
      color: var(--muted);
      text-align: right;
    }

    #status-indicator {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: var(--accent2);
    }

    #status-indicator::before {
      content: '';
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--accent2);
      animation: pulse 1.5s infinite;
    }

    @keyframes pulse {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.4; transform: scale(0.8); }
    }

    .controls {
      position: relative;
      z-index: 1;
      padding: 24px 40px;
      display: flex;
      align-items: center;
      gap: 16px;
      border-bottom: 1px solid var(--border);
      flex-wrap: wrap;
    }

    .stat-chip {
      font-family: 'DM Mono', monospace;
      font-size: 0.72rem;
      padding: 6px 14px;
      border: 1px solid var(--border);
      color: var(--muted);
      letter-spacing: 1px;
    }

    .stat-chip strong {
      color: var(--accent);
      font-weight: 500;
    }

    .btn-refresh {
      margin-left: auto;
      font-family: 'DM Mono', monospace;
      font-size: 0.75rem;
      letter-spacing: 2px;
      text-transform: uppercase;
      background: transparent;
      border: 1px solid var(--accent);
      color: var(--accent);
      padding: 8px 20px;
      cursor: pointer;
      transition: all 0.2s;
    }

    .btn-refresh:hover {
      background: var(--accent);
      color: var(--bg);
    }

    .btn-refresh:disabled {
      opacity: 0.4;
      cursor: not-allowed;
    }

    .grid {
      position: relative;
      z-index: 1;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
      gap: 1px;
      background: var(--border);
      padding: 0;
    }

    .card {
      background: var(--card);
      padding: 28px;
      position: relative;
      overflow: hidden;
      transition: background 0.2s;
      opacity: 0;
      transform: translateY(20px);
      animation: fadeUp 0.4s forwards;
    }

    .card:hover {
      background: #141e28;
    }

    .card::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      width: 3px;
      height: 100%;
      background: var(--accent);
      opacity: 0;
      transition: opacity 0.2s;
    }

    .card:hover::before { opacity: 1; }

    @keyframes fadeUp {
      to { opacity: 1; transform: translateY(0); }
    }

    .card-index {
      font-family: 'Bebas Neue', sans-serif;
      font-size: 4rem;
      line-height: 1;
      color: rgba(0,229,255,0.06);
      position: absolute;
      top: 12px;
      right: 20px;
      letter-spacing: 2px;
      pointer-events: none;
    }

    .card-operator {
      font-family: 'DM Mono', monospace;
      font-size: 0.65rem;
      letter-spacing: 2px;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 8px;
    }

    .card-title {
      font-size: 1rem;
      font-weight: 500;
      color: #e8f0f8;
      margin-bottom: 4px;
      line-height: 1.3;
    }

    .card-address {
      font-size: 0.8rem;
      color: var(--muted);
      margin-bottom: 20px;
      font-family: 'DM Mono', monospace;
    }

    .card-divider {
      height: 1px;
      background: var(--border);
      margin-bottom: 16px;
    }

    .card-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 10px;
      font-size: 0.8rem;
    }

    .card-label {
      color: var(--muted);
      font-family: 'DM Mono', monospace;
      font-size: 0.7rem;
      letter-spacing: 1px;
      text-transform: uppercase;
    }

    .card-value {
      color: var(--text);
      font-weight: 500;
    }

    .badge {
      font-family: 'DM Mono', monospace;
      font-size: 0.65rem;
      padding: 3px 8px;
      letter-spacing: 1px;
      text-transform: uppercase;
    }

    .badge-green { background: rgba(57,255,20,0.1); color: var(--accent2); border: 1px solid rgba(57,255,20,0.3); }
    .badge-blue  { background: rgba(0,229,255,0.1); color: var(--accent);  border: 1px solid rgba(0,229,255,0.3); }
    .badge-red   { background: rgba(255,68,68,0.1); color: var(--danger);  border: 1px solid rgba(255,68,68,0.3); }

    .connections {
      margin-top: 14px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .conn-item {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.75rem;
      color: var(--muted);
      font-family: 'DM Mono', monospace;
    }

    .conn-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--accent);
      flex-shrink: 0;
    }

    .conn-power {
      margin-left: auto;
      color: var(--accent2);
      font-size: 0.7rem;
    }

    /* Loading */
    .loader-wrap {
      position: relative;
      z-index: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 50vh;
      gap: 20px;
    }

    .loader {
      width: 48px;
      height: 48px;
      border: 2px solid var(--border);
      border-top-color: var(--accent);
      border-radius: 50%;
      animation: spin 0.8s linear infinite;
    }

    @keyframes spin { to { transform: rotate(360deg); } }

    .loader-text {
      font-family: 'DM Mono', monospace;
      font-size: 0.75rem;
      color: var(--muted);
      letter-spacing: 3px;
      text-transform: uppercase;
      animation: blink 1.2s infinite;
    }

    @keyframes blink { 50% { opacity: 0.3; } }

    /* Error */
    .error-wrap {
      position: relative;
      z-index: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 50vh;
      gap: 16px;
      text-align: center;
      padding: 40px;
    }

    .error-code {
      font-family: 'Bebas Neue', sans-serif;
      font-size: 5rem;
      color: var(--danger);
      opacity: 0.3;
    }

    .error-msg {
      font-family: 'DM Mono', monospace;
      font-size: 0.8rem;
      color: var(--muted);
      max-width: 400px;
    }

    footer {
      position: relative;
      z-index: 1;
      padding: 24px 40px;
      border-top: 1px solid var(--border);
      font-family: 'DM Mono', monospace;
      font-size: 0.65rem;
      color: var(--muted);
      letter-spacing: 1px;
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }

    /* Buscador */
    .search-bar {
      position: relative; z-index: 1;
      padding: 16px 40px;
      display: flex; gap: 12px; align-items: center; flex-wrap: wrap;
      border-bottom: 1px solid var(--border);
      background: var(--surface);
    }
    .search-label {
      font-family: 'DM Mono', monospace; font-size: 0.68rem;
      letter-spacing: 2px; color: var(--muted); text-transform: uppercase; white-space: nowrap;
    }
    .search-input {
      font-family: 'DM Mono', monospace; font-size: 0.8rem;
      background: var(--bg); border: 1px solid var(--border);
      color: var(--text); padding: 8px 12px; outline: none;
      transition: border-color 0.2s; width: 200px;
    }
    .search-input:focus { border-color: var(--accent); }
    .search-number {
      font-family: 'DM Mono', monospace; font-size: 0.8rem;
      background: var(--bg); border: 1px solid var(--border);
      color: var(--text); padding: 8px 12px; outline: none; width: 72px;
    }
    .search-number:focus { border-color: var(--accent); }
    .btn-search {
      font-family: 'DM Mono', monospace; font-size: 0.75rem;
      letter-spacing: 2px; text-transform: uppercase;
      background: var(--accent); border: 1px solid var(--accent);
      color: var(--bg); padding: 8px 20px; cursor: pointer; font-weight: 700; transition: all 0.2s;
    }
    .btn-search:hover { background: transparent; color: var(--accent); }
    .btn-search:disabled { opacity: 0.4; cursor: not-allowed; }
    .search-tag {
      font-family: 'DM Mono', monospace; font-size: 0.65rem;
      color: var(--accent); border: 1px solid rgba(0,229,255,0.3);
      padding: 3px 10px; letter-spacing: 1px; margin-left: auto;
      max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }
    .geocoding-msg {
      font-family: 'DM Mono', monospace; font-size: 0.68rem;
      color: var(--muted); animation: blink 1s infinite;
    }

    /* Tabs */
    .tabs { position: relative; z-index: 1; display: flex; border-bottom: 1px solid var(--border); }
    .tab-btn {
      font-family: 'DM Mono', monospace; font-size: 0.75rem;
      letter-spacing: 2px; text-transform: uppercase;
      background: transparent; border: none; border-bottom: 2px solid transparent;
      color: var(--muted); padding: 16px 32px; cursor: pointer; transition: all 0.2s;
    }
    .tab-btn:hover { color: var(--text); }
    .tab-btn.active { color: var(--accent); border-bottom-color: var(--accent); }
    .tab-panel { display: none; }
    .tab-panel.active { display: block; }

    /* Mapa */
    #map { height: 600px; width: 100%; position: relative; z-index: 1; }
    .leaflet-popup-content-wrapper {
      background: #111820; color: #c8d8e8;
      border: 1px solid #1e2d3d; border-radius: 0;
      box-shadow: 0 4px 24px rgba(0,0,0,0.6);
    }
    .leaflet-popup-tip { background: #111820; }
    .leaflet-popup-content { font-family: 'DM Mono', monospace; font-size: 0.75rem; line-height: 1.7; }
    .leaflet-popup-content b { color: #00e5ff; }
    .popup-title { font-family: 'DM Sans', sans-serif; font-size: 0.9rem; font-weight: 600; color: #e8f0f8; margin-bottom: 6px; }
    .popup-badge { display: inline-block; font-size: 0.6rem; padding: 2px 6px; border: 1px solid rgba(57,255,20,0.3); background: rgba(57,255,20,0.1); color: #39ff14; letter-spacing: 1px; margin-bottom: 8px; }

    @media (max-width: 600px) {
      header, .controls, .search-bar, footer { padding: 16px 20px; }
      .logo-title { font-size: 2rem; }
      .grid { grid-template-columns: 1fr; }
      .search-input { width: 100%; }
      #map { height: 400px; }
    }
  </style>
</head>
<body>

  <header>
    <div>
      <div class="logo">
        <span class="logo-title">EV<span>CHARGE</span></span>
        <span class="logo-sub">USA</span>
      </div>
    </div>
    <div class="header-meta">
      <div id="status-indicator">CONECTADO</div>
      <div style="margin-top:6px">FUENTE: OPENCHARGEMAP API</div>
    </div>
  </header>

  <div class="controls" id="controls" style="display:none">
    <div class="stat-chip">TOTAL: <strong id="stat-total">—</strong></div>
    <div class="stat-chip">OPERATIVAS: <strong id="stat-op">—</strong></div>
    <div class="stat-chip">CONECTORES: <strong id="stat-conn">—</strong></div>
    <button class="btn-refresh" onclick="fetchData()">↻ ACTUALIZAR</button>
  </div>

  <!-- Buscador -->
  <div class="search-bar">
    <span class="search-label">Ciudad</span>
    <input class="search-input" id="input-city" type="text" value="Valencia" placeholder="Madrid, Barcelona…" />
    <span class="search-label">Radio (km)</span>
    <input class="search-number" id="input-distance" type="number" value="10" min="1" max="100" />
    <span class="search-label">Máx.</span>
    <input class="search-number" id="input-max" type="number" value="30" min="1" max="100" />
    <button class="btn-search" id="btn-search" onclick="fetchData()">⚡ BUSCAR</button>
    <div class="search-tag" id="city-tag" style="display:none"></div>
  </div>

  <!-- Tabs -->
  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('cards')">▦ TARJETAS</button>
    <button class="tab-btn" onclick="switchTab('map')">◎ MAPA</button>
  </div>

  <!-- Panel tarjetas -->
  <div id="tab-cards" class="tab-panel active">
    <main id="main">
      <div class="loader-wrap">
        <div class="loader"></div>
        <div class="loader-text">Cargando estaciones…</div>
      </div>
    </main>
  </div>

  <!-- Panel mapa -->
  <div id="tab-map" class="tab-panel">
    <div id="map"></div>
  </div>

  <footer>
    <span>DATA: OPEN CHARGE MAP — CC BY 4.0</span>
    <span id="footer-time"></span>
  </footer>

  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

  <script>
    const API_BASE = 'https://v31befghnj.execute-api.us-east-1.amazonaws.com/prod/estaciones';
    let _centerLat = 39.47, _centerLon = -0.376;

    async function geocodeCity(city) {
      // Nominatim se llama desde el navegador (no desde Lambda) para evitar bloqueos
      const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(city)}&format=json&limit=1`;
      const res = await fetch(url, { headers: { 'Accept-Language': 'es' } });
      const data = await res.json();
      if (!data.length) throw new Error(`Ciudad "${city}" no encontrada.`);
      return { lat: parseFloat(data[0].lat), lon: parseFloat(data[0].lon), display: data[0].display_name };
    }

    async function fetchData() {
      const btn       = document.querySelector('.btn-refresh');
      const btnSearch = document.getElementById('btn-search');
      if (btn) btn.disabled = true;
      if (btnSearch) btnSearch.disabled = true;

      const city     = document.getElementById('input-city')?.value.trim() || 'Valencia';
      const distance = document.getElementById('input-distance')?.value || '10';
      const maxres   = document.getElementById('input-max')?.value || '30';

      document.getElementById('main').innerHTML = `
        <div class="loader-wrap">
          <div class="loader"></div>
          <div class="loader-text">Geocodificando ${city}…</div>
        </div>`;

      try {
        // PASO 1: geocodificar desde el navegador
        const geo = await geocodeCity(city);
        _centerLat = geo.lat;
        _centerLon = geo.lon;

        const tag = document.getElementById('city-tag');
        if (tag) { tag.textContent = '📍 ' + geo.display; tag.style.display = 'block'; }

        document.getElementById('main').innerHTML = `
          <div class="loader-wrap">
            <div class="loader"></div>
            <div class="loader-text">Buscando estaciones…</div>
          </div>`;

        // PASO 2: llamar a la Lambda con coordenadas
        const url = `${API_BASE}?lat=${geo.lat}&lon=${geo.lon}&distance=${distance}&maxresults=${maxres}`;
        const res = await fetch(url);
        const envelope = await res.json();

        if (envelope.error) throw new Error(envelope.error);

        const stations = envelope.data;
        if (!stations || !Array.isArray(stations)) throw new Error('Sin datos para esta ubicación.');

        renderStations(stations);

      } catch (err) {
        console.error('ERROR:', err);
        document.getElementById('main').innerHTML = `
          <div class="error-wrap">
            <div class="error-code">ERR</div>
            <div class="error-msg">${err.message}</div>
          </div>`;
      }

      if (btn) btn.disabled = false;
      if (btnSearch) btnSearch.disabled = false;
    }

    function renderStations(stations) {
      // Stats
      document.getElementById('controls').style.display = 'flex';
      document.getElementById('stat-total').textContent = stations.length;
      const operational = stations.filter(s => s.StatusType?.IsOperational).length;
      document.getElementById('stat-op').textContent = operational;
      const totalConn = stations.reduce((acc, s) => {
        return acc + (s.Connections || []).reduce((a, c) => a + (c.Quantity || 1), 0);
      }, 0);
      document.getElementById('stat-conn').textContent = totalConn;

      // Cards
      const grid = document.createElement('div');
      grid.className = 'grid';

      stations.forEach((s, i) => {
        const addr = s.AddressInfo || {};
        const op = s.OperatorInfo?.Title || 'Desconocido';
        const isOp = s.StatusType?.IsOperational;
        const usageType = s.UsageType?.Title || '—';
        const conns = s.Connections || [];
        const totalPoints = s.NumberOfPoints || '—';

        const connItems = conns.map(c => `
          <div class="conn-item">
            <span class="conn-dot"></span>
            <span>${c.ConnectionType?.Title || '—'} ×${c.Quantity || 1}</span>
            <span class="conn-power">${c.PowerKW ? c.PowerKW + ' kW' : ''}</span>
          </div>`).join('');

        const statusBadge = isOp
          ? '<span class="badge badge-green">Operativa</span>'
          : '<span class="badge badge-red">Fuera de servicio</span>';

        const usageBadge = usageType.toLowerCase().includes('public')
          ? '<span class="badge badge-blue">Público</span>'
          : '<span class="badge badge-red">Membresía</span>';

        const card = document.createElement('div');
        card.className = 'card';
        card.style.animationDelay = `${i * 60}ms`;
        card.innerHTML = `
          <div class="card-index">${String(i + 1).padStart(2,'0')}</div>
          <div class="card-operator">${op}</div>
          <div class="card-title">${addr.Title || 'Sin nombre'}</div>
          <div class="card-address">${addr.AddressLine1 || ''}, ${addr.Town || ''}, ${addr.StateOrProvince || ''} ${addr.Postcode || ''}</div>
          <div class="card-divider"></div>
          <div class="card-row">
            <span class="card-label">Estado</span>
            <span>${statusBadge}</span>
          </div>
          <div class="card-row">
            <span class="card-label">Acceso</span>
            <span>${usageBadge}</span>
          </div>
          <div class="card-row">
            <span class="card-label">Puntos totales</span>
            <span class="card-value">${totalPoints}</span>
          </div>
          <div class="card-row">
            <span class="card-label">Coordenadas</span>
            <span class="card-value" style="font-family:'DM Mono',monospace;font-size:0.7rem;color:var(--muted)">
              ${addr.Latitude ? addr.Latitude.toFixed(4) : '—'}, ${addr.Longitude ? addr.Longitude.toFixed(4) : '—'}
            </span>
          </div>
          ${conns.length ? `<div class="card-divider" style="margin-top:16px"></div><div class="connections">${connItems}</div>` : ''}
        `;
        grid.appendChild(card);
      });

      document.getElementById('main').innerHTML = '';
      document.getElementById('main').appendChild(grid);

      initMap(stations);

      // Footer timestamp
      document.getElementById('footer-time').textContent =
        'ÚLTIMA ACTUALIZACIÓN: ' + new Date().toLocaleString('es-ES', { hour12: false });
    }

    // --- TABS ---
    function switchTab(name) {
      document.querySelectorAll('.tab-btn').forEach((b, i) => {
        b.classList.toggle('active', (i === 0 && name === 'cards') || (i === 1 && name === 'map'));
      });
      document.getElementById('tab-cards').classList.toggle('active', name === 'cards');
      document.getElementById('tab-map').classList.toggle('active', name === 'map');
      if (name === 'map' && window._map) setTimeout(() => window._map.invalidateSize(), 100);
    }

    // --- MAPA ---
    function initMap(stations) {
      if (window._map) { window._map.remove(); window._map = null; }

      const map = L.map('map').setView([_centerLat, _centerLon], 13);
      window._map = map;

      L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '© OpenStreetMap © CARTO', subdomains: 'abcd', maxZoom: 19
      }).addTo(map);

      const distKm = parseFloat(document.getElementById('input-distance')?.value || 10);
      L.circle([_centerLat, _centerLon], {
        radius: distKm * 1000, color: '#00e5ff', fillColor: '#00e5ff',
        fillOpacity: 0.04, weight: 1, dashArray: '6'
      }).addTo(map);

      const icon = L.divIcon({
        className: '',
        html: `<div style="background:#00e5ff;border:2px solid #080c10;border-radius:50%;width:12px;height:12px;box-shadow:0 0 10px #00e5ff,0 0 20px rgba(0,229,255,0.4);"></div>`,
        iconSize: [12,12], iconAnchor: [6,6]
      });

      const bounds = [];
      stations.forEach(s => {
        const addr = s.AddressInfo || {};
        if (!addr.Latitude || !addr.Longitude) return;
        const operador   = s.OperatorInfo?.Title || 'Desconocido';
        const estado     = s.StatusType?.IsOperational ? 'OPERATIVA' : 'FUERA DE SERVICIO';
        const puntos     = s.NumberOfPoints || '—';
        const conexiones = (s.Connections || [])
          .map(c => `${c.ConnectionType?.Title || '—'} — ${c.PowerKW || '?'} kW × ${c.Quantity || 1}`)
          .join('<br>');
        const popup = `
          <div class="popup-title">${addr.Title || 'Sin nombre'}</div>
          <div class="popup-badge">${estado}</div><br>
          <b>Dirección:</b> ${addr.AddressLine1 || ''}, ${addr.Town || ''}<br>
          <b>Operador:</b> ${operador}<br>
          <b>Puntos:</b> ${puntos}<br>
          ${conexiones ? `<b>Conectores:</b><br>${conexiones}` : ''}`;
        L.marker([addr.Latitude, addr.Longitude], { icon }).addTo(map).bindPopup(popup, { maxWidth: 280 });
        bounds.push([addr.Latitude, addr.Longitude]);
      });

      if (bounds.length > 0) map.fitBounds(bounds, { padding: [40, 40] });
    }

    document.getElementById('input-city')?.addEventListener('keydown', e => {
      if (e.key === 'Enter') fetchData();
    });

    fetchData();
  </script>
</body>
</html>
"""


def lambda_handler(event, context):
    path = event.get("path", "/")

    # CORS preflight
    if event.get("httpMethod") == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type"
            },
            "body": ""
        }

    # Ruta /prod/estaciones/web → devuelve el HTML
    if path.endswith("/web"):
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "text/html; charset=utf-8",
                "Access-Control-Allow-Origin": "*"
            },
            "body": HTML
        }

    # Cualquier otra ruta → 404
    return {
        "statusCode": 404,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"error": "Ruta no encontrada. Usa /estaciones/web para la interfaz."})
    }