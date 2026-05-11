import chromadb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
CHROMA_DB_PATH = "/offer-digitalelf-database-chroma"

client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))

collection = client.get_or_create_collection(name="documents")

print("Chroma 向量数据库初始化完成")
print(f"数据库目录: {CHROMA_DB_PATH}")
print(f"Collection: {collection.name}")
print(f"文档数量: {collection.count()}")
