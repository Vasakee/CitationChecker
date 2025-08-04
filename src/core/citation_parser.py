"""
Citation Parser Module

This module handles the extraction and parsing of citations from text documents
according to FUTMINNA reference style guidelines.
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class Citation:
    """Represents a parsed citation with its components."""
    raw_text: str
    authors: List[str]
    year: str
    page_numbers: Optional[str] = None
    location: Optional[Tuple[int, int]] = None
    citation_type: str = "in_text"  # in_text, reference_list
    confidence: float = 0.0


class CitationParser:
    """
    Parser for extracting citations from text according to FUTMINNA style.
    
    FUTMINNA citation patterns:
    - In-text: (Author, Year) or Author (Year)
    - Multiple authors: (Author1 & Author2, Year) or (Author1 et al., Year)
    - With pages: (Author, Year, p. X) or (Author, Year, pp. X-Y)
    """
    
    def __init__(self):
        self.in_text_patterns = [
            # Pattern 1: (Author, Year)
            r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(\d{4})\)',
            # Pattern 2: (Author1 & Author2, Year)
            r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+&\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(\d{4})\)',
            # Pattern 3: (Author et al., Year)
            r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+et\s+al\.),\s*(\d{4})\)',
            # Pattern 4: (Author, Year, p. X)
            r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(\d{4}),\s*p\.\s*(\d+)\)',
            # Pattern 5: (Author, Year, pp. X-Y)
            r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(\d{4}),\s*pp\.\s*(\d+-\d+)\)',
            # Pattern 6: Author (Year)
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+\((\d{4})\)',
        ]
        
        self.reference_list_patterns = [
            # Pattern for reference list entries
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z])\.\s*\((\d{4})\)\.\s*(.+)',
        ]
        
        self.compiled_patterns = {
            'in_text': [re.compile(pattern, re.IGNORECASE) for pattern in self.in_text_patterns],
            'reference_list': [re.compile(pattern, re.IGNORECASE) for pattern in self.reference_list_patterns]
        }
    
    def extract_citations(self, text: str) -> List[Citation]:
        """
        Extract all citations from the given text.
        
        Args:
            text: The text to parse for citations
            
        Returns:
            List of Citation objects
        """
        citations = []
        
        # Extract in-text citations
        in_text_citations = self._extract_in_text_citations(text)
        citations.extend(in_text_citations)
        
        # Extract reference list citations
        reference_citations = self._extract_reference_list_citations(text)
        citations.extend(reference_citations)
        
        logger.info(f"Extracted {len(citations)} citations from text")
        return citations
    
    def _extract_in_text_citations(self, text: str) -> List[Citation]:
        """Extract in-text citations from the document."""
        citations = []
        
        for pattern in self.compiled_patterns['in_text']:
            matches = pattern.finditer(text)
            for match in matches:
                try:
                    citation = self._parse_in_text_match(match, text)
                    if citation:
                        citations.append(citation)
                except Exception as e:
                    logger.warning(f"Error parsing citation match: {e}")
                    continue
        
        return citations
    
    def _extract_reference_list_citations(self, text: str) -> List[Citation]:
        """Extract reference list citations from the document."""
        citations = []
        
        for pattern in self.compiled_patterns['reference_list']:
            matches = pattern.finditer(text)
            for match in matches:
                try:
                    citation = self._parse_reference_list_match(match, text)
                    if citation:
                        citations.append(citation)
                except Exception as e:
                    logger.warning(f"Error parsing reference list match: {e}")
                    continue
        
        return citations
    
    def _parse_in_text_match(self, match, text: str) -> Optional[Citation]:
        """Parse an in-text citation match."""
        groups = match.groups()
        raw_text = match.group(0)
        
        if len(groups) >= 2:
            authors_text = groups[0].strip()
            year = groups[1].strip()
            page_numbers = groups[2] if len(groups) > 2 else None
            
            # Parse authors
            authors = self._parse_authors(authors_text)
            
            # Calculate confidence based on pattern match quality
            confidence = self._calculate_confidence(match, text)
            
            return Citation(
                raw_text=raw_text,
                authors=authors,
                year=year,
                page_numbers=page_numbers,
                location=(match.start(), match.end()),
                citation_type="in_text",
                confidence=confidence
            )
        
        return None
    
    def _parse_reference_list_match(self, match, text: str) -> Optional[Citation]:
        """Parse a reference list citation match."""
        groups = match.groups()
        raw_text = match.group(0)
        
        if len(groups) >= 4:
            last_name = groups[0].strip()
            first_initial = groups[1].strip()
            year = groups[2].strip()
            title = groups[3].strip()
            
            # Combine author information
            author = f"{last_name}, {first_initial}."
            
            return Citation(
                raw_text=raw_text,
                authors=[author],
                year=year,
                location=(match.start(), match.end()),
                citation_type="reference_list",
                confidence=0.9
            )
        
        return None
    
    def _parse_authors(self, authors_text: str) -> List[str]:
        """Parse author names from citation text."""
        authors = []
        
        # Handle "et al." case
        if "et al." in authors_text.lower():
            # Extract the first author
            first_author = authors_text.split("et al.")[0].strip()
            authors.append(first_author)
            authors.append("et al.")
        else:
            # Handle multiple authors with "&"
            if "&" in authors_text:
                author_parts = authors_text.split("&")
                for part in author_parts:
                    authors.append(part.strip())
            else:
                # Single author
                authors.append(authors_text.strip())
        
        return authors
    
    def _calculate_confidence(self, match, text: str) -> float:
        """Calculate confidence score for a citation match."""
        confidence = 0.5  # Base confidence
        
        # Check if year is reasonable
        try:
            year = int(match.groups()[1])
            current_year = datetime.now().year
            if 1900 <= year <= current_year + 1:
                confidence += 0.3
        except (ValueError, IndexError):
            pass
        
        # Check if author names look reasonable
        author_text = match.groups()[0] if match.groups() else ""
        if re.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*$', author_text):
            confidence += 0.2
        
        return min(confidence, 1.0)
    
    def validate_citation_format(self, citation: Citation) -> Dict[str, bool]:
        """
        Validate if a citation follows FUTMINNA format rules.
        
        Args:
            citation: The citation to validate
            
        Returns:
            Dictionary of validation results
        """
        results = {
            'valid_format': True,
            'valid_year': True,
            'valid_authors': True,
            'valid_pages': True
        }
        
        # Validate year
        try:
            year = int(citation.year)
            current_year = datetime.now().year
            if not (1900 <= year <= current_year + 1):
                results['valid_year'] = False
                results['valid_format'] = False
        except ValueError:
            results['valid_year'] = False
            results['valid_format'] = False
        
        # Validate authors
        if not citation.authors or len(citation.authors) == 0:
            results['valid_authors'] = False
            results['valid_format'] = False
        
        # Validate page numbers if present
        if citation.page_numbers:
            if not re.match(r'^\d+(-\d+)?$', citation.page_numbers):
                results['valid_pages'] = False
                results['valid_format'] = False
        
        return results 