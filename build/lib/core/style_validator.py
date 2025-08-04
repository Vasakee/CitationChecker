"""
Style Validator Module

This module validates citations against FUTMINNA reference style guidelines
and identifies potential errors and inconsistencies.
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from .citation_parser import Citation

logger = logging.getLogger(__name__)


@dataclass
class ValidationError:
    """Represents a validation error found in a citation."""
    error_type: str
    message: str
    location: Optional[Tuple[int, int]] = None
    severity: str = "warning"  # warning, error, critical
    suggestion: Optional[str] = None
    citation: Optional[Citation] = None


class StyleValidator:
    """
    Validates citations against FUTMINNA reference style guidelines.
    
    FUTMINNA Style Rules:
    1. Author names: Last name, First initial(s)
    2. Year format: (YYYY) or [YYYY]
    3. Multiple authors: Use "&" for 2 authors, "et al." for 3+ authors
    4. Page numbers: p. for single page, pp. for multiple pages
    5. In-text citations: (Author, Year) or Author (Year)
    6. Reference list: Alphabetical order by author's last name
    """
    
    def __init__(self):
        self.current_year = datetime.now().year
        self.min_year = 1900
        self.max_year = self.current_year + 1
        
        # FUTMINNA style rules
        self.rules = {
            'author_format': 'last_first',
            'year_format': 'parentheses',
            'page_format': 'p_pp',
            'multiple_authors': 'et_al_after_2',
            'citation_style': 'parentheses_preferred'
        }
    
    def validate_citations(self, citations: List[Citation]) -> List[ValidationError]:
        """
        Validate a list of citations against FUTMINNA style guidelines.
        
        Args:
            citations: List of Citation objects to validate
            
        Returns:
            List of ValidationError objects
        """
        errors = []
        
        for citation in citations:
            citation_errors = self._validate_single_citation(citation)
            errors.extend(citation_errors)
        
        # Cross-citation validation
        cross_errors = self._validate_cross_citations(citations)
        errors.extend(cross_errors)
        
        logger.info(f"Found {len(errors)} validation errors")
        return errors
    
    def _validate_single_citation(self, citation: Citation) -> List[ValidationError]:
        """Validate a single citation against style rules."""
        errors = []
        
        # Validate author format
        author_errors = self._validate_author_format(citation)
        errors.extend(author_errors)
        
        # Validate year format
        year_errors = self._validate_year_format(citation)
        errors.extend(year_errors)
        
        # Validate page numbers
        page_errors = self._validate_page_numbers(citation)
        errors.extend(page_errors)
        
        # Validate citation structure
        structure_errors = self._validate_citation_structure(citation)
        errors.extend(structure_errors)
        
        return errors
    
    def _validate_author_format(self, citation: Citation) -> List[ValidationError]:
        """Validate author name format according to FUTMINNA style."""
        errors = []
        
        for author in citation.authors:
            if author == "et al.":
                continue
                
            # Check for proper capitalization
            if not re.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*$', author):
                errors.append(ValidationError(
                    error_type="author_format",
                    message=f"Author name '{author}' should be properly capitalized",
                    location=citation.location,
                    severity="warning",
                    suggestion=f"Change '{author}' to proper title case",
                    citation=citation
                ))
            
            # Check for single letter names (should be initials)
            words = author.split()
            for word in words:
                if len(word) == 1 and not word.isupper():
                    errors.append(ValidationError(
                        error_type="author_format",
                        message=f"Single letter '{word}' should be uppercase (initial)",
                        location=citation.location,
                        severity="error",
                        suggestion=f"Change '{word}' to '{word.upper()}'",
                        citation=citation
                    ))
        
        return errors
    
    def _validate_year_format(self, citation: Citation) -> List[ValidationError]:
        """Validate year format and range."""
        errors = []
        
        try:
            year = int(citation.year)
            
            # Check year range
            if year < self.min_year or year > self.max_year:
                errors.append(ValidationError(
                    error_type="year_range",
                    message=f"Year {year} is outside reasonable range ({self.min_year}-{self.max_year})",
                    location=citation.location,
                    severity="warning",
                    suggestion=f"Verify year {year} is correct",
                    citation=citation
                ))
            
            # Check for future years (with some tolerance)
            if year > self.current_year + 1:
                errors.append(ValidationError(
                    error_type="future_year",
                    message=f"Year {year} is in the future",
                    location=citation.location,
                    severity="error",
                    suggestion=f"Check if year {year} is correct",
                    citation=citation
                ))
                
        except ValueError:
            errors.append(ValidationError(
                error_type="year_format",
                message=f"Invalid year format: '{citation.year}'",
                location=citation.location,
                severity="error",
                suggestion="Year should be a 4-digit number",
                citation=citation
            ))
        
        return errors
    
    def _validate_page_numbers(self, citation: Citation) -> List[ValidationError]:
        """Validate page number format."""
        errors = []
        
        if not citation.page_numbers:
            return errors
        
        # Check for proper page format
        if not re.match(r'^\d+(-\d+)?$', citation.page_numbers):
            errors.append(ValidationError(
                error_type="page_format",
                message=f"Invalid page number format: '{citation.page_numbers}'",
                location=citation.location,
                severity="error",
                suggestion="Use format '123' for single page or '123-456' for range",
                citation=citation
            ))
        
        # Check for reasonable page ranges
        if '-' in citation.page_numbers:
            try:
                start, end = map(int, citation.page_numbers.split('-'))
                if start > end:
                    errors.append(ValidationError(
                        error_type="page_range",
                        message=f"Invalid page range: {start} > {end}",
                        location=citation.location,
                        severity="error",
                        suggestion=f"Correct range to {end}-{start}",
                        citation=citation
                    ))
                elif end - start > 1000:  # Unreasonable range
                    errors.append(ValidationError(
                        error_type="page_range",
                        message=f"Unusually large page range: {end - start} pages",
                        location=citation.location,
                        severity="warning",
                        suggestion="Verify page range is correct",
                        citation=citation
                    ))
            except ValueError:
                errors.append(ValidationError(
                    error_type="page_format",
                    message=f"Invalid page range format: '{citation.page_numbers}'",
                    location=citation.location,
                    severity="error",
                    suggestion="Use format '123-456'",
                    citation=citation
                ))
        
        return errors
    
    def _validate_citation_structure(self, citation: Citation) -> List[ValidationError]:
        """Validate overall citation structure."""
        errors = []
        
        # Check for missing components
        if not citation.authors:
            errors.append(ValidationError(
                error_type="missing_authors",
                message="Citation is missing author information",
                location=citation.location,
                severity="critical",
                suggestion="Add author name(s) to citation",
                citation=citation
            ))
        
        if not citation.year:
            errors.append(ValidationError(
                error_type="missing_year",
                message="Citation is missing year",
                location=citation.location,
                severity="critical",
                suggestion="Add publication year to citation",
                citation=citation
            ))
        
        # Check for proper parentheses usage
        if citation.citation_type == "in_text":
            if not (citation.raw_text.startswith('(') and citation.raw_text.endswith(')')):
                # Check if it's the alternative format: Author (Year)
                if not re.match(r'^[A-Z][a-z]+.*\s+\(\d{4}\)$', citation.raw_text):
                    errors.append(ValidationError(
                        error_type="parentheses_format",
                        message="In-text citation should be in parentheses",
                        location=citation.location,
                        severity="warning",
                        suggestion="Use format (Author, Year) or Author (Year)",
                        citation=citation
                    ))
        
        return errors
    
    def _validate_cross_citations(self, citations: List[Citation]) -> List[ValidationError]:
        """Validate relationships between citations."""
        errors = []
        
        # Check for duplicate citations
        seen_citations = {}
        for citation in citations:
            key = (tuple(citation.authors), citation.year)
            if key in seen_citations:
                errors.append(ValidationError(
                    error_type="duplicate_citation",
                    message=f"Duplicate citation found: {citation.raw_text}",
                    location=citation.location,
                    severity="warning",
                    suggestion="Consider combining or removing duplicate",
                    citation=citation
                ))
            else:
                seen_citations[key] = citation
        
        # Check for consistent author formatting
        author_formats = {}
        for citation in citations:
            for author in citation.authors:
                if author == "et al.":
                    continue
                last_name = author.split()[0] if author.split() else ""
                if last_name in author_formats:
                    if author_formats[last_name] != author:
                        errors.append(ValidationError(
                            error_type="inconsistent_author",
                            message=f"Inconsistent author format: '{author}' vs '{author_formats[last_name]}'",
                            location=citation.location,
                            severity="warning",
                            suggestion="Use consistent author format throughout document",
                            citation=citation
                        ))
                else:
                    author_formats[last_name] = author
        
        return errors
    
    def get_style_summary(self, citations: List[Citation]) -> Dict[str, any]:
        """
        Generate a summary of citation style usage.
        
        Args:
            citations: List of citations to analyze
            
        Returns:
            Dictionary containing style summary statistics
        """
        summary = {
            'total_citations': len(citations),
            'in_text_citations': len([c for c in citations if c.citation_type == "in_text"]),
            'reference_list_citations': len([c for c in citations if c.citation_type == "reference_list"]),
            'citations_with_pages': len([c for c in citations if c.page_numbers]),
            'multiple_author_citations': len([c for c in citations if len(c.authors) > 1]),
            'et_al_citations': len([c for c in citations if "et al." in c.authors]),
            'year_range': {
                'min': min([int(c.year) for c in citations if c.year.isdigit()], default=0),
                'max': max([int(c.year) for c in citations if c.year.isdigit()], default=0)
            }
        }
        
        return summary
    
    def suggest_improvements(self, citation: Citation) -> List[str]:
        """
        Suggest improvements for a citation.
        
        Args:
            citation: The citation to analyze
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        # Suggest better author format
        for i, author in enumerate(citation.authors):
            if author == "et al.":
                continue
            if not re.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*$', author):
                suggestions.append(f"Improve author format: '{author}' → '{author.title()}'")
        
        # Suggest page number format
        if citation.page_numbers:
            if not re.match(r'^\d+(-\d+)?$', citation.page_numbers):
                suggestions.append("Use standard page number format: '123' or '123-456'")
        
        # Suggest citation style
        if citation.citation_type == "in_text":
            if not citation.raw_text.startswith('('):
                suggestions.append("Consider using parenthetical format: (Author, Year)")
        
        return suggestions 