import os
import chromadb
from mem0 import Memory
from dotenv import load_dotenv
from typing import List, Dict, Union

load_dotenv()

# --- ChromaDB Setup (Local) ---
CHROMA_PATH = os.getenv("CHROMA_DB_PATH", "./memory_db")
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma_client.get_or_create_collection(name="user_preferences")

# --- Mem0 Setup (Cloud) ---
MEM0_KEY = os.getenv("MEM0_API_KEY")
memory_client = None

if MEM0_KEY and "YOUR_MEM0_API_KEY" not in MEM0_KEY:
    try:
        memory_client = Memory()
    except Exception as e:
        print(f"Debug: Failed to initialize Mem0: {e}")
else:
    print("Debug: Mem0 API key missing or default. Using local memory only.")

def get_memories_from_chroma(user_id: str) -> List[str]:
    """Fetch memories from local ChromaDB."""
    try:
        results = collection.get(where={"user_id": user_id})
        return results.get("documents", [])
    except Exception as e:
        print(f"Debug: ChromaDB fetch error: {e}")
        return []

def get_memories_from_mem0(user_id: str) -> List[str]:
    """Fetch memories from cloud Mem0."""
    if not memory_client:
        return []
    try:
        memories = memory_client.get_all(user_id=user_id)
        if isinstance(memories, list):
            return [m.get("text") or m.get("memory") for m in memories if m]
        return []
    except Exception as e:
        print(f"Debug: Mem0 fetch error: {e}")
        return []

def get_all_memories(user_id: str) -> List[str]:
    """Fetch unique memories from both sources."""
    chroma_mems = get_memories_from_chroma(user_id)
    mem0_mems = get_memories_from_mem0(user_id)
    # Use a set for simple de-duplication
    all_mems = list(set(chroma_mems + mem0_mems))
    return all_mems

def save_preferences(content: str, user_id: str):
    """Save preferences to both Mem0 and ChromaDB."""
    # 1. Save to ChromaDB
    try:
        # Generate a simple unique ID for Chroma
        import uuid
        collection.add(
            documents=[content],
            metadatas=[{"user_id": user_id}],
            ids=[str(uuid.uuid4())]
        )
    except Exception as e:
        print(f"Debug: ChromaDB save error: {e}")

    # 2. Save to Mem0
    if memory_client:
        try:
            memory_client.add(content, user_id=user_id)
        except Exception as e:
            print(f"Debug: Mem0 save error: {e}")

def debug_memories(user_id: str) -> List[Dict[str, str]]:
    """Return labeled memories for debugging."""
    labeled = []
    
    # ChromaDB
    chroma_mems = get_memories_from_chroma(user_id)
    for m in chroma_mems:
        labeled.append({"source": "ChromaDB", "text": m})
        
    # Mem0
    mem0_mems = get_memories_from_mem0(user_id)
    for m in mem0_mems:
        labeled.append({"source": "Mem0", "text": m})
        
    return labeled
