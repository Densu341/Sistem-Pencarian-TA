import streamlit as st
import pandas as pd
from search_engine import SearchEngine
from structures import FrontCoding, BlockStorage
import time

# Page config
st.set_page_config(page_title="Sistem Pencarian TA - Sispentuah", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 30px;
    }
    .result-card {
        background-color: #f9f9f9;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 5px solid #1E88E5;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .result-title {
        font-size: 1.2rem;
        font-weight: bold;
        color: #333;
    }
    .meta-info {
        font-size: 0.9rem;
        color: #666;
        margin-bottom: 10px;
    }
    .highlight {
        background-color: #FFF176;
        padding: 0 4px;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Engine
@st.cache_resource
def load_engine():
    engine = SearchEngine('data_ta.xlsx')
    engine.load_data()
    return engine

def main():
    st.markdown('<div class="main-header">Sistem Pencarian Tugas Akhir (Sispentuah)</div>', unsafe_allow_html=True)
    
    # Check if data exists
    try:
        engine = load_engine()
    except FileNotFoundError:
        st.error("File 'data_ta.xlsx' tidak ditemukan. Harap jalankan script setup terlebih dahulu.")
        return

    # Sidebar
    with st.sidebar:
        st.header("Pengaturan IR")
        st.markdown("---")
        st.subheader("Parameter BM25")
        k1 = st.slider("k1 (Term Saturation)", 0.0, 3.0, 1.5, 0.1)
        b = st.slider("b (Length Normalization)", 0.0, 1.0, 0.75, 0.05)
        
        # Update param engine (hacky, but works for demo)
        engine.bm25.k1 = k1
        engine.bm25.b = b
        
        st.markdown("---")
        st.subheader("Struktur Data Index")
        if st.checkbox("Lihat Dictionary Compression"):
            vocab_list = sorted(list(engine.vocabulary))[:20] # Show first 20
            st.text("Top 20 Terms:")
            st.write(vocab_list)
            
            fc = FrontCoding()
            compressed_fc = fc.compress(vocab_list)
            st.text("Front Coding Representation:")
            st.sidebar.text(compressed_fc)
            
            bs = BlockStorage(k=4)
            compressed_bs = bs.compress(vocab_list)
            st.text("Block Storage (k=4):")
            st.sidebar.write(compressed_bs)
            
    # Search Area
    col1, col2 = st.columns([3, 1])
    with col1:
        query = st.text_input("Masukkan kata kunci pencarian...", placeholder="Contoh: algoritma, jar*ingan, sistim (typo)")
    
    with col2:
        st.write("")
        st.write("")
        search_btn = st.button("Cari", type="primary", use_container_width=True)

    if query or search_btn:
        start_time = time.time()
        results, suggestions, tokens_used = engine.search(query, top_k=10)
        end_time = time.time()
        
        st.markdown(f"**Hasil Pencarian:** Ditemukan {len(results)} dokumen dalam {(end_time - start_time):.4f} detik.")
        
        if suggestions:
            st.warning(f"Apakah maksud anda: **{' '.join(suggestions.values())}**? (Koreksi dari: {', '.join(suggestions.keys())})")
            
        st.info(f"Token yang digunakan untuk pencarian: `{tokens_used}`")

        if not results:
            st.write("Tidak ada hasil yang ditemukan.")
        else:
            for item in results:
                st.markdown(f"""
                <div class="result-card">
                    <div class="result-title">{item['judul']}</div>
                    <div class="meta-info">Penulis: {item['penulis']} | Score: {item['rank']:.4f}</div>
                    <div>{item['abstrak']}</div>
                </div>
                """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
