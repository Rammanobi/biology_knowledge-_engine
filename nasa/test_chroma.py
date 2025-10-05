import sqlite3
import chromadb

print(f"ChromaDB version: {chromadb.__version__}")

# Check database schema
conn = sqlite3.connect('chroma_db/chroma.sqlite3')
cursor = conn.cursor()

# Get collections table schema
cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='collections'")
schema = cursor.fetchone()
print(f"\nCollections table schema:\n{schema[0] if schema else 'NOT FOUND'}")

# Check if 'topic' column exists (0.5.x feature)
cursor.execute("PRAGMA table_info(collections)")
columns = cursor.fetchall()
print("\nColumns in collections table:")
for col in columns:
    print(f"  - {col[1]} ({col[2]})")

has_topic = any(col[1] == 'topic' for col in columns)
print(f"\nHas 'topic' column (0.5.x): {has_topic}")
print("Expected for 0.4.24: False")

conn.close()

# Try to connect
print("\nTrying to connect...")
try:
    from chromadb import PersistentClient
    client = PersistentClient(path='chroma_db')
    collection = client.get_collection('papers')
    print(f"✅ SUCCESS: Connected! Collection has {collection.count()} documents")
except Exception as e:
    print(f"❌ FAILED: {e}")
