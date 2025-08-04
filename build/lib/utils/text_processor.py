"""
Text Processing Utilities

This module provides utility functions for text processing and manipulation
used in citation checking.
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)


class TextProcessor:
    """
    Utility class for text processing operations.
    
    This class provides methods for:
    - Text cleaning and normalization
    - Text segmentation
    - Pattern matching
    - Text statistics
    """
    
    def __init__(self):
        self.whitespace_pattern = re.compile(r'\s+')
        self.punctuation_pattern = re.compile(r'[^\w\s]')
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = self.whitespace_pattern.sub(' ', text)
        
        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def extract_sentences(self, text: str) -> List[str]:
        """
        Extract sentences from text.
        
        Args:
            text: Text to extract sentences from
            
        Returns:
            List of sentences
        """
        # Simple sentence splitting (can be improved with NLP)
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def extract_paragraphs(self, text: str) -> List[str]:
        """
        Extract paragraphs from text.
        
        Args:
            text: Text to extract paragraphs from
            
        Returns:
            List of paragraphs
        """
        paragraphs = text.split('\n\n')
        return [p.strip() for p in paragraphs if p.strip()]
    
    def count_words(self, text: str) -> int:
        """
        Count words in text.
        
        Args:
            text: Text to count words in
            
        Returns:
            Number of words
        """
        if not text:
            return 0
        
        words = self.whitespace_pattern.split(text.strip())
        return len([w for w in words if w])
    
    def count_characters(self, text: str, include_spaces: bool = True) -> int:
        """
        Count characters in text.
        
        Args:
            text: Text to count characters in
            include_spaces: Whether to include spaces in count
            
        Returns:
            Number of characters
        """
        if not text:
            return 0
        
        if include_spaces:
            return len(text)
        else:
            return len(text.replace(' ', ''))
    
    def find_pattern_matches(self, text: str, pattern: str) -> List[Tuple[int, int, str]]:
        """
        Find all matches of a pattern in text.
        
        Args:
            text: Text to search in
            pattern: Regex pattern to search for
            
        Returns:
            List of tuples (start_pos, end_pos, match_text)
        """
        matches = []
        for match in re.finditer(pattern, text):
            matches.append((match.start(), match.end(), match.group()))
        return matches
    
    def extract_context(self, text: str, position: int, context_size: int = 50) -> str:
        """
        Extract context around a position in text.
        
        Args:
            text: Source text
            position: Position in text
            context_size: Number of characters to include on each side
            
        Returns:
            Context string
        """
        start = max(0, position - context_size)
        end = min(len(text), position + context_size)
        return text[start:end]
    
    def normalize_whitespace(self, text: str) -> str:
        """
        Normalize whitespace in text.
        
        Args:
            text: Text to normalize
            
        Returns:
            Text with normalized whitespace
        """
        # Replace multiple spaces with single space
        text = self.whitespace_pattern.sub(' ', text)
        
        # Normalize line breaks
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        return text.strip()
    
    def remove_punctuation(self, text: str) -> str:
        """
        Remove punctuation from text.
        
        Args:
            text: Text to remove punctuation from
            
        Returns:
            Text without punctuation
        """
        return self.punctuation_pattern.sub('', text)
    
    def get_text_statistics(self, text: str) -> Dict[str, any]:
        """
        Get comprehensive text statistics.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary containing text statistics
        """
        if not text:
            return {
                'characters': 0,
                'characters_no_spaces': 0,
                'words': 0,
                'sentences': 0,
                'paragraphs': 0,
                'lines': 0,
                'average_word_length': 0,
                'average_sentence_length': 0
            }
        
        # Basic counts
        char_count = len(text)
        char_count_no_spaces = len(text.replace(' ', ''))
        word_count = self.count_words(text)
        sentence_count = len(self.extract_sentences(text))
        paragraph_count = len(self.extract_paragraphs(text))
        line_count = text.count('\n') + 1
        
        # Calculate averages
        avg_word_length = char_count_no_spaces / word_count if word_count > 0 else 0
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        
        return {
            'characters': char_count,
            'characters_no_spaces': char_count_no_spaces,
            'words': word_count,
            'sentences': sentence_count,
            'paragraphs': paragraph_count,
            'lines': line_count,
            'average_word_length': round(avg_word_length, 2),
            'average_sentence_length': round(avg_sentence_length, 2)
        }
    
    def split_text_into_chunks(self, text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to split
            chunk_size: Size of each chunk
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + chunk_size, len(text))
            
            # Try to break at word boundary
            if end < len(text):
                # Look for the last space before the end
                last_space = text.rfind(' ', start, end)
                if last_space > start + chunk_size // 2:
                    end = last_space
            
            chunks.append(text[start:end])
            start = end - overlap
            
            if start >= len(text):
                break
        
        return chunks
    
    def find_citation_context(self, text: str, citation_positions: List[Tuple[int, int]]) -> List[Dict]:
        """
        Find context around citations.
        
        Args:
            text: Source text
            citation_positions: List of (start, end) positions of citations
            
        Returns:
            List of context dictionaries
        """
        contexts = []
        
        for start, end in citation_positions:
            # Extract context before and after citation
            before_context = self.extract_context(text, start, 100)
            after_context = self.extract_context(text, end, 100)
            
            # Get the sentence containing the citation
            sentence_start = text.rfind('.', 0, start) + 1
            sentence_end = text.find('.', end)
            if sentence_end == -1:
                sentence_end = len(text)
            
            sentence = text[sentence_start:sentence_end].strip()
            
            contexts.append({
                'citation_position': (start, end),
                'citation_text': text[start:end],
                'sentence': sentence,
                'before_context': before_context,
                'after_context': after_context
            })
        
        return contexts
    
    def detect_language(self, text: str) -> str:
        """
        Simple language detection based on common words.
        
        Args:
            text: Text to detect language for
            
        Returns:
            Detected language code
        """
        # This is a simple implementation - in production, use a proper language detection library
        english_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        french_words = {'le', 'la', 'les', 'et', 'ou', 'mais', 'dans', 'sur', 'à', 'pour', 'de', 'avec'}
        spanish_words = {'el', 'la', 'los', 'las', 'y', 'o', 'pero', 'en', 'sobre', 'a', 'para', 'de', 'con'}
        
        words = set(text.lower().split())
        
        english_score = len(words.intersection(english_words))
        french_score = len(words.intersection(french_words))
        spanish_score = len(words.intersection(spanish_words))
        
        if english_score > french_score and english_score > spanish_score:
            return 'en'
        elif french_score > spanish_score:
            return 'fr'
        elif spanish_score > 0:
            return 'es'
        else:
            return 'unknown'
    
    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """
        Extract keywords from text.
        
        Args:
            text: Text to extract keywords from
            max_keywords: Maximum number of keywords to return
            
        Returns:
            List of keywords
        """
        # Simple keyword extraction - in production, use NLP libraries
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those'
        }
        
        # Clean and split text
        clean_text = self.remove_punctuation(text.lower())
        words = clean_text.split()
        
        # Count word frequencies
        word_freq = {}
        for word in words:
            if word not in stop_words and len(word) > 2:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Sort by frequency and return top keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:max_keywords]] 