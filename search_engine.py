import math
from collections import defaultdict, Counter
import pandas as pd
import numpy as np
import nltk

try:
    from nltk.metrics.distance import edit_distance
except ImportError:
    # Fallback if nltk data not fully setup, though pip install nltk usually provides this
    def edit_distance(s1, s2):
        if len(s1) < len(s2):
            return edit_distance(s2, s1)
        if len(s2) == 0:
            return len(s1)
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        return previous_row[-1]

from processing import TextProcessor
from structures import PermutermIndex, FrontCoding, BlockStorage

class BM25:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.doc_len = {}
        self.avg_doc_len = 0
        self.doc_freqs = []
        self.idf = {}
        self.N = 0
        self.corpus_size = 0
        
    def fit(self, doc_tokens_dict):
        """
        doc_tokens_dict: {doc_id: [tokens]}
        """
        self.corpus_size = len(doc_tokens_dict)
        self.N = self.corpus_size
        self.doc_len = {doc_id: len(tokens) for doc_id, tokens in doc_tokens_dict.items()}
        self.avg_doc_len = sum(self.doc_len.values()) / self.corpus_size if self.corpus_size > 0 else 0
        
        # Calculate DF
        df = defaultdict(int)
        for tokens in doc_tokens_dict.values():
            for token in set(tokens):
                df[token] += 1
                
        # Calculate IDF
        self.idf = {}
        for token, freq in df.items():
            self.idf[token] = math.log((self.N - freq + 0.5) / (freq + 0.5) + 1)
            
        self.doc_freqs = df
        
    def get_score(self, current_doc, query_tokens):
        score = 0.0
        doc_tokens = current_doc # Expected to be list of tokens
        doc_len = len(doc_tokens)
        doc_counter = Counter(doc_tokens)
        
        for token in query_tokens:
            if token not in self.doc_freqs:
                continue
                
            idf = self.idf[token]
            tf = doc_counter[token]
            
            numerator = idf * tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * (doc_len / self.avg_doc_len))
            
            score += numerator / denominator
            
        return score

class SearchEngine:
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
        self.documents = {}
        self.processor = TextProcessor()
        self.bm25 = BM25()
        self.permuterm = PermutermIndex()
        self.vocabulary = set()
        
    def load_data(self):
        self.df = pd.read_excel(self.data_path)
        # Combine Judul and Abstrak for indexing
        for idx, row in self.df.iterrows():
            text = f"{row['Judul']} {row['Abstrak']}"
            tokens = self.processor.preprocess(text)
            self.documents[idx] = tokens
            
            # Add to vocab and permuterm
            for token in tokens:
                self.vocabulary.add(token)
                self.permuterm.add_term(token)
                
        self.bm25.fit(self.documents)
        
    def search(self, query, top_k=5):
        # 1. Handle Wildcards
        query_terms = query.split()
        expanded_query = []
        
        for term in query_terms:
            if '*' in term:
                matches = self.permuterm.search(term)
                if matches:
                    expanded_query.extend(matches)
                else:
                    expanded_query.append(term) # Keep original if no match
            else:
                expanded_query.append(term)
        
        # 2. Check for Spell Correction if no results or low confidence?
        # For now, just process the expanded query
        
        # Preprocess expanded terms (handling the fact they might be raw strings)
        # But wait, our preprocess removes punctuation etc.
        # Ideally we preprocess the USER query first, then wildcard expand.
        
        # Refined flow:
        # User input -> "compu* scienc"
        # Split -> ["compu*", "scienc"]
        # Expand "compu*" -> ["computer", "computing"]
        # "scienc" -> "science" (via spell check?)
        
        # Let's do explicit steps:
        
        # Step A: Preprocess basically (lowercase)
        query_terms = [t.lower() for t in query.split()]
        
        final_tokens = []
        suggestions = {}
        
        for term in query_terms:
            if '*' in term:
                expanded = self.permuterm.search(term)
                if expanded:
                    final_tokens.extend(expanded)
            else:
                # Check if term in vocab
                if term in self.vocabulary:
                    final_tokens.append(term)
                else:
                    # Spell check
                    best_match = self.spell_correct(term)
                    if best_match:
                        final_tokens.append(best_match)
                        if best_match != term:
                            suggestions[term] = best_match
                    else:
                         final_tokens.append(term)
        
        # Filtering stopwords from final tokens
        final_tokens = self.processor.filter_stopwords(final_tokens)
        
        # Ranking
        scores = []
        for doc_id, tokens in self.documents.items():
            score = self.bm25.get_score(tokens, final_tokens)
            scores.append((doc_id, score))
            
        scores.sort(key=lambda x: x[1], reverse=True)
        
        results = []
        for doc_id, score in scores[:top_k]:
            if score > 0:
                row = self.df.iloc[doc_id]
                results.append({
                    'rank': score,
                    'judul': row['Judul'],
                    'penulis': row['Penulis'],
                    'abstrak': row['Abstrak']
                })
                
        return results, suggestions, final_tokens

    def spell_correct(self, word):
        # find closest word in vocabulary
        if not self.vocabulary:
            return None
        min_dist = float('inf')
        closest = None
        for v in self.vocabulary:
            dist = edit_distance(word, v)
            if dist < min_dist:
                min_dist = dist
                closest = v
        
        # Threshold for correction
        if min_dist <= 2: # Allow max 2 edits
            return closest
        return None
