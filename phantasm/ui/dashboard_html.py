"""
Tactical Web Dashboard & SOC Visualizer for PHANTASM.
Zero-dependency, dark-mode, high-density cyber defense telemetry interface.
"""

def render_dashboard_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PHANTASM // Autonomous Active Defense Mesh HUD</title>
    <style>
        :root {
            --bg-base: #0a0c10;
            --bg-card: #12161f;
            --bg-card-hover: #171d28;
            --border: #232a38;
            --text-main: #e6edf3;
            --text-muted: #8b949e;
            --accent-cyan: #58a6ff;
            --accent-green: #3fb950;
            --accent-yellow: #d29922;
            --accent-red: #f85149;
            --accent-purple: #bc8cff;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace; }
        body { background: var(--bg-base); color: var(--text-main); padding: 24px; }
        
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--border);
            padding-bottom: 16px;
            margin-bottom: 24px;
        }
        .title-block { display: flex; align-items: center; gap: 14px; }
        .logo-badge {
            background: rgba(88, 166, 255, 0.15);
            border: 1px solid var(--accent-cyan);
            color: var(--accent-cyan);
            padding: 6px 12px;
            border-radius: 4px;
            font-weight: 700;
            letter-spacing: 1px;
            font-size: 13px;
        }
        h1 { font-size: 22px; font-weight: 700; letter-spacing: 0.5px; }
        .status-pill {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
            color: var(--accent-green);
        }
        .pulse-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: var(--accent-green);
            box-shadow: 0 0 10px var(--accent-green);
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.4; }
        }

        /* KPI Grid */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .kpi-card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 16px;
            position: relative;
        }
        .kpi-label { font-size: 11px; text-transform: uppercase; color: var(--text-muted); letter-spacing: 1px; margin-bottom: 8px; }
        .kpi-val { font-size: 28px; font-weight: 700; }
        .kpi-card.cyan .kpi-val { color: var(--accent-cyan); }
        .kpi-card.red .kpi-val { color: var(--accent-red); }
        .kpi-card.purple .kpi-val { color: var(--accent-purple); }
        .kpi-card.green .kpi-val { color: var(--accent-green); }
        .kpi-card.yellow .kpi-val { color: var(--accent-yellow); }

        /* Main Layout */
        .layout-grid {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 24px;
        }
        @media (max-width: 1024px) { .layout-grid { grid-template-columns: 1fr; } }

        .panel {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 24px;
        }
        .panel-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
            border-bottom: 1px solid var(--border);
            padding-bottom: 12px;
        }
        .panel-title { font-size: 15px; font-weight: 600; letter-spacing: 0.5px; }

        /* Tables & Feeds */
        table { width: 100%; border-collapse: collapse; font-size: 13px; }
        th { text-align: left; padding: 10px; color: var(--text-muted); border-bottom: 1px solid var(--border); font-size: 11px; text-transform: uppercase; }
        td { padding: 10px; border-bottom: 1px solid rgba(255,255,255,0.03); }
        tr:hover { background: var(--bg-card-hover); }

        .badge {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
        }
        .badge.red { background: rgba(248,81,73,0.15); color: var(--accent-red); border: 1px solid rgba(248,81,73,0.3); }
        .badge.yellow { background: rgba(210,153,34,0.15); color: var(--accent-yellow); border: 1px solid rgba(210,153,34,0.3); }
        .badge.cyan { background: rgba(88,166,255,0.15); color: var(--accent-cyan); border: 1px solid rgba(88,166,255,0.3); }
        .badge.purple { background: rgba(188,140,255,0.15); color: var(--accent-purple); border: 1px solid rgba(188,140,255,0.3); }
        .badge.green { background: rgba(63,185,80,0.15); color: var(--accent-green); border: 1px solid rgba(63,185,80,0.3); }

        /* Canary Studio */
        .canary-form { display: flex; flex-direction: column; gap: 12px; }
        select, input, button {
            background: var(--bg-base);
            border: 1px solid var(--border);
            color: var(--text-main);
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 13px;
        }
        button.action-btn {
            background: #238636;
            color: white;
            border: none;
            font-weight: 600;
            cursor: pointer;
            transition: 0.2s;
        }
        button.action-btn:hover { background: #2ea043; }
        .result-box {
            background: var(--bg-base);
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 10px;
            font-size: 12px;
            word-break: break-all;
            margin-top: 10px;
            display: none;
        }

        .code-box {
            background: #05070a;
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 10px;
            font-family: monospace;
            font-size: 12px;
            color: #79c0ff;
            max-height: 200px;
            overflow-y: auto;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="title-block">
            <span class="logo-badge">PHANTASM // C2 DEFENSE</span>
            <h1>Autonomous Active Defense & Deception Mesh</h1>
        </div>
        <div class="status-pill">
            <div class="pulse-dot"></div>
            <span>MESH ACTIVE // 3 PROTOCOL DECOYS ONLINE</span>
        </div>
    </div>

    <!-- Top KPI Grid -->
    <div class="kpi-grid">
        <div class="kpi-card cyan">
            <div class="kpi-label">Total Infiltrator Sessions</div>
            <div class="kpi-val" id="metric-sessions">0</div>
        </div>
        <div class="kpi-card red">
            <div class="kpi-label">High-Threat Adversaries (&ge;70)</div>
            <div class="kpi-val" id="metric-threat">0</div>
        </div>
        <div class="kpi-card purple">
            <div class="kpi-label">AI Agent Traps Tripped</div>
            <div class="kpi-val" id="metric-ai">0</div>
        </div>
        <div class="kpi-card yellow">
            <div class="kpi-label">Canary Tokens Triggered</div>
            <div class="kpi-val" id="metric-canary">0</div>
        </div>
        <div class="kpi-card green">
            <div class="kpi-label">Synthesized SIGMA Rules</div>
            <div class="kpi-val" id="metric-sigma">0</div>
        </div>
    </div>

    <div class="layout-grid">
        <!-- Left Column: Intercept Feed & MITRE ATT&CK Matrix -->
        <div>
            <!-- Live Adversary Command & Payload Feed -->
            <div class="panel">
                <div class="panel-header">
                    <div class="panel-title">⚡ Real-Time Adversary Intercept Stream</div>
                    <span class="badge cyan">LIVE TAIL</span>
                </div>
                <table>
                    <thead>
                        <tr>
                            <th>Time</th>
                            <th>Actor IP</th>
                            <th>Protocol</th>
                            <th>Intercepted Command / Payload</th>
                        </tr>
                    </thead>
                    <tbody id="intercept-feed">
                        <tr><td colspan="4" style="text-align: center; color: var(--text-muted);">Listening on deception mesh...</td></tr>
                    </tbody>
                </table>
            </div>

            <!-- MITRE ATT&CK Behavioral Heatmap -->
            <div class="panel">
                <div class="panel-header">
                    <div class="panel-title">🎯 MITRE ATT&CK Matrix Detections</div>
                    <span class="badge yellow">ENTERPRISE MATRIX</span>
                </div>
                <table>
                    <thead>
                        <tr>
                            <th>Technique ID</th>
                            <th>Technique Name</th>
                            <th>Tactic</th>
                            <th>Events</th>
                        </tr>
                    </thead>
                    <tbody id="mitre-table">
                        <tr><td colspan="4" style="text-align: center; color: var(--text-muted);">Awaiting threat telemetry...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <!-- Right Column: Canary Factory & Active Sessions -->
        <div>
            <!-- One-Click Canary Factory -->
            <div class="panel">
                <div class="panel-header">
                    <div class="panel-title">🛠️ Cryptographic Canary Factory</div>
                    <span class="badge green">SELF-SIGNING</span>
                </div>
                <div class="canary-form">
                    <label style="font-size: 12px; color: var(--text-muted);">Honeytoken Specification</label>
                    <select id="canary-type">
                        <option value="aws">AWS IAM Access Key (AKIA...)</option>
                        <option value="jwt">Privileged Decoy JWT (cluster-admin)</option>
                        <option value="github">GitHub Personal Access Token (ghp_...)</option>
                        <option value="url">Dynamic Honey Exfiltration URL</option>
                    </select>
                    <input type="text" id="canary-identity" placeholder="Identity Tag (e.g. prod-vault-admin)" value="prod-vault-admin">
                    <button class="action-btn" onclick="mintCanary()">Mint Verifiable Token</button>
                    
                    <div id="canary-result" class="result-box">
                        <div style="font-weight: 600; margin-bottom: 4px; color: var(--accent-green);">[+] Canary Token Ready:</div>
                        <div id="canary-token-text" class="code-box"></div>
                    </div>
                </div>
            </div>

            <!-- Active Sessions & Threat Ratings -->
            <div class="panel">
                <div class="panel-header">
                    <div class="panel-title">🛡️ Tracked Adversary Sessions</div>
                    <span class="badge purple">BEHAVIORAL PROFILING</span>
                </div>
                <table>
                    <thead>
                        <tr>
                            <th>IP</th>
                            <th>Protocol</th>
                            <th>Threat Score</th>
                        </tr>
                    </thead>
                    <tbody id="sessions-table">
                        <tr><td colspan="3" style="text-align: center; color: var(--text-muted);">No active adversaries.</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <script>
        async function fetchMetrics() {
            try {
                const res = await fetch('/api/metrics');
                if (!res.ok) return;
                const data = await res.json();

                // Update KPIs
                document.getElementById('metric-sessions').innerText = data.total_sessions || 0;
                document.getElementById('metric-threat').innerText = data.high_threat_sessions || 0;
                document.getElementById('metric-ai').innerText = data.total_ai_trapped || 0;
                document.getElementById('metric-canary').innerText = data.total_canary_hits || 0;
                document.getElementById('metric-sigma').innerText = data.total_sigma_rules || 0;

                // Update Intercept Feed
                if (data.recent_commands && data.recent_commands.length > 0) {
                    const tbody = document.getElementById('intercept-feed');
                    tbody.innerHTML = data.recent_commands.map(cmd => {
                        const date = new Date(cmd.timestamp * 1000).toLocaleTimeString();
                        return `<tr>
                            <td style="color: var(--text-muted);">${date}</td>
                            <td><strong style="color: var(--accent-cyan);">${cmd.remote_ip || '127.0.0.1'}</strong></td>
                            <td><span class="badge ${cmd.protocol.includes('SSH') ? 'yellow' : (cmd.protocol.includes('REDIS') ? 'purple' : 'cyan')}">${cmd.protocol}</span></td>
                            <td><code style="color: #7ee787;">${cmd.command.replace(/</g, '&lt;')}</code></td>
                        </tr>`;
                    }).join('');
                }

                // Update MITRE Table
                if (data.top_mitre && data.top_mitre.length > 0) {
                    const tbody = document.getElementById('mitre-table');
                    tbody.innerHTML = data.top_mitre.map(m => `<tr>
                        <td><span class="badge yellow">${m.technique_id}</span></td>
                        <td><strong>${m.technique_name}</strong></td>
                        <td style="color: var(--text-muted);">${m.tactic}</td>
                        <td><span class="badge red">${m.count} hits</span></td>
                    </tr>`).join('');
                }

                // Update Sessions Table
                if (data.recent_sessions && data.recent_sessions.length > 0) {
                    const tbody = document.getElementById('sessions-table');
                    tbody.innerHTML = data.recent_sessions.map(s => {
                        const scoreColor = s.threat_score >= 70 ? 'red' : (s.threat_score >= 40 ? 'yellow' : 'green');
                        return `<tr>
                            <td><strong>${s.remote_ip}</strong></td>
                            <td><span class="badge cyan">${s.protocol}</span></td>
                            <td><span class="badge ${scoreColor}">${s.threat_score} / 100</span></td>
                        </tr>`;
                    }).join('');
                }
            } catch (e) {
                console.error("Telemetry sync error:", e);
            }
        }

        async function mintCanary() {
            const type = document.getElementById('canary-type').value;
            const identity = document.getElementById('canary-identity').value;
            const res = await fetch(`/api/canary/mint?type=${type}&identity=${encodeURIComponent(identity)}`);
            const data = await res.json();

            const box = document.getElementById('canary-result');
            const txt = document.getElementById('canary-token-text');
            box.style.display = 'block';
            txt.innerText = JSON.stringify(data, null, 2);
        }

        // Poll every 2.5 seconds
        setInterval(fetchMetrics, 2500);
        fetchMetrics();
    </script>
</body>
</html>"""
