"""
Tests for the Citation Parser module.

This module contains unit tests for the CitationParser class.
"""

import pytest
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.core.citation_parser import CitationParser, Citation


class TestCitationParser:
    """Test cases for CitationParser class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = CitationParser()
    
    def test_extract_citations_basic(self):
        """Test basic citation extraction."""
        text = "This is a test document with a citation (Smith, 2023)."
        citations = self.parser.extract_citations(text)
        
        assert len(citations) == 1
        assert citations[0].authors == ["Smith"]
        assert citations[0].year == "2023"
        assert citations[0].citation_type == "in_text"
    
    def test_extract_citations_multiple_authors(self):
        """Test extraction of citations with multiple authors."""
        text = "Research shows (Johnson & Brown, 2022) that this is important."
        citations = self.parser.extract_citations(text)
        
        assert len(citations) == 1
        assert citations[0].authors == ["Johnson", "Brown"]
        assert citations[0].year == "2022"
    
    def test_extract_citations_et_al(self):
        """Test extraction of citations with et al."""
        text = "Previous studies (Wilson et al., 2021) have shown similar results."
        citations = self.parser.extract_citations(text)
        
        assert len(citations) == 1
        assert citations[0].authors == ["Wilson", "et al."]
        assert citations[0].year == "2021"
    
    def test_extract_citations_with_pages(self):
        """Test extraction of citations with page numbers."""
        text = "The data shows (Davis, 2020, p. 45) that this is correct."
        citations = self.parser.extract_citations(text)
        
        assert len(citations) == 1
        assert citations[0].authors == ["Davis"]
        assert citations[0].year == "2020"
        assert citations[0].page_numbers == "45"
    
    def test_extract_citations_page_range(self):
        """Test extraction of citations with page ranges."""
        text = "The study (Miller, 2019, pp. 123-145) provides evidence."
        citations = self.parser.extract_citations(text)
        
        assert len(citations) == 1
        assert citations[0].authors == ["Miller"]
        assert citations[0].year == "2019"
        assert citations[0].page_numbers == "123-145"
    
    def test_extract_citations_narrative_format(self):
        """Test extraction of narrative format citations."""
        text = "According to Thompson (2018), this is the case."
        citations = self.parser.extract_citations(text)
        
        assert len(citations) == 1
        assert citations[0].authors == ["Thompson"]
        assert citations[0].year == "2018"
    
    def test_extract_citations_multiple_in_text(self):
        """Test extraction of multiple citations in text."""
        text = "Research (Smith, 2023) shows that (Johnson, 2022) this is true."
        citations = self.parser.extract_citations(text)
        
        assert len(citations) == 2
        assert citations[0].authors == ["Smith"]
        assert citations[0].year == "2023"
        assert citations[1].authors == ["Johnson"]
        assert citations[1].year == "2022"
    
    def test_extract_citations_no_citations(self):
        """Test extraction when no citations are present."""
        text = "This is a document without any citations."
        citations = self.parser.extract_citations(text)
        
        assert len(citations) == 0
    
    def test_validate_citation_format_valid(self):
        """Test validation of valid citation format."""
        citation = Citation(
            raw_text="(Smith, 2023)",
            authors=["Smith"],
            year="2023",
            citation_type="in_text"
        )
        
        validation = self.parser.validate_citation_format(citation)
        assert validation['valid_format'] is True
        assert validation['valid_year'] is True
        assert validation['valid_authors'] is True
    
    def test_validate_citation_format_invalid_year(self):
        """Test validation of citation with invalid year."""
        citation = Citation(
            raw_text="(Smith, 9999)",
            authors=["Smith"],
            year="9999",
            citation_type="in_text"
        )
        
        validation = self.parser.validate_citation_format(citation)
        assert validation['valid_year'] is False
        assert validation['valid_format'] is False
    
    def test_validate_citation_format_missing_authors(self):
        """Test validation of citation with missing authors."""
        citation = Citation(
            raw_text="(, 2023)",
            authors=[],
            year="2023",
            citation_type="in_text"
        )
        
        validation = self.parser.validate_citation_format(citation)
        assert validation['valid_authors'] is False
        assert validation['valid_format'] is False
    
    def test_validate_citation_format_invalid_pages(self):
        """Test validation of citation with invalid page numbers."""
        citation = Citation(
            raw_text="(Smith, 2023, p. abc)",
            authors=["Smith"],
            year="2023",
            page_numbers="abc",
            citation_type="in_text"
        )
        
        validation = self.parser.validate_citation_format(citation)
        assert validation['valid_pages'] is False
        assert validation['valid_format'] is False


class TestCitation:
    """Test cases for Citation dataclass."""
    
    def test_citation_creation(self):
        """Test creation of Citation object."""
        citation = Citation(
            raw_text="(Smith, 2023)",
            authors=["Smith"],
            year="2023",
            page_numbers="45",
            location=(10, 20),
            citation_type="in_text",
            confidence=0.9
        )
        
        assert citation.raw_text == "(Smith, 2023)"
        assert citation.authors == ["Smith"]
        assert citation.year == "2023"
        assert citation.page_numbers == "45"
        assert citation.location == (10, 20)
        assert citation.citation_type == "in_text"
        assert citation.confidence == 0.9
    
    def test_citation_defaults(self):
        """Test Citation object with default values."""
        citation = Citation(
            raw_text="(Smith, 2023)",
            authors=["Smith"],
            year="2023"
        )
        
        assert citation.page_numbers is None
        assert citation.location is None
        assert citation.citation_type == "in_text"
        assert citation.confidence == 0.0


if __name__ == "__main__":
    pytest.main([__file__]) 