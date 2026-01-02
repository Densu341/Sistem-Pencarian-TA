class PermutermIndex:
    def __init__(self):
        self.index = {}  # Map rotated_term -> original_term

    def add_term(self, term):
        """Adds all rotations of a term to the index."""
        term_with_end = term + "$"
        for i in range(len(term_with_end)):
            rotated = term_with_end[i:] + term_with_end[:i]
            self.index[rotated] = term

    def get_permuterm_keys(self):
        return sorted(list(self.index.keys()))

    def search(self, query):
        """
        Search for terms matching a wildcard query.
        Supported formats: *X, X*, X*Y
        """
        # A* -> search for prefix A
        # *A -> search for prefix A$
        # A*B -> search for prefix B$A
        
        parts = query.split('*')
        if len(parts) > 2:
            return [] # Only support one wildcard for now
        
        prefix = ""
        if len(parts) == 2:
            p1, p2 = parts
            if p1 == "" and p2 != "": # *A
                prefix = p2 + "$"
            elif p1 != "" and p2 == "": # A*
                prefix = p1 # Actually standard permuterm for A* is usually just looking up A, but with rotation A$..
                            # Wait, usually everything ends with $.
                            # A* matches A...$ -> rotated $A... 
                            # Let's stick to standard practice: maps query to prefix search on rotated keys.
                            # A* -> $A* (if we rotate wildcards).
                            # Let's simplify: 
                            # A* -> search keys strictly starting with A (easy)
                            # but for *A or A*B we need the rotations.
                # A*B mapping: B$A*
                
            if p1 != "" and p2 == "": # A*
                 # Keys like: A...$
                 # Rotations available: $A..., ...$A
                 # We want terms starting with A.
                 # In permuterm index we have keys like 'term$'.
                 # Actually, classic permuterm:
                 # keys: hello$, ello$h, llo$he, lo$hel, o$hell, $hello
                 # Query 'h*' -> rotate to '$h*' -> look for keys starting with '$h'
                 # Query '*o' -> rotate to 'o$*' -> look for keys starting with 'o$'
                 # Query 'h*o' -> rotate to 'o$h*' -> look for keys starting with 'o$h'
                 
                 pass 

        # Re-evaluating Rotation Logic standard:
        # Key: hello
        # Rotations: hello$, ello$h, llo$he, lo$hel, o$hell, $hello
        # Query: h*o
        # Rotate query until * is at end: o$h*
        # Search for all keys starting with "o$h"
        
        query_rot = query
        if '*' in query:
            while query_rot[-1] != '*':
                query_rot = query_rot[-1] + query_rot[:-1]
            query_prefix = query_rot[:-1] + '$' # Ensure we account for the boundary if needed, but the keys have $ inside.
            # Wait, the stored keys DO have $.
            # Key 'hello' -> stored 'o$hell'
            # Query 'h*o' -> we want to match 'hello'. 
            # Our rotated query is 'o$h*'
            # Does 'o$hell' start with 'o$h'? Yes.
            
            # Correction: simple rotation of query loop
            # q = h*o
            # 1. h*o
            # 2. oh*
            # 3. $oh* (conceptually)
            
            # Let's implement the standard alg:
            # 1. Append $ to query: h*o$
            # 2. Rotate until * is at the end: o$h*
            # 3. Lookup prefix 'o$h' in the dictionary keys.
            
            q = query + "$"
            while q[-1] != '*':
                q = q[-1] + q[:-1]
            prefix = q[:-1]
            
        else:
            prefix = query # Exact match?

        results = set()
        for key in self.index:
            if key.startswith(prefix):
                 results.add(self.index[key])
        return list(results)


class FrontCoding:
    """
    Demonstrates Front Coding compression.
    List of sorted strings -> Compressed byte/string representation.
    """
    def compress(self, terms):
        if not terms:
            return []
        
        terms = sorted(terms)
        compressed = []
        
        # First term stored fully
        current_term = terms[0]
        # Format: (length_prefix, suffix) - simplified for demo
        # Standard: <length_common_prefix> <suffix_char>
        
        # Storing as: [ (0, "term1"), (3, "m2"), (3, "m3") ] for "term1", "term2", "term3"
        compressed.append((0, current_term))
        
        for i in range(1, len(terms)):
            prev = terms[i-1]
            curr = terms[i]
            
            # Find common prefix length
            j = 0
            while j < len(prev) and j < len(curr) and prev[j] == curr[j]:
                j += 1
                
            suffix = curr[j:]
            compressed.append((j, suffix))
            
        return compressed

    def decompress(self, compressed):
        if not compressed:
            return []
            
        terms = []
        # First term
        first_len, first_word = compressed[0]
        terms.append(first_word)
        
        prev_word = first_word
        
        for i in range(1, len(compressed)):
            prefix_len, suffix = compressed[i]
            current_word = prev_word[:prefix_len] + suffix
            terms.append(current_word)
            prev_word = current_word
            
        return terms

class BlockStorage:
    """
    Demonstrates Block Storage (Blocking).
    Groups k terms into a block.
    """
    def __init__(self, k=4):
        self.k = k
        self.blocks = []
        
    def compress(self, terms):
        terms = sorted(terms)
        self.blocks = []
        
        for i in range(0, len(terms), self.k):
            chunk = terms[i:i+self.k]
            # Store as one long string with length pointers, or just a list of blocks
            # For demo: store first term fully, others as offsets? 
            # Or just "string processing" style: |len|term|len|term...
            
            block_data = ""
            for term in chunk:
                # Store length + term
                block_data += f"{len(term)}{term}"
            self.blocks.append(block_data)
            
        return self.blocks
    
    # Just for demo purposes, we usually assume pointer structure
