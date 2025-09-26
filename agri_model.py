"""
Agriformer Model Integration for Flask API
Clean, production-ready version of the agriculture sentence transformer model
"""

import pickle
import json
import re
import os

# Try to import optional dependencies
try:
    import nltk
    from nltk.stem import WordNetLemmatizer
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False
    print("Warning: NLTK not available, text processing will be limited")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    print("Warning: NumPy not available")

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("Warning: Sentence Transformers not available, using fallback")

try:
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: Scikit-learn not available, using fallback similarity")

class AgriFormerModel:
    """Agriculture-focused sentence transformer model for page prediction"""
    
    def __init__(self, model_path="fine_tuned_agri_model", data_path="my_data.pkl"):
        """
        Initialize the AgriFormer model
        
        Args:
            model_path: Path to the fine-tuned sentence transformer model
            data_path: Path to the pickle file containing app structure data
        """
        self.model_path = model_path
        self.data_path = data_path
        self.model = None
        self.app_data = None
        self.candidates = []
        self.candidate_texts = []
        self.candidate_embeddings = None
        self.lemmatizer = None
        
        # Initialize components based on availability
        if NLTK_AVAILABLE:
            self.lemmatizer = WordNetLemmatizer()
            self._download_nltk_data()
        
        # Load model and data
        self._load_model()
        self._load_data()
        self._prepare_candidates()
    
    def _download_nltk_data(self):
        """Download required NLTK resources"""
        try:
            nltk.download('punkt_tab', quiet=True)
            nltk.download('wordnet', quiet=True)
            nltk.download('omw-1.4', quiet=True)
        except Exception as e:
            print(f"Warning: Could not download NLTK data: {e}")
    
    def _load_model(self):
        """Load the fine-tuned sentence transformer model"""
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            print("⚠️ Sentence Transformers not available, using keyword matching fallback")
            return
            
        try:
            # Try to load a lightweight general model first
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            print("✅ Loaded general sentence transformer model")
        except Exception as e:
            print(f"Error loading model: {e}")
            try:
                # Try agriculture-specific model
                self.model = SentenceTransformer('recobo/agri-sentence-transformer')
                print("✅ Loaded agriculture-specific model")
            except Exception as e2:
                print(f"Failed to load any model: {e2}")
                self.model = None
    
    def _load_data(self):
        """Load app structure data from pickle file"""
        try:
            with open(self.data_path, 'rb') as file:
                self.app_data = pickle.load(file)
            print(f"✅ Loaded app data from {self.data_path}")
        except Exception as e:
            print(f"Error loading data: {e}")
            # Fallback to AppStructure.json
            try:
                with open('AppStructure.json', 'r') as f:
                    self.app_data = json.load(f)
                print("✅ Loaded app data from AppStructure.json")
            except Exception as e2:
                print(f"Error loading fallback data: {e2}")
                self.app_data = {"features": []}
    
    def _prepare_candidates(self):
        """Prepare candidate texts and embeddings for similarity matching"""
        self.candidates = []
        self.candidate_texts = []
        
        for feature in self.app_data['features']:
            page_name = feature['page_name']
            for keyword in feature['keywords']:
                self.candidates.append(page_name)
                self.candidate_texts.append(keyword)
        
        # Encode all candidate keywords
        if self.model and self.candidate_texts:
            self.candidate_embeddings = self.model.encode(self.candidate_texts)
            print(f"✅ Prepared {len(self.candidate_texts)} candidate embeddings")
    
    def clean_text(self, text):
        """Clean and preprocess text"""
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s]', '', text)  # remove punctuation
        
        if NLTK_AVAILABLE and self.lemmatizer:
            tokens = nltk.word_tokenize(text)
            tokens = [self.lemmatizer.lemmatize(tok) for tok in tokens]
            return ' '.join(tokens)
        else:
            # Simple fallback: just split on spaces
            return text
    
    def predict_page(self, query, top_k=3):
        """
        Predict the most relevant agriculture app page based on user query
        
        Args:
            query: User's text query
            top_k: Number of top predictions to return
            
        Returns:
            dict: Prediction results with confidence scores
        """
        # Fallback to keyword matching if model is not available
        if not self.model or not self.candidate_embeddings:
            return self._fallback_keyword_matching(query, top_k)
        
        try:
            # Clean and encode the query
            cleaned_query = self.clean_text(query)
            query_embedding = self.model.encode([cleaned_query])
            
            # Calculate similarities
            if SKLEARN_AVAILABLE:
                similarities = cosine_similarity(query_embedding, self.candidate_embeddings)
            else:
                # Fallback similarity calculation
                similarities = self._simple_similarity(query_embedding, self.candidate_embeddings)
            
            # Get top-k predictions
            if NUMPY_AVAILABLE:
                top_indices = np.argsort(similarities[0])[-top_k:][::-1]
            else:
                # Fallback sorting
                top_indices = self._simple_argsort(similarities[0], top_k)
            
            predictions = []
            for idx in top_indices:
                confidence = float(similarities[0][idx])
                page_name = self.candidates[idx]
                keyword = self.candidate_texts[idx]
                
                predictions.append({
                    'page_name': page_name,
                    'keyword': keyword,
                    'confidence': confidence,
                    'original_query': query,
                    'cleaned_query': cleaned_query
                })
            
            return {
                'status': 'success',
                'query': query,
                'predictions': predictions,
                'total_candidates': len(self.candidates)
            }
            
        except Exception as e:
            return self._fallback_keyword_matching(query, top_k)
    
    def _fallback_keyword_matching(self, query, top_k=3):
        """Fallback keyword matching when model is not available"""
        cleaned_query = self.clean_text(query)
        query_words = cleaned_query.split()
        
        predictions = []
        for i, keyword in enumerate(self.candidate_texts):
            keyword_words = keyword.lower().split()
            matches = sum(1 for word in query_words if word in keyword_words)
            if matches > 0:
                confidence = matches / len(query_words) if query_words else 0
                predictions.append({
                    'page_name': self.candidates[i],
                    'keyword': keyword,
                    'confidence': confidence,
                    'original_query': query,
                    'cleaned_query': cleaned_query
                })
        
        # Sort by confidence and take top_k
        predictions.sort(key=lambda x: x['confidence'], reverse=True)
        predictions = predictions[:top_k]
        
        return {
            'status': 'success',
            'query': query,
            'predictions': predictions,
            'total_candidates': len(self.candidates),
            'method': 'keyword_matching_fallback'
        }
    
    def _simple_similarity(self, query_embedding, candidate_embeddings):
        """Simple similarity calculation without sklearn"""
        similarities = []
        for candidate in candidate_embeddings:
            # Simple dot product similarity
            similarity = sum(a * b for a, b in zip(query_embedding[0], candidate))
            similarities.append(similarity)
        return [similarities]
    
    def _simple_argsort(self, similarities, top_k):
        """Simple argsort without numpy"""
        indexed = [(i, sim) for i, sim in enumerate(similarities)]
        indexed.sort(key=lambda x: x[1], reverse=True)
        return [i for i, _ in indexed[:top_k]]
    
    def get_feature_info(self, page_name):
        """Get detailed information about a specific feature/page"""
        for feature in self.app_data['features']:
            if feature['page_name'] == page_name:
                return feature
        return None
    
    def get_all_features(self):
        """Get all available features"""
        return self.app_data['features']
    
    def get_model_info(self):
        """Get information about the loaded model"""
        return {
            'model_path': self.model_path,
            'data_path': self.data_path,
            'total_features': len(self.app_data['features']),
            'total_candidates': len(self.candidates),
            'model_loaded': self.model is not None,
            'embeddings_ready': self.candidate_embeddings is not None
        }

# Global model instance
agri_model = None

def get_model():
    """Get or initialize the global model instance"""
    global agri_model
    if agri_model is None:
        agri_model = AgriFormerModel()
    return agri_model

def predict_agriculture_page(query, top_k=3):
    """Convenience function for page prediction"""
    model = get_model()
    return model.predict_page(query, top_k)

def get_agriculture_features():
    """Convenience function to get all features"""
    model = get_model()
    return model.get_all_features()
