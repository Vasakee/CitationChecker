"""
Error Detector Module

This module identifies and categorizes citation errors, providing detailed
analysis and suggestions for correction according to FUTMINNA style guidelines.
"""

import re
import logging
from typing import List, Dict, Optional, Tuple, Set
from dataclasses import dataclass
from datetime import datetime
from .citation_parser import Citation
from .style_validator import ValidationError

logger = logging.getLogger(__name__)


@dataclass
class CitationError:
    """Represents a detected citation error with detailed information."""
    error_id: str
    error_type: str
    severity: str  # low, medium, high, critical
    message: str
    location: Optional[Tuple[int, int]] = None
    citation: Optional[Citation] = None
    suggestions: List[str] = None
    confidence: float = 0.0
    context: Optional[str] = None


class ErrorDetector:
    """
    Detects and categorizes citation errors in academic documents.
    
    Error Categories:
    - Format errors: Incorrect citation format
    - Style errors: Deviations from FUTMINNA style
    - Consistency errors: Inconsistent usage across document
    - Completeness errors: Missing required elements
    - Accuracy errors: Factual or logical errors
    """
    
    def __init__(self):
        self.error_patterns = {
            'missing_parentheses': r'[A-Z][a-z]+.*\d{4}(?!\))',
            'incorrect_year_format': r'\([A-Z][a-z]+.*\d{2,3}\)',
            'missing_comma': r'\([A-Z][a-z]+[^,]*\d{4}\)',
            'incorrect_page_format': r'p\s*\d+[^0-9\s-]',
            'multiple_spaces': r'\s{2,}',
            'missing_period': r'et\s+al(?!\.)',
        }
        
        self.compiled_patterns = {
            key: re.compile(pattern, re.IGNORECASE) 
            for key, pattern in self.error_patterns.items()
        }
    
    def detect_errors(self, citations: List[Citation], document_text: str) -> List[CitationError]:
        """
        Detect all citation errors in the document.
        
        Args:
            citations: List of parsed citations
            document_text: Full document text for context
            
        Returns:
            List of CitationError objects
        """
        errors = []
        
        # Detect format errors
        format_errors = self._detect_format_errors(citations, document_text)
        errors.extend(format_errors)
        
        # Detect style errors
        style_errors = self._detect_style_errors(citations)
        errors.extend(style_errors)
        
        # Detect consistency errors
        consistency_errors = self._detect_consistency_errors(citations)
        errors.extend(consistency_errors)
        
        # Detect completeness errors
        completeness_errors = self._detect_completeness_errors(citations)
        errors.extend(completeness_errors)
        
        # Detect accuracy errors
        accuracy_errors = self._detect_accuracy_errors(citations)
        errors.extend(accuracy_errors)
        
        # Remove duplicates and sort by severity
        unique_errors = self._remove_duplicate_errors(errors)
        sorted_errors = self._sort_errors_by_severity(unique_errors)
        
        logger.info(f"Detected {len(sorted_errors)} unique citation errors")
        return sorted_errors
    
    def _detect_format_errors(self, citations: List[Citation], document_text: str) -> List[CitationError]:
        """Detect formatting errors in citations."""
        errors = []
        
        for citation in citations:
            # Check for missing parentheses
            if citation.citation_type == "in_text":
                if not citation.raw_text.startswith('(') and not citation.raw_text.endswith(')'):
                    # Check if it's the alternative format
                    if not re.match(r'^[A-Z][a-z]+.*\s+\(\d{4}\)$', citation.raw_text):
                        errors.append(CitationError(
                            error_id=f"format_001_{citation.location[0] if citation.location else 0}",
                            error_type="format_error",
                            severity="high",
                            message="Citation missing parentheses",
                            location=citation.location,
                            citation=citation,
                            suggestions=["Use format (Author, Year) or Author (Year)"],
                            confidence=0.9
                        ))
            
            # Check for missing commas
            if citation.citation_type == "in_text" and citation.raw_text.startswith('('):
                if ',' not in citation.raw_text:
                    errors.append(CitationError(
                        error_id=f"format_002_{citation.location[0] if citation.location else 0}",
                        error_type="format_error",
                        severity="medium",
                        message="Missing comma between author and year",
                        location=citation.location,
                        citation=citation,
                        suggestions=["Add comma: (Author, Year)"],
                        confidence=0.8
                    ))
            
            # Check for incorrect page format
            if citation.page_numbers:
                if not re.match(r'^\d+(-\d+)?$', citation.page_numbers):
                    errors.append(CitationError(
                        error_id=f"format_003_{citation.location[0] if citation.location else 0}",
                        error_type="format_error",
                        severity="medium",
                        message="Incorrect page number format",
                        location=citation.location,
                        citation=citation,
                        suggestions=["Use format '123' or '123-456'"],
                        confidence=0.7
                    ))
        
        return errors
    
    def _detect_style_errors(self, citations: List[Citation]) -> List[CitationError]:
        """Detect style violations according to FUTMINNA guidelines."""
        errors = []
        
        for citation in citations:
            # Check author capitalization
            for author in citation.authors:
                if author == "et al.":
                    continue
                if not re.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*$', author):
                    errors.append(CitationError(
                        error_id=f"style_001_{citation.location[0] if citation.location else 0}",
                        error_type="style_error",
                        severity="medium",
                        message=f"Incorrect author capitalization: {author}",
                        location=citation.location,
                        citation=citation,
                        suggestions=[f"Change to: {author.title()}"],
                        confidence=0.8
                    ))
            
            # Check year format
            try:
                year = int(citation.year)
                if year < 1900 or year > datetime.now().year + 1:
                    errors.append(CitationError(
                        error_id=f"style_002_{citation.location[0] if citation.location else 0}",
                        error_type="style_error",
                        severity="high",
                        message=f"Unreasonable year: {year}",
                        location=citation.location,
                        citation=citation,
                        suggestions=["Verify year is correct"],
                        confidence=0.9
                    ))
            except ValueError:
                errors.append(CitationError(
                    error_id=f"style_003_{citation.location[0] if citation.location else 0}",
                    error_type="style_error",
                    severity="critical",
                    message=f"Invalid year format: {citation.year}",
                    location=citation.location,
                    citation=citation,
                    suggestions=["Use 4-digit year format"],
                    confidence=1.0
                ))
        
        return errors
    
    def _detect_consistency_errors(self, citations: List[Citation]) -> List[CitationError]:
        """Detect inconsistencies across citations."""
        errors = []
        
        # Check for consistent author formatting
        author_formats = {}
        for citation in citations:
            for author in citation.authors:
                if author == "et al.":
                    continue
                last_name = author.split()[0] if author.split() else ""
                if last_name in author_formats:
                    if author_formats[last_name] != author:
                        errors.append(CitationError(
                            error_id=f"consistency_001_{citation.location[0] if citation.location else 0}",
                            error_type="consistency_error",
                            severity="medium",
                            message=f"Inconsistent author format: {author} vs {author_formats[last_name]}",
                            location=citation.location,
                            citation=citation,
                            suggestions=["Use consistent author format throughout document"],
                            confidence=0.8
                        ))
                else:
                    author_formats[last_name] = author
        
        # Check for consistent citation style
        citation_styles = {}
        for citation in citations:
            style = "parenthetical" if citation.raw_text.startswith('(') else "narrative"
            if citation.citation_type == "in_text":
                if style not in citation_styles:
                    citation_styles[style] = []
                citation_styles[style].append(citation)
        
        # Warn if mixed styles are used
        if len(citation_styles) > 1:
            for style, style_citations in citation_styles.items():
                for citation in style_citations:
                    errors.append(CitationError(
                        error_id=f"consistency_002_{citation.location[0] if citation.location else 0}",
                        error_type="consistency_error",
                        severity="low",
                        message=f"Mixed citation styles detected",
                        location=citation.location,
                        citation=citation,
                        suggestions=["Choose one citation style and use consistently"],
                        confidence=0.6
                    ))
        
        return errors
    
    def _detect_completeness_errors(self, citations: List[Citation]) -> List[CitationError]:
        """Detect missing elements in citations."""
        errors = []
        
        for citation in citations:
            # Check for missing authors
            if not citation.authors or len(citation.authors) == 0:
                errors.append(CitationError(
                    error_id=f"completeness_001_{citation.location[0] if citation.location else 0}",
                    error_type="completeness_error",
                    severity="critical",
                    message="Citation missing author information",
                    location=citation.location,
                    citation=citation,
                    suggestions=["Add author name(s) to citation"],
                    confidence=1.0
                ))
            
            # Check for missing year
            if not citation.year:
                errors.append(CitationError(
                    error_id=f"completeness_002_{citation.location[0] if citation.location else 0}",
                    error_type="completeness_error",
                    severity="critical",
                    message="Citation missing year",
                    location=citation.location,
                    citation=citation,
                    suggestions=["Add publication year to citation"],
                    confidence=1.0
                ))
            
            # Check for incomplete author names
            for author in citation.authors:
                if author == "et al.":
                    continue
                if len(author.split()) < 2:
                    errors.append(CitationError(
                        error_id=f"completeness_003_{citation.location[0] if citation.location else 0}",
                        error_type="completeness_error",
                        severity="medium",
                        message=f"Incomplete author name: {author}",
                        location=citation.location,
                        citation=citation,
                        suggestions=["Include full author name or initials"],
                        confidence=0.7
                    ))
        
        return errors
    
    def _detect_accuracy_errors(self, citations: List[Citation]) -> List[CitationError]:
        """Detect factual or logical errors in citations."""
        errors = []
        
        # Check for duplicate citations
        seen_citations = {}
        for citation in citations:
            key = (tuple(citation.authors), citation.year)
            if key in seen_citations:
                errors.append(CitationError(
                    error_id=f"accuracy_001_{citation.location[0] if citation.location else 0}",
                    error_type="accuracy_error",
                    severity="low",
                    message="Duplicate citation detected",
                    location=citation.location,
                    citation=citation,
                    suggestions=["Consider combining or removing duplicate citation"],
                    confidence=0.8
                ))
            else:
                seen_citations[key] = citation
        
        # Check for future years
        current_year = datetime.now().year
        for citation in citations:
            try:
                year = int(citation.year)
                if year > current_year + 1:
                    errors.append(CitationError(
                        error_id=f"accuracy_002_{citation.location[0] if citation.location else 0}",
                        error_type="accuracy_error",
                        severity="high",
                        message=f"Future year in citation: {year}",
                        location=citation.location,
                        citation=citation,
                        suggestions=["Verify year is correct"],
                        confidence=0.9
                    ))
            except ValueError:
                pass
        
        return errors
    
    def _remove_duplicate_errors(self, errors: List[CitationError]) -> List[CitationError]:
        """Remove duplicate errors based on error_id."""
        seen_ids = set()
        unique_errors = []
        
        for error in errors:
            if error.error_id not in seen_ids:
                seen_ids.add(error.error_id)
                unique_errors.append(error)
        
        return unique_errors
    
    def _sort_errors_by_severity(self, errors: List[CitationError]) -> List[CitationError]:
        """Sort errors by severity level."""
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        
        return sorted(errors, key=lambda x: severity_order.get(x.severity, 4))
    
    def generate_error_report(self, errors: List[CitationError]) -> Dict[str, any]:
        """
        Generate a comprehensive error report.
        
        Args:
            errors: List of detected errors
            
        Returns:
            Dictionary containing error report
        """
        report = {
            'total_errors': len(errors),
            'error_summary': {},
            'severity_breakdown': {},
            'type_breakdown': {},
            'critical_errors': [],
            'high_priority_errors': [],
            'medium_priority_errors': [],
            'low_priority_errors': []
        }
        
        # Count errors by type and severity
        for error in errors:
            # Type breakdown
            if error.error_type not in report['type_breakdown']:
                report['type_breakdown'][error.error_type] = 0
            report['type_breakdown'][error.error_type] += 1
            
            # Severity breakdown
            if error.severity not in report['severity_breakdown']:
                report['severity_breakdown'][error.severity] = 0
            report['severity_breakdown'][error.severity] += 1
            
            # Categorize by priority
            if error.severity == "critical":
                report['critical_errors'].append(error)
            elif error.severity == "high":
                report['high_priority_errors'].append(error)
            elif error.severity == "medium":
                report['medium_priority_errors'].append(error)
            elif error.severity == "low":
                report['low_priority_errors'].append(error)
        
        return report
    
    def suggest_corrections(self, error: CitationError) -> List[str]:
        """
        Generate specific correction suggestions for an error.
        
        Args:
            error: The error to generate suggestions for
            
        Returns:
            List of correction suggestions
        """
        suggestions = error.suggestions or []
        
        if error.citation:
            # Add specific suggestions based on error type
            if error.error_type == "format_error":
                if "missing parentheses" in error.message.lower():
                    suggestions.append(f"Change '{error.citation.raw_text}' to '({error.citation.authors[0]}, {error.citation.year})'")
                elif "missing comma" in error.message.lower():
                    suggestions.append(f"Add comma: '({error.citation.authors[0]}, {error.citation.year})'")
            
            elif error.error_type == "style_error":
                if "capitalization" in error.message.lower():
                    for author in error.citation.authors:
                        if author != "et al.":
                            suggestions.append(f"Change '{author}' to '{author.title()}'")
            
            elif error.error_type == "completeness_error":
                if "missing author" in error.message.lower():
                    suggestions.append("Add author name(s) to the citation")
                elif "missing year" in error.message.lower():
                    suggestions.append("Add publication year to the citation")
        
        return suggestions 