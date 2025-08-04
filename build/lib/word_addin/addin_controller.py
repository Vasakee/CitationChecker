"""
Add-in Controller Module

This module controls the overall citation checking process and provides
the main interface for the Microsoft Word add-in functionality.
"""

import logging
import threading
from typing import List, Dict, Optional, Callable
from datetime import datetime
import time

from .word_interface import WordInterface
from ..core.citation_parser import CitationParser
from ..core.style_validator import StyleValidator, ValidationError
from ..core.error_detector import ErrorDetector, CitationError

logger = logging.getLogger(__name__)


class AddinController:
    """
    Main controller for the FUTMINNA Citation Checker add-in.
    
    This class orchestrates the entire citation checking process:
    1. Connects to Microsoft Word
    2. Extracts document content
    3. Parses citations
    4. Validates against FUTMINNA style
    5. Detects errors
    6. Provides feedback to the user
    """
    
    def __init__(self):
        self.word_interface = WordInterface()
        self.citation_parser = CitationParser()
        self.style_validator = StyleValidator()
        self.error_detector = ErrorDetector()
        
        self.is_processing = False
        self.progress_callback = None
        self.results = {
            'citations_found': 0,
            'errors_detected': 0,
            'processing_time': 0,
            'document_info': {},
            'citations': [],
            'errors': [],
            'summary': {}
        }
    
    def set_progress_callback(self, callback: Callable[[str, int], None]):
        """
        Set a callback function for progress updates.
        
        Args:
            callback: Function that takes (message, percentage) as parameters
        """
        self.progress_callback = callback
    
    def _update_progress(self, message: str, percentage: int):
        """Update progress if callback is set."""
        if self.progress_callback:
            self.progress_callback(message, percentage)
        logger.info(f"Progress: {message} ({percentage}%)")
    
    def check_citations(self, auto_highlight: bool = True, auto_comment: bool = True) -> Dict:
        """
        Perform complete citation checking on the active document.
        
        Args:
            auto_highlight: Whether to automatically highlight errors
            auto_comment: Whether to automatically add comments for errors
            
        Returns:
            Dictionary containing results and statistics
        """
        if self.is_processing:
            logger.warning("Citation checking already in progress")
            return self.results
        
        self.is_processing = True
        start_time = time.time()
        
        try:
            self._update_progress("Connecting to Microsoft Word...", 5)
            
            # Step 1: Connect to Word and get document
            if not self.word_interface.connect_to_word():
                raise Exception("Failed to connect to Microsoft Word")
            
            document = self.word_interface.get_active_document()
            if not document:
                raise Exception("No active document found")
            
            self._update_progress("Extracting document content...", 15)
            
            # Step 2: Extract document content
            document_text = self.word_interface.extract_document_text(document)
            if not document_text:
                raise Exception("Failed to extract document content")
            
            document_info = self.word_interface.get_document_info(document)
            self.results['document_info'] = document_info
            
            self._update_progress("Parsing citations...", 30)
            
            # Step 3: Parse citations
            citations = self.citation_parser.extract_citations(document_text)
            self.results['citations'] = citations
            self.results['citations_found'] = len(citations)
            
            if not citations:
                self._update_progress("No citations found in document", 100)
                return self._finalize_results(start_time)
            
            self._update_progress("Validating citation style...", 50)
            
            # Step 4: Validate citations
            validation_errors = self.style_validator.validate_citations(citations)
            
            self._update_progress("Detecting errors...", 70)
            
            # Step 5: Detect errors
            errors = self.error_detector.detect_errors(citations, document_text)
            self.results['errors'] = errors
            self.results['errors_detected'] = len(errors)
            
            self._update_progress("Generating summary...", 85)
            
            # Step 6: Generate summary
            style_summary = self.style_validator.get_style_summary(citations)
            error_report = self.error_detector.generate_error_report(errors)
            
            self.results['summary'] = {
                'style_summary': style_summary,
                'error_report': error_report
            }
            
            self._update_progress("Applying visual feedback...", 95)
            
            # Step 7: Apply visual feedback
            if auto_highlight or auto_comment:
                self._apply_visual_feedback(errors, auto_highlight, auto_comment)
            
            self._update_progress("Citation checking completed", 100)
            
            return self._finalize_results(start_time)
            
        except Exception as e:
            logger.error(f"Error during citation checking: {e}")
            self._update_progress(f"Error: {str(e)}", 100)
            raise
        finally:
            self.is_processing = False
    
    def _apply_visual_feedback(self, errors: List[CitationError], highlight: bool, comment: bool):
        """Apply visual feedback to the document."""
        for error in errors:
            if error.location and error.citation:
                start_pos, end_pos = error.location
                
                if highlight:
                    self.word_interface.highlight_error(
                        start_pos, end_pos, error.severity
                    )
                
                if comment:
                    comment_text = f"FUTMINNA Citation Error: {error.message}"
                    if error.suggestions:
                        comment_text += f"\nSuggestion: {error.suggestions[0]}"
                    
                    self.word_interface.add_comment(start_pos, end_pos, comment_text)
    
    def _finalize_results(self, start_time: float) -> Dict:
        """Finalize and return results."""
        self.results['processing_time'] = time.time() - start_time
        self.results['timestamp'] = datetime.now().isoformat()
        
        logger.info(f"Citation checking completed in {self.results['processing_time']:.2f} seconds")
        return self.results
    
    def check_selection(self) -> Dict:
        """
        Check citations in the currently selected text only.
        
        Returns:
            Dictionary containing results for selected text
        """
        if self.is_processing:
            logger.warning("Citation checking already in progress")
            return {}
        
        self.is_processing = True
        
        try:
            # Get selected text
            selected_text = self.word_interface.get_selection_text()
            if not selected_text:
                logger.warning("No text selected")
                return {}
            
            # Parse citations in selection
            citations = self.citation_parser.extract_citations(selected_text)
            
            # Validate and detect errors
            validation_errors = self.style_validator.validate_citations(citations)
            errors = self.error_detector.detect_errors(citations, selected_text)
            
            # Generate summary
            style_summary = self.style_validator.get_style_summary(citations)
            error_report = self.error_detector.generate_error_report(errors)
            
            results = {
                'citations_found': len(citations),
                'errors_detected': len(errors),
                'citations': citations,
                'errors': errors,
                'summary': {
                    'style_summary': style_summary,
                    'error_report': error_report
                },
                'selection_only': True
            }
            
            return results
            
        finally:
            self.is_processing = False
    
    def apply_corrections(self, corrections: List[Dict]) -> bool:
        """
        Apply corrections to the document.
        
        Args:
            corrections: List of correction dictionaries with format:
                        {'start_pos': int, 'end_pos': int, 'new_text': str}
                        
        Returns:
            True if all corrections applied successfully
        """
        if not self.word_interface.active_document:
            logger.error("No active document for applying corrections")
            return False
        
        success_count = 0
        total_corrections = len(corrections)
        
        for correction in corrections:
            try:
                success = self.word_interface.replace_text(
                    correction['start_pos'],
                    correction['end_pos'],
                    correction['new_text']
                )
                if success:
                    success_count += 1
            except Exception as e:
                logger.error(f"Failed to apply correction: {e}")
        
        logger.info(f"Applied {success_count}/{total_corrections} corrections")
        return success_count == total_corrections
    
    def clear_highlights(self):
        """Clear all highlighting from the document."""
        if not self.word_interface.active_document:
            logger.error("No active document for clearing highlights")
            return
        
        try:
            # Clear all highlighting
            document = self.word_interface.active_document
            document.Content.HighlightColorIndex = 0  # wdNoHighlight
            logger.info("Cleared all highlighting from document")
        except Exception as e:
            logger.error(f"Failed to clear highlights: {e}")
    
    def clear_comments(self):
        """Clear all comments from the document."""
        if not self.word_interface.active_document:
            logger.error("No active document for clearing comments")
            return
        
        try:
            # Remove all comments
            document = self.word_interface.active_document
            comments = document.Comments
            
            # Remove comments in reverse order to avoid index issues
            for i in range(comments.Count, 0, -1):
                comments.Item(i).Delete()
            
            logger.info("Cleared all comments from document")
        except Exception as e:
            logger.error(f"Failed to clear comments: {e}")
    
    def export_results(self, file_path: str, format: str = "json") -> bool:
        """
        Export citation checking results to a file.
        
        Args:
            file_path: Path to save the results
            format: Export format ('json', 'csv', 'txt')
            
        Returns:
            True if export successful
        """
        try:
            if format.lower() == "json":
                import json
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.results, f, indent=2, default=str)
            
            elif format.lower() == "csv":
                import csv
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Error Type', 'Message', 'Severity', 'Location', 'Suggestion'])
                    for error in self.results.get('errors', []):
                        writer.writerow([
                            error.error_type,
                            error.message,
                            error.severity,
                            str(error.location),
                            error.suggestions[0] if error.suggestions else ''
                        ])
            
            elif format.lower() == "txt":
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("FUTMINNA Citation Checker Results\n")
                    f.write("=" * 40 + "\n\n")
                    f.write(f"Document: {self.results.get('document_info', {}).get('name', 'Unknown')}\n")
                    f.write(f"Citations Found: {self.results.get('citations_found', 0)}\n")
                    f.write(f"Errors Detected: {self.results.get('errors_detected', 0)}\n")
                    f.write(f"Processing Time: {self.results.get('processing_time', 0):.2f} seconds\n\n")
                    
                    f.write("Errors:\n")
                    f.write("-" * 20 + "\n")
                    for error in self.results.get('errors', []):
                        f.write(f"Type: {error.error_type}\n")
                        f.write(f"Message: {error.message}\n")
                        f.write(f"Severity: {error.severity}\n")
                        if error.suggestions:
                            f.write(f"Suggestion: {error.suggestions[0]}\n")
                        f.write("\n")
            
            logger.info(f"Results exported to {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export results: {e}")
            return False
    
    def get_statistics(self) -> Dict:
        """
        Get statistics about the last citation check.
        
        Returns:
            Dictionary containing statistics
        """
        return {
            'total_citations': self.results.get('citations_found', 0),
            'total_errors': self.results.get('errors_detected', 0),
            'processing_time': self.results.get('processing_time', 0),
            'document_info': self.results.get('document_info', {}),
            'error_breakdown': self.results.get('summary', {}).get('error_report', {}).get('severity_breakdown', {}),
            'style_summary': self.results.get('summary', {}).get('style_summary', {})
        }
    
    def cleanup(self):
        """Clean up resources and close connections."""
        try:
            self.word_interface.quit_word()
            logger.info("Add-in controller cleaned up")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def __del__(self):
        """Cleanup when object is destroyed."""
        self.cleanup() 