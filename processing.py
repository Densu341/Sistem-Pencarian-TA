import re
import string

class TextProcessor:
    def __init__(self):
        # Basic stopword list for Indonesian (expanded as needed)
        self.stopwords = set([
            "yang", "di", "ke", "dan", "dari", "ini", "itu", "untuk", "pada", 
            "dengan", "adalah", "sebagai", "dalam", "oleh", "atau", "juga", 
            "akan", "kami", "anda", "saya", "mereka", "dia", "ia", "jika", 
            "maka", "karena", "sehingga", "namun", "tetapi", "sedangkan",
            "yaitu", "yakni", "daripada", "tentang", "bagi", "kepada", "antara"
        ])

    def case_folding(self, text):
        """Convert text to lowercase."""
        return text.lower()

    def remove_punctuation(self, text):
        """Remove punctuation from text."""
        return text.translate(str.maketrans('', '', string.punctuation))

    def tokenize(self, text):
        """Split text into tokens (words)."""
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text).strip()
        return text.split(' ')

    def filter_stopwords(self, tokens):
        """Remove stopwords from token list."""
        return [word for word in tokens if word not in self.stopwords and word != '']

    def preprocess(self, text):
        """Full preprocessing pipeline."""
        if not isinstance(text, str):
            return []
        text = self.case_folding(text)
        text = self.remove_punctuation(text)
        tokens = self.tokenize(text)
        tokens = self.filter_stopwords(tokens)
        return tokens

if __name__ == "__main__":
    # Test
    tp = TextProcessor()
    text = "Penerapan Algoritma Genetika, untuk Penjadwalan!"
    print(tp.preprocess(text))
