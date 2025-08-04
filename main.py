#!/usr/bin/env python3
"""
FUTMINNA Citation Checker - Main Application

This is the main entry point for the FUTMINNA Citation Checker application.
It provides both command-line and GUI interfaces for citation checking.
"""

import sys
import os
import argparse
import logging
from pathlib import Path
from typing import Optional

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.word_addin.addin_controller import AddinController
from src.core.citation_parser import CitationParser
from src.core.style_validator import StyleValidator
from src.core.error_detector import ErrorDetector
from src.utils.text_processor import TextProcessor


def setup_logging(level: str = "INFO") -> None:
    """Setup logging configuration."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('citation_checker.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )


def check_file_citations(file_path: str, output_format: str = "json") -> dict:
    """
    Check citations in a text file.
    
    Args:
        file_path: Path to the text file
        output_format: Output format (json, csv, txt)
        
    Returns:
        Dictionary containing results
    """
    try:
        # Read file content
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # Initialize components
        parser = CitationParser()
        validator = StyleValidator()
        detector = ErrorDetector()
        
        # Process citations
        citations = parser.extract_citations(text)
        validation_errors = validator.validate_citations(citations)
        errors = detector.detect_errors(citations, text)
        
        # Generate results
        results = {
            'file_path': file_path,
            'citations_found': len(citations),
            'errors_detected': len(errors),
            'citations': [c.__dict__ for c in citations],
            'errors': [e.__dict__ for e in errors],
            'summary': {
                'style_summary': validator.get_style_summary(citations),
                'error_report': detector.generate_error_report(errors)
            }
        }
        
        # Export results if requested
        if output_format != "json":
            output_file = f"{Path(file_path).stem}_citation_report.{output_format}"
            detector.export_results(output_file, output_format)
            print(f"Results exported to: {output_file}")
        
        return results
        
    except Exception as e:
        logging.error(f"Error processing file {file_path}: {e}")
        return {'error': str(e)}


def run_word_addin() -> None:
    """Run the Microsoft Word add-in."""
    try:
        controller = AddinController()
        
        def progress_callback(message: str, percentage: int):
            print(f"Progress: {message} ({percentage}%)")
        
        controller.set_progress_callback(progress_callback)
        
        print("Starting FUTMINNA Citation Checker...")
        print("Make sure Microsoft Word is open with a document active.")
        
        results = controller.check_citations(auto_highlight=True, auto_comment=True)
        
        print("\n=== Citation Check Results ===")
        print(f"Citations Found: {results['citations_found']}")
        print(f"Errors Detected: {results['errors_detected']}")
        print(f"Processing Time: {results['processing_time']:.2f} seconds")
        
        if results['errors_detected'] > 0:
            print("\n=== Error Summary ===")
            error_report = results['summary']['error_report']
            for severity, count in error_report['severity_breakdown'].items():
                print(f"{severity.title()}: {count}")
        
        # Ask user if they want to export results
        export = input("\nExport results to file? (y/n): ").lower().strip()
        if export == 'y':
            format_choice = input("Format (json/csv/txt): ").lower().strip()
            if format_choice in ['json', 'csv', 'txt']:
                output_file = f"citation_report.{format_choice}"
                controller.export_results(output_file, format_choice)
                print(f"Results exported to: {output_file}")
        
        controller.cleanup()
        
    except Exception as e:
        logging.error(f"Error running Word add-in: {e}")
        print(f"Error: {e}")


def run_gui() -> None:
    """Run the GUI version of the citation checker."""
    try:
        import tkinter as tk
        from tkinter import ttk, filedialog, messagebox
        import threading
        
        class CitationCheckerGUI:
            def __init__(self, root):
                self.root = root
                self.root.title("FUTMINNA Citation Checker")
                self.root.geometry("800x600")
                
                self.controller = None
                self.setup_ui()
            
            def setup_ui(self):
                # Main frame
                main_frame = ttk.Frame(self.root, padding="10")
                main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
                
                # Title
                title_label = ttk.Label(main_frame, text="FUTMINNA Citation Checker", 
                                       font=("Arial", 16, "bold"))
                title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
                
                # Buttons frame
                button_frame = ttk.Frame(main_frame)
                button_frame.grid(row=1, column=0, columnspan=2, pady=(0, 20))
                
                # Check Word Document button
                word_btn = ttk.Button(button_frame, text="Check Word Document", 
                                     command=self.check_word_document)
                word_btn.grid(row=0, column=0, padx=(0, 10))
                
                # Check Text File button
                file_btn = ttk.Button(button_frame, text="Check Text File", 
                                     command=self.check_text_file)
                file_btn.grid(row=0, column=1, padx=(0, 10))
                
                # Progress bar
                self.progress_var = tk.StringVar(value="Ready")
                self.progress_bar = ttk.Progressbar(main_frame, mode='determinate')
                self.progress_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
                
                # Progress label
                self.progress_label = ttk.Label(main_frame, textvariable=self.progress_var)
                self.progress_label.grid(row=3, column=0, columnspan=2, pady=(0, 20))
                
                # Results text area
                results_frame = ttk.LabelFrame(main_frame, text="Results", padding="10")
                results_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
                
                self.results_text = tk.Text(results_frame, height=20, width=80)
                scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_text.yview)
                self.results_text.configure(yscrollcommand=scrollbar.set)
                
                self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
                scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
                
                # Configure grid weights
                self.root.columnconfigure(0, weight=1)
                self.root.rowconfigure(0, weight=1)
                main_frame.columnconfigure(0, weight=1)
                main_frame.rowconfigure(4, weight=1)
                results_frame.columnconfigure(0, weight=1)
                results_frame.rowconfigure(0, weight=1)
            
            def update_progress(self, message: str, percentage: int):
                """Update progress bar and label."""
                self.progress_var.set(message)
                self.progress_bar['value'] = percentage
                self.root.update_idletasks()
            
            def check_word_document(self):
                """Check citations in Word document."""
                def run_check():
                    try:
                        self.controller = AddinController()
                        self.controller.set_progress_callback(self.update_progress)
                        
                        results = self.controller.check_citations(auto_highlight=True, auto_comment=True)
                        
                        # Display results
                        self.display_results(results)
                        
                    except Exception as e:
                        messagebox.showerror("Error", f"Error checking Word document: {e}")
                    finally:
                        if self.controller:
                            self.controller.cleanup()
                
                # Run in separate thread to avoid blocking GUI
                thread = threading.Thread(target=run_check)
                thread.daemon = True
                thread.start()
            
            def check_text_file(self):
                """Check citations in text file."""
                file_path = filedialog.askopenfilename(
                    title="Select Text File",
                    filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
                )
                
                if file_path:
                    def run_check():
                        try:
                            results = check_file_citations(file_path)
                            self.display_results(results)
                        except Exception as e:
                            messagebox.showerror("Error", f"Error checking text file: {e}")
                    
                    thread = threading.Thread(target=run_check)
                    thread.daemon = True
                    thread.start()
            
            def display_results(self, results: dict):
                """Display results in the text area."""
                self.results_text.delete(1.0, tk.END)
                
                if 'error' in results:
                    self.results_text.insert(tk.END, f"Error: {results['error']}\n")
                    return
                
                # Display summary
                summary = f"""=== FUTMINNA Citation Check Results ===

