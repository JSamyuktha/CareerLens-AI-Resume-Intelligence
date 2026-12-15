from rag.indexing import KnowledgeIndex

def main():
    index = KnowledgeIndex()
    print(f"Indexed {len(index.chunks)} knowledge chunks.")

if __name__ == "__main__":
    main()
