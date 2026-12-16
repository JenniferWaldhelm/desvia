/* Caixa "Em que dia passa a coleta na sua rua?": acha o setor da coleta comum e da seletiva pelo ponto
   (localização do celular ou toque no mapa). Os setores vêm do mapa oficial da prefeitura (setores.geojson). */
(function () {
  var box = document.getElementById('dia-coleta');
  if (!box) return;
  var res = document.getElementById('dc-res'), mapaEl = document.getElementById('dc-mapa');
  var SET = null, mapa = null, pino = null, achados = [], destaque = null;
  var COR = { comum: '#6B7280', seletiva: '#2E8B57' };
  var NOMES = { '2ª': 'segunda', '3ª': 'terça', '4ª': 'quarta', '5ª': 'quinta', '6ª': 'sexta', 'sábado': 'sábado' };
  function dias(t) {
    var p = t.replace(/\s+e\s+/g, ', ').split(/,\s*/).map(function (d) { d = d.trim(); return NOMES[d.toLowerCase()] || NOMES[d] || d; });
    return p.length > 1 ? p.slice(0, -1).join(', ') + ' e ' + p[p.length - 1] : p[0];
  }
  function dentro(x, y, anel) {
    var ok = false;
    for (var i = 0, j = anel.length - 1; i < anel.length; j = i++) {
      var xi = anel[i][0], yi = anel[i][1], xj = anel[j][0], yj = anel[j][1];
      if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / (yj - yi) + xi)) ok = !ok;
    }
    return ok;
  }
  // distância em metros do ponto até a borda do polígono (o mapa da prefeitura deixa frestas nas ruas entre setores)
  function distBorda(lat, lng, anel) {
    var kx = 111320 * Math.cos(lat * Math.PI / 180), ky = 110540, min = Infinity;
    for (var i = 0, j = anel.length - 1; i < anel.length; j = i++) {
      var ax = (anel[j][0] - lng) * kx, ay = (anel[j][1] - lat) * ky, bx = (anel[i][0] - lng) * kx, by = (anel[i][1] - lat) * ky;
      var dx = bx - ax, dy = by - ay, t = (dx || dy) ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy))) : 0;
      min = Math.min(min, Math.hypot(ax + t * dx, ay + t * dy));
    }
    return min;
  }
  function acha(lat, lng) {
    var out = { comum: [], seletiva: [] }, perto = { comum: null, seletiva: null };
    achados = [];
    SET.features.forEach(function (f) {
      var g = f.geometry, polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates, t = f.properties.tipo;
      // dentro do anel externo e fora dos buracos (em Londrina um setor noturno fica encaixado dentro de outro)
      if (polys.some(function (p) { return dentro(lng, lat, p[0]) && !p.slice(1).some(function (b) { return dentro(lng, lat, b); }); })) { out[t].push(f.properties); achados.push(f); }
      else polys.forEach(function (p) { var d = distBorda(lat, lng, p[0]); if (d < 80 && (!perto[t] || d < perto[t].d)) perto[t] = { d: d, p: f.properties, f: f }; });
    });
    ['comum', 'seletiva'].forEach(function (t) { if (!out[t].length && perto[t]) { out[t].push(perto[t].p); achados.push(perto[t].f); } });
    return out;
  }
  function linha(lista, rotulo) {
    if (!lista.length) return '<p><b>' + rotulo + ':</b> não achamos este ponto nos setores do mapa da prefeitura. Confirme o dia com a prefeitura ou com os vizinhos.</p>';
    var vistos = {};
    return lista.filter(function (p) { var k = p.dias + p.turno + (p.horario || '') + (p.cooperativa || ''); if (vistos[k]) return false; return (vistos[k] = true); })
      .map(function (p) {
        var quando = [p.turno, p.horario].filter(Boolean).join(', ');
        var txt = '<p><b>' + rotulo + ':</b> ' + dias(p.dias) + (quando ? ' (' + quando + ')' : '') + '.';
        if (p.cooperativa) txt += ' Quem recolhe: ' + esc(p.cooperativa) + (p.telefone ? ', ' + fones(p.telefone) : '') + '.';
        return txt + '</p>';
      }).join('');
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  // "(43) 3341-0398 / (43) 99640-1433" vira links de ligar
  function fones(t) {
    return t.split('/').map(function (n) {
      n = n.trim(); var d = n.replace(/\D/g, '');
      return d.length >= 10 ? '<a href="tel:+55' + d + '">' + esc(n) + '</a>' : esc(n);
    }).join(' ou ');
  }
  function mostra(lat, lng) {
    var r = acha(lat, lng);
    // cidade sem o mapa de um dos tipos (ex.: Apucarana só tem a coleta comum): manda para o link oficial
    var tem = function (t) { return SET.features.some(function (f) { return f.properties.tipo === t; }); };
    var sem = function (rotulo) { return '<p><b>' + rotulo + ':</b> ainda não temos o mapa dos setores. Veja o dia do seu bairro ' + (document.getElementById('seletiva-bairros') ? 'na lista logo abaixo' : 'no link oficial logo abaixo') + '.</p>'; };
    res.innerHTML = (tem('comum') ? linha(r.comum, 'Coleta comum (orgânico e rejeito)') : sem('Coleta comum (orgânico e rejeito)')) +
      (tem('seletiva') ? linha(r.seletiva, 'Coleta seletiva (recicláveis)') : sem('Coleta seletiva (recicláveis)')) +
      '<p class="nota">Coloque o lixo para fora pouco antes do horário da coleta. Se mora perto do limite de um setor, confirme com os vizinhos ou com a prefeitura.</p>';
    res.hidden = false;
    if (mapa) {
      if (pino) pino.setLatLng([lat, lng]); else pino = L.marker([lat, lng]).addTo(mapa);
      if (destaque) mapa.removeLayer(destaque);
      destaque = L.geoJSON({ type: 'FeatureCollection', features: achados }, { interactive: false, style: function (f) {
        return { color: COR[f.properties.tipo], weight: 3, fillOpacity: f.properties.tipo === 'seletiva' ? 0.25 : 0.08, dashArray: f.properties.tipo === 'comum' ? '6 4' : null }; } }).addTo(mapa);
      mapa.setView([lat, lng], 14);
    }
  }
  function carrega(cb) {
    if (SET) return cb();
    fetch(box.dataset.setores).then(function (r) { return r.json(); }).then(function (j) { SET = j; cb(); })
      .catch(function () { res.hidden = false; res.textContent = 'Não foi possível carregar o mapa dos setores. Tente de novo.'; });
  }
  function abreMapa() {
    if (mapa || !window.L) return;
    mapaEl.hidden = false;
    document.getElementById('dc-mapa-btn').hidden = true;
    mapa = L.map(mapaEl).setView([+box.dataset.lat, +box.dataset.lng], 13);
    var ruas = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© OpenStreetMap' }).addTo(mapa);
    var sat = L.layerGroup([
      L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19, attribution: 'Imagens © Esri' }),
      L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19 })
    ]);
    L.control.layers({ 'Mapa': ruas, 'Satélite': sat }, null, { position: 'topright', collapsed: false }).addTo(mapa);
    mapa.on('click', function (e) { carrega(function () { mostra(e.latlng.lat, e.latlng.lng); }); });
    carrega(function () {
      ['comum', 'seletiva'].forEach(function (t) {
        L.geoJSON({ type: 'FeatureCollection', features: SET.features.filter(function (f) { return f.properties.tipo === t; }) }, {
          interactive: false, style: { color: COR[t], weight: 1, fillOpacity: t === 'seletiva' ? 0.12 : 0, dashArray: t === 'comum' ? '4 4' : null } }).addTo(mapa);
      });
      var leg = L.control({ position: 'bottomleft' });
      leg.onAdd = function () { var d = L.DomUtil.create('div', 'dc-legenda');
        d.innerHTML = '<span class="l-sel"></span> setores da coleta seletiva<br><span class="l-com"></span> setores da coleta comum'; return d; };
      leg.addTo(mapa);
    });
  }
  function leaflet(cb) {
    if (window.L) return cb();
    var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'; document.head.appendChild(css);
    var s = document.createElement('script'); s.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'; s.onload = cb; document.head.appendChild(s);
  }
  document.getElementById('dc-gps').addEventListener('click', function () {
    if (!navigator.geolocation) { res.hidden = false; res.textContent = 'Seu navegador não informa a localização. Toque no mapa.'; return; }
    res.hidden = false; res.textContent = 'Procurando sua localização…';
    navigator.geolocation.getCurrentPosition(function (pos) {
      var la = pos.coords.latitude, lo = pos.coords.longitude;
      carrega(function () { mostra(la, lo); });          // a resposta não depende do mapa carregar
      leaflet(function () { abreMapa(); if (SET) mostra(la, lo); });
    }, function () { res.textContent = 'Não foi possível usar sua localização. Toque no seu endereço no mapa.'; leaflet(abreMapa); }, { enableHighAccuracy: true, timeout: 10000 });
  });
  document.getElementById('dc-mapa-btn').addEventListener('click', function () { leaflet(abreMapa); this.hidden = true; });
})();
