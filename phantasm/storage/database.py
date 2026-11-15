"""
Persistent SQLite Storage & Threat Telemetry Repository for PHANTASM.
Maintains state, session audit logs, MITRE mappings, and canary triggers.
"""

import sqlite3
import time
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

class TelemetryDatabase:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                remote_ip TEXT,
                remote_port INTEGER,
                protocol TEXT,
                user_agent TEXT,
                authenticated_user TEXT,
                start_time REAL,
                last_seen REAL,
                threat_score INTEGER,
                status TEXT
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS commands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                timestamp REAL,
                protocol TEXT,
                command TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions (session_id)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS mitre_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                timestamp REAL,
                tactic TEXT,
                technique_id TEXT,
                technique_name TEXT,
                payload TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions (session_id)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS canary_hits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                timestamp REAL,
                token TEXT,
                token_type TEXT,
                payload TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions (session_id)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompt_trap_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                timestamp REAL,
                remote_ip TEXT,
                agent_data TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions (session_id)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS sigma_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                timestamp REAL,
                technique_name TEXT,
                file_path TEXT,
                rule_content TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions (session_id)
            );
            """)
            conn.commit()

    def upsert_session(self, session_data: Dict[str, Any]):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO sessions (
                session_id, remote_ip, remote_port, protocol, user_agent,
                authenticated_user, start_time, last_seen, threat_score, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET
                last_seen = excluded.last_seen,
                threat_score = excluded.threat_score,
                authenticated_user = coalesce(excluded.authenticated_user, sessions.authenticated_user),
                status = excluded.status;
            """, (
                session_data["session_id"],
                session_data.get("remote_ip", "0.0.0.0"),
                session_data.get("remote_port", 0),
                session_data.get("protocol", "UNKNOWN"),
                session_data.get("user_agent", "Unknown"),
                session_data.get("authenticated_user"),
                session_data.get("start_time", time.time()),
                session_data.get("last_seen", time.time()),
                session_data.get("threat_score", 10),
                session_data.get("status", "ACTIVE")
            ))
            conn.commit()

    def record_command(self, session_id: str, protocol: str, command: str):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO commands (session_id, timestamp, protocol, command)
            VALUES (?, ?, ?, ?);
            """, (session_id, time.time(), protocol, command))
            conn.commit()

    def record_mitre_event(self, session_id: str, tactic: str, technique_id: str, technique_name: str, payload: str):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO mitre_events (session_id, timestamp, tactic, technique_id, technique_name, payload)
            VALUES (?, ?, ?, ?, ?, ?);
            """, (session_id, time.time(), tactic, technique_id, technique_name, payload))
            conn.commit()

    def record_canary_hit(self, session_id: str, token: str, token_type: str, payload: str):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO canary_hits (session_id, timestamp, token, token_type, payload)
            VALUES (?, ?, ?, ?, ?);
            """, (session_id, time.time(), token, token_type, payload))
            conn.commit()

    def record_prompt_trap(self, session_id: str, remote_ip: str, agent_data: Dict[str, Any]):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO prompt_trap_events (session_id, timestamp, remote_ip, agent_data)
            VALUES (?, ?, ?, ?);
            """, (session_id, time.time(), remote_ip, json.dumps(agent_data)))
            conn.commit()

    def record_sigma_rule(self, session_id: str, technique_name: str, file_path: str, rule_content: str):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO sigma_rules (session_id, timestamp, technique_name, file_path, rule_content)
            VALUES (?, ?, ?, ?, ?);
            """, (session_id, time.time(), technique_name, file_path, rule_content))
            conn.commit()

    def get_dashboard_metrics(self) -> Dict[str, Any]:
        with self._get_conn() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM sessions;")
            total_sessions = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM sessions WHERE threat_score >= 70;")
            high_threat_sessions = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM canary_hits;")
            total_canary_hits = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM prompt_trap_events;")
            total_ai_trapped = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM sigma_rules;")
            total_sigma_rules = cursor.fetchone()[0]

            cursor.execute("""
                SELECT technique_id, technique_name, tactic, COUNT(*) as count
                FROM mitre_events
                GROUP BY technique_id, technique_name, tactic
                ORDER BY count DESC
                LIMIT 10;
            """)
            top_mitre = [dict(row) for row in cursor.fetchall()]

            cursor.execute("""
                SELECT s.session_id, s.remote_ip, s.protocol, s.threat_score, s.last_seen, s.status,
                       (SELECT COUNT(*) FROM commands c WHERE c.session_id = s.session_id) as cmd_count,
                       (SELECT COUNT(*) FROM mitre_events m WHERE m.session_id = s.session_id) as mitre_count
                FROM sessions s
                ORDER BY s.last_seen DESC
                LIMIT 15;
            """)
            recent_sessions = [dict(row) for row in cursor.fetchall()]

            cursor.execute("""
                SELECT c.timestamp, c.session_id, s.remote_ip, c.protocol, c.command
                FROM commands c
                LEFT JOIN sessions s ON c.session_id = s.session_id
                ORDER BY c.timestamp DESC
                LIMIT 25;
            """)
            recent_commands = [dict(row) for row in cursor.fetchall()]

            return {
                "total_sessions": total_sessions,
                "high_threat_sessions": high_threat_sessions,
                "total_canary_hits": total_canary_hits,
                "total_ai_trapped": total_ai_trapped,
                "total_sigma_rules": total_sigma_rules,
                "top_mitre": top_mitre,
                "recent_sessions": recent_sessions,
                "recent_commands": recent_commands
            }
