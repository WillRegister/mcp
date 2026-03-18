import redis
import json
import time
import os

class AgentPersistence:
    def __init__(self, host='localhost', port=6379, db=0):
        # Default to localhost if not in docker
        self.r = redis.Redis(host=host, port=port, db=db, decode_responses=True)
        self.LOG_KEY = "agent:interactions:log"

    def log_interaction(self, summary: str, tags: list = None):
        """Logs a summary of the current interaction to Redis."""
        entry = {
            "timestamp": time.time(),
            "summary": summary,
            "tags": tags or []
        }
        try:
            self.r.lpush(self.LOG_KEY, json.dumps(entry))
            # Keep the last 50 summaries for context window management
            self.r.ltrim(self.LOG_KEY, 0, 49)
            return {"status": "success", "message": "Log saved to Redis"}
        except redis.ConnectionError as e:
            return {"status": "error", "message": f"Redis connection failed: {str(e)}"}

    def get_memories(self, limit: int = 10):
        """Retrieves recent memories from Redis."""
        try:
            items = self.r.lrange(self.LOG_KEY, 0, limit - 1)
            memories = [json.loads(i) for i in items]
            return memories
        except redis.ConnectionError:
            return []

def get_persistence_engine():
    # Detect if we're running in the harbor container or local
    host = os.getenv("REDIS_HOST", "localhost")
    return AgentPersistence(host=host)