Document: {results.get('file_path', 'Word Document')}
Citations Found: {results.get('citations_found', 0)}
Errors Detected: {results.get('errors_detected', 0)}
Processing Time: {results.get('processing_time', 0):.2f} seconds

"""
                
                if results.get('errors_detected', 0) > 0:
                    summary += "=== Errors ===\n"
                    for error in results.get('errors', []):
                        summary += f"Type: {error.get('error_type', 'Unknown')}\n"
                        summary += f"Message: {error.get('message', 'No message')}\n"
                        summary += f"Severity: {error.get('severity', 'Unknown')}\n"
                        if error.get('suggestions'):
                            summary += f"Suggestion: {error['suggestions'][0]}\n"
                        summary += "\n"
                else:
                    summary += "No errors detected! All citations appear to follow FUTMINNA style.\n"
                
                self.results_text.insert(tk.END, summary)
        
        # Create and run GUI
        root = tk.Tk()
        app = CitationCheckerGUI(root)
        root.mainloop()
        
    except ImportError:
        print("GUI requires tkinter. Running in command-line mode instead.")
        run_word_addin()


def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(
        description="FUTMINNA Citation Checker - Automated citation error identification",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --word                    # Check active Word document
  python main.py --file document.txt       # Check text file
  python main.py --gui                     # Run GUI version
  python main.py --file doc.txt --output csv  # Export results to CSV
        """
    )
    
    parser.add_argument('--word', action='store_true',
                       help='Check citations in active Microsoft Word document')
    parser.add_argument('--file', type=str, metavar='FILE',
                       help='Check citations in text file')
    parser.add_argument('--gui', action='store_true',
                       help='Run GUI version of the application')
    parser.add_argument('--output', choices=['json', 'csv', 'txt'], default='json',
                       help='Output format for results (default: json)')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO', help='Logging level (default: INFO)')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    
    # Check if any mode is specified
    if not any([args.word, args.file, args.gui]):
        parser.print_help()
        return
    
    try:
        if args.gui:
            run_gui()
        elif args.word:
            run_word_addin()
        elif args.file:
            if not os.path.exists(args.file):
                print(f"Error: File '{args.file}' not found.")
                return
            
            results = check_file_citations(args.file, args.output)
            
            if 'error' in results:
                print(f"Error: {results['error']}")
            else:
                print(f"\n=== Results ===")
                print(f"Citations Found: {results['citations_found']}")
                print(f"Errors Detected: {results['errors_detected']}")
                
                if results['errors_detected'] > 0:
                    print(f"\n=== Error Summary ===")
                    error_report = results['summary']['error_report']
                    for severity, count in error_report['severity_breakdown'].items():
                        print(f"{severity.title()}: {count}")
                else:
                    print("No errors detected! All citations appear to follow FUTMINNA style.")
    
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        print(f"Error: {e}")


if __name__ == "__main__":
    main() 