function drawHistory(hist) {
  const c = document.getElementById("trendCanvas");
  const ctx = c.getContext("2d");
  const w = c.width, h = c.height;
  ctx.fillStyle = "#05060b";
  ctx.fillRect(0, 0, w, h);

  const pts = [...hist].reverse();
  if (!pts.length) return;
  const step = w / Math.max(1, pts.length - 1);

  ctx.strokeStyle = "#f87171";
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  pts.forEach((p, idx) => {
    const x = idx * step;
    const y = h - 18 - (p.risk_score / 100) * (h - 36);
    if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  });
  ctx.stroke();

  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 1.8;
  ctx.beginPath();
  pts.forEach((p, idx) => {
    const x = idx * step;
    const y = h - 18 - (p.water_level_cm / 500) * (h - 36);
    if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  });
  ctx.stroke();
}

async function refresh() {
  const res = await fetch("/api/dashboard");
  const d = await res.json();
  const l = d.latest;
  document.getElementById("waterVal").textContent = `${l.water_level_cm} cm`;
  document.getElementById("floodSt").textContent = `Flood: ${l.flood_status}`;
  document.getElementById("rainVal").textContent = `${l.rainfall_mm_hr} mm/hr`;
  document.getElementById("rainSt").textContent = `Rain: ${l.rain_status}`;
  document.getElementById("quakeVal").textContent = `${l.vibration_mag}`;
  document.getElementById("quakeSt").textContent = `Seismic: ${l.quake_status}`;
  document.getElementById("riskVal").textContent = `${l.risk_score} / 100`;

  const ob = document.getElementById("overallBadge");
  ob.textContent = l.overall;
  ob.className = "badge " + (l.overall === "CRITICAL" ? "crit" : l.overall === "WARNING" ? "warn" : "ok");

  document.getElementById("warnList").innerHTML = d.warnings.map(w =>
    `<div class="warn-item"><strong>[${w.overall}]</strong> ${w.message} <small>(${w.timestamp})</small></div>`
  ).join("") || `<div class="sub">No active hazard warnings.</div>`;

  document.getElementById("histBody").innerHTML = d.history.map(r =>
    `<tr><td>${r.timestamp.slice(11, 19)}</td><td>${r.water_level_cm}cm</td><td>${r.rainfall_mm_hr}</td><td>${r.vibration_mag}</td><td>${r.risk_score}%</td></tr>`
  ).join("");
  drawHistory(d.history);
}

async function sim(scenario) {
  await fetch("/api/simulate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ scenario }) });
  await refresh();
}

async function clearWarnings() {
  await fetch("/api/clear", { method: "POST" });
  await refresh();
}

refresh();
