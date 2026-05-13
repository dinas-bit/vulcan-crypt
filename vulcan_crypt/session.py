"""Session management — save/resume cracking sessions."""
import json
import time
import logging
import hashlib
from typing import Dict, List, Optional
from pathlib import Path
from dataclasses import dataclass, asdict

logger = logging.getLogger("vulcan-crypt.session")

@dataclass
class SessionState:
    session_id: str
    hash_type: str
    attack_mode: str
    target_hashes: List[str]
    cracked: Dict[str, str]  # hash -> plaintext
    progress: Dict[str, int]
    started_at: float
    last_checkpoint: float
    total_attempts: int

class SessionManager:
    """Manage cracking sessions with save/resume capability."""

    def __init__(self, session_dir: str = "sessions/"):
        self.session_dir = Path(session_dir)
        self.session_dir.mkdir(parents=True, exist_ok=True)
        self.current: Optional[SessionState] = None

    def create(self, hash_type: str, attack_mode: str, target_hashes: List[str]) -> str:
        session_id = hashlib.sha256(f"{hash_type}:{time.time()}".encode()).hexdigest()[:12]
        self.current = SessionState(
            session_id=session_id, hash_type=hash_type, attack_mode=attack_mode,
            target_hashes=target_hashes, cracked={}, progress={},
            started_at=time.time(), last_checkpoint=time.time(), total_attempts=0,
        )
        logger.info(f"Session created: {session_id}")
        return session_id

    def record_crack(self, hash_val: str, plaintext: str):
        if self.current:
            self.current.cracked[hash_val] = plaintext

    def checkpoint(self):
        if not self.current:
            return
        path = self.session_dir / f"{self.current.session_id}.json"
        with open(path, "w") as f:
            json.dump(asdict(self.current), f, indent=2)
        self.current.last_checkpoint = time.time()

    def resume(self, session_id: str) -> Optional[SessionState]:
        path = self.session_dir / f"{session_id}.json"
        if not path.exists():
            return None
        with open(path) as f:
            data = json.load(f)
        self.current = SessionState(**data)
        logger.info(f"Session resumed: {session_id} ({len(self.current.cracked)} cracked)")
        return self.current

    def list_sessions(self) -> List[dict]:
        sessions = []
        for f in self.session_dir.glob("*.json"):
            with open(f) as fh:
                data = json.load(fh)
            sessions.append({"id": data["session_id"], "cracked": len(data["cracked"]),
                           "hash_type": data["hash_type"]})
        return sessions
