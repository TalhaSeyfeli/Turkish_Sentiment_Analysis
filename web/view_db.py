import chromadb
import os

# Veritabanı dizinini belirle
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHROMA_DB_DIR = os.path.join(BASE_DIR, "chroma_db")

def view_database():
    print(f"ChromaDB'ye bağlanılıyor... ({CHROMA_DB_DIR})\n")
    try:
        # Veritabanı istemcisini oluştur
        chroma_client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
        
        # Koleksiyonu al
        collection = chroma_client.get_collection(name="sentiment_cache")
        
        # Tüm verileri çek (.get() varsayılan olarak her şeyi getirir)
        results = collection.get()
        
        documents = results.get('documents', [])
        metadatas = results.get('metadatas', [])
        
        if not documents:
            print("Veritabanı şu an boş.")
            return

        print(f"Veritabanında toplam {len(documents)} kayıt bulundu:\n")
        print("=" * 50)
        
        for i in range(len(documents)):
            text = documents[i]
            meta = metadatas[i]
            
            print(f"Kayıt #{i+1}")
            print(f"Metin   : {text}")
            print(f"Sonuç   : {meta['label'].upper()}")
            print(f"Güven   : %{int(meta['confidence'] * 100)}")
            print("-" * 50)
            
    except ValueError:
        print("Koleksiyon (sentiment_cache) henüz oluşturulmamış.")
        print("Lütfen önce web sitesi üzerinden bir analiz yapıp veritabanının oluşmasını sağlayın.")
    except Exception as e:
        print(f"Bir hata oluştu: {e}")

if __name__ == "__main__":
    view_database()
