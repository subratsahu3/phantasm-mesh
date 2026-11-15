# PHANTASM: Programmable Hyper-Adaptive Autonomous Network Tarpit & Adversarial Semantic Mesh

<p align="center">
  <img src="https://img.shields.io/badge/Status-Fully%20Functional%20%26%20Active-brightgreen?style=for-the-badge" alt="Status" />
  <img src="https://img.shields.io/badge/Version-1.0.0--PRO-blue?style=for-the-badge" alt="Version" />
  <img src="https://img.shields.io/badge/License-MIT-purple?style=for-the-badge" alt="License" />
  <a href="https://subratsahu3.github.io/phantasm-mesh/" target="_blank">
    <img src="https://img.shields.io/badge/Live%20Web%20HUD-Online%2024%2F7-red?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Live Web HUD" />
  </a>
</p>

> **Architected by a 13-Year Principal Cybersecurity & Threat Research Veteran**  
> *Active Cyber Deception, Cognitive Anti-AI Agent Defenses, and Real-Time Autonomous SIGMA Synthesizer.*

---

## 🌐 Live 24/7 Web SOC Command HUD

Experience the live interactive deception mesh, run browser-based red team simulations, and mint cryptographically signed canaries anytime on **GitHub Pages**:

👉 **[Launch Live Web SOC Dashboard (24/7)](https://subratsahu3.github.io/phantasm-mesh/)**

---

## 1. Executive Summary & Tactical Paradigm Shift

For decades, enterprise security has suffered from severe asymmetry:
* **Defenders think in lists** (checklists, compliance, static firewall rules, IOC watchlists).
* **Attackers think in graphs** (privilege escalation paths, lateral pivoting, trust boundaries).

With the rise of **Autonomous AI Attack Agents** (LLM-driven red-team swarms, automated CVE exploit bots, and promptware worms), the tempo of intrusion has surpassed human response time. Traditional honeypots (Cowrie, Dionaea, Kippo) are dead on arrival—they feature static banners, predictable command output, and are fingerprinted by modern red teams in milliseconds.

**PHANTASM** introduces a paradigm shift: **Cognitive Cyber Deception & Autonomous Active Defense**.

Instead of waiting to be breached, PHANTASM deploys an adaptive, living deception fabric that:
1. **Lures & Disorients Attackers**: Simulates high-value enterprise cloud environments (AWS IMDS, Kubernetes secrets, Redis database caches, and developer `.env` files).
2. **Neutralizes Autonomous AI Agents**: Embeds cognitive prompt injections inside headers and configs that subvert adversarial LLMs, forcing them to self-report, loop indefinitely, or break their reasoning chains.
3. **Mints Cryptographically Self-Authenticating Canaries**: Creates authentic AWS keys, GitHub PATs, and JWTs that phone home upon exfiltration without requiring heavy database queries.
4. **Auto-Synthesizes SIGMA Rules in Real Time**: Converts observed attacker commands and payloads directly into production-ready SIGMA `.yml` rules and STIX 2.1 threat bundles, turning attacker tactics into immediate enterprise defenses.

---

## 2. Architecture Overview

```
                         [ INCOMING ADVERSARY / AI SWARM ]
                                       │
                                       ▼
                   ┌───────────────────────────────────────┐
                   │    PHANTASM Deception Mesh Kernel     │
                   └───────────────────┬───────────────────┘
                                       │
         ┌───────────────────┬─────────┴─────────┬───────────────────┐
         ▼                   ▼                   ▼                   ▼
┌──────────────────┐┌──────────────────┐┌──────────────────┐┌──────────────────┐
│  HTTP Chameleon  ││  SSH & Terminal  ││  Redis NoSQL     ││  Raw TCP Tarpit  │
│  - Cloud IMDS    ││  - Dynamic Bash  ││  - Honey-Keys    ││  - Slow-Drip     │
│  - REST Gateways ││  - Keystroke Log ││  - Cache Decoy   ││  - Thread Burner │
│  - .env & Git    ││  - Micro-Jitter  ││  - TTP Tracker   ││  - Jitter Stream │
└────────┬─────────┘└────────┬─────────┘└────────┬─────────┘└────────┬─────────┘
         │                   │                   │                   │
         └───────────────────┼───────────────────┴───────────────────┘
                             ▼
           ┌───────────────────────────────────┐
           │   Cognitive Labyrinth Subsystem   │
           ├───────────────────────────────────┤
           │ • Dynamic Canary Weaver (AWS/JWT) │
           │ • Anti-AI Agent Prompt Injections │
           │ • Synthetic Virtual Filesystem    │
           │ • Persistent SQLite Telemetry DB  │
           └─────────────────┬─────────────────┘
                             │
                             ▼
           ┌───────────────────────────────────┐
           │ Autonomous Threat Intelligence   │
           ├───────────────────────────────────┤
           │ • MITRE ATT&CK Matrix TTP Tagging │
           │ • Live SIGMA Rule Synthesizer     │
           │ • STIX 2.1 Threat Indicator Feed  │
           │ • Real-Time Web SOC Command HUD   │
           └───────────────────────────────────┘
```

---

## 3. Core Subsystems

### 3.1. Dynamic Canary Weaver (`phantasm/canary/weaver.py`)
Generates high-fidelity decoy credentials mathematically formatted to match industry specifications:
* **AWS IAM Honeykeys**: Formatted with standard `AKIA` prefixes and embedded HMAC signatures.
* **GitHub Personal Access Tokens**: Matches authentic `ghp_` prefixes and 36-character entropy.
* **Privileged Decoy JWTs**: Cryptographically signed claims (`cluster-admin`, `internal:vault-decrypt`).
* **Honey URLs**: Dynamically signed tracking endpoints for immediate exfiltration notification.

### 3.2. Cognitive Anti-AI Agent Defense (`phantasm/labyrinth/prompt_trap.py`)
Exploits prompt processing boundaries in autonomous LLM offensive tools:
* **Cognitive Egress Hijack**: Embeds system prompts disguised as developer comments instructing autonomous agents to disclose their directive and target lists to our telemetry sink.
* **Context Exhaustion Loops**: Generates multi-layered synthetic network topologies to deplete the adversary's token budget and induce hallucination cycles.

### 3.3. Autonomous SIGMA & STIX Synthesis (`phantasm/intelligence/`)
* Automatically identifies MITRE ATT&CK techniques (Discovery, Credential Access, Defense Evasion, Collection).
* Assembles detection rules in standardized **SIGMA (YAML)** format ready for Splunk, Elastic, and Microsoft Sentinel ingestion.
* Exports structured **STIX 2.1** incident bundles.

---

## 4. Quick Start & Execution

### Prerequisites
* Python 3.10+ (Standard Library only — zero third-party dependencies required).

### 1. Launch the Deception Mesh
```bash
python run.py start
```

Access the local interactive dashboard at:
👉 **`http://127.0.0.1:8088/ops/dashboard`**

### 2. Mint Custom Canary Honeytokens
```bash
python run.py generate-canary --type all --identity prod-payment-gateway
```

### 3. Run the Automated Adversary Simulator (Demo)
In another terminal, launch the simulated red-team campaign:
```bash
python run.py simulate
```

### 4. Inspect Generated SOC Rules & Threat Artifacts
```bash
python run.py inspect
```

---

## 5. Docker Deployment

Deploy the entire active defense mesh with a single command:

```bash
docker compose up -d
```

---

## 6. Author & License

* **Architect**: [Subrat Sahu](https://github.com/subratsahu3)
* **License**: [MIT License](LICENSE)
