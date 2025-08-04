# FUTMINNA Citation Checker - Quick Start Guide

This guide will help you get started with the FUTMINNA Citation Checker quickly.

## Installation

### Prerequisites
- Python 3.8 or higher
- Microsoft Word (for Word add-in functionality)
- Windows operating system (for Word integration)

### Install Dependencies

1. Clone or download the project:
```bash
git clone <repository-url>
cd citationchecker
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Install the package:
```bash
python setup.py install
```

## Usage

### Method 1: Command Line Interface

#### Check a Text File
```bash
python main.py --file sample_document.txt
```

#### Check Active Word Document
```bash
python main.py --word
```

#### Export Results to Different Formats
```bash
python main.py --file sample_document.txt --output csv
python main.py --file sample_document.txt --output txt
```

### Method 2: GUI Interface

```bash
python main.py --gui
```

### Method 3: As a Python Module

```python
from src.core.citation_parser import CitationParser
from src.core.style_validator import StyleValidator
from src.core.error_detector import ErrorDetector

# Initialize components
parser = CitationParser()
validator = StyleValidator()
detector = ErrorDetector()

# Read your document
with open('your_document.txt', 'r') as f:
    text = f.read()

# Extract and validate citations
citations = parser.extract_citations(text)
errors = detector.detect_errors(citations, text)

# Print results
print(f"Found {len(citations)} citations")
print(f"Detected {len(errors)} errors")

for error in errors:
    print(f"Error: {error.message}")
    print(f"Suggestion: {error.suggestions[0] if error.suggestions else 'None'}")
```

## Microsoft Word Add-in

### Setup
1. Make sure Microsoft Word is installed
2. Run the citation checker with Word integration:
```bash
python main.py --word
```

### Features
- **Automatic Detection**: Scans the entire document for citations
- **Error Highlighting**: Highlights errors in different colors based on severity
- **Comments**: Adds detailed comments explaining each error
- **Backup**: Automatically creates a backup before making changes

### Usage in Word
1. Open your document in Microsoft Word
2. Run the citation checker
3. Review highlighted errors and comments
4. Make corrections as suggested
5. Save your document

## Sample Document

A sample document (`sample_document.txt`) is included with the project. It contains various citation examples that demonstrate:
- Single author citations
- Multiple author citations
- Citations with page numbers
- Reference list entries
- Proper FUTMINNA formatting

## Output Formats

The citation checker can export results in several formats:

### JSON (Default)
```json
{
  "citations_found": 15,
  "errors_detected": 2,
  "citations": [...],
  "errors": [...],
  "summary": {...}
}
```

### CSV
```csv
Error Type,Message,Severity,Location,Suggestion
author_format,Incorrect author name format,medium,"(10, 20)","Use format: LastName, FirstInitial."
```

### Text
```
=== FUTMINNA Citation Check Results ===

Document: sample_document.txt
Citations Found: 15
Errors Detected: 2
Processing Time: 1.23 seconds

=== Errors ===
Type: author_format
Message: Incorrect author name format
Severity: medium
Suggestion: Use format: LastName, FirstInitial.
```

## Error Types

The citation checker identifies several types of errors:

### Critical Errors
- Missing authors
- Missing year
- Invalid year format

### High Priority Errors
- Future years
- Unreasonable years
- Missing parentheses

### Medium Priority Errors
- Author format issues
- Page number format issues
- Inconsistent author formatting

### Low Priority Errors
- Duplicate citations
- Mixed citation styles
- Minor formatting issues

## Configuration

You can customize the citation checker by modifying the configuration files:

### FUTMINNA Rules (`src/config/futminna_rules.py`)
- Citation patterns
- Error severity levels
- Validation rules

### Settings (`src/config/settings.py`)
- Processing options
- Output preferences
- Logging configuration

## Troubleshooting

### Common Issues

1. **Word Connection Failed**
   - Make sure Microsoft Word is installed
   - Ensure Word is running with an active document
   - Check Windows permissions

2. **No Citations Found**
   - Verify your document contains citations
   - Check that citations follow FUTMINNA format
   - Try the sample document first

3. **Import Errors**
   - Ensure all dependencies are installed
   - Check Python version (3.8+ required)
   - Verify you're in the correct directory

### Getting Help

- Check the full documentation in the `docs/` folder
- Review the FUTMINNA style guide
- Run tests to verify installation: `python -m pytest tests/`
- Check the log file: `citation_checker.log`

## Examples

### Valid FUTMINNA Citations
```
(Smith, 2023)
(Johnson & Brown, 2022)
(Wilson et al., 2021)
(Davis, 2020, p. 45)
(Miller, 2019, pp. 123-145)
```

### Common Errors and Fixes
```
❌ (Smith, John, 2023)     → ✅ (Smith, J., 2023)
❌ (Smith, '23)            → ✅ (Smith, 2023)
❌ (Smith, 2023, page 45)  → ✅ (Smith, 2023, p. 45)
❌ (Smith and Johnson, 2023) → ✅ (Smith & Johnson, 2023)
❌ (Smith et al, 2023)     → ✅ (Smith et al., 2023)
```

## Next Steps

1. **Test with Sample Document**: Try the included sample document first
2. **Check Your Documents**: Run the checker on your own documents
3. **Review Results**: Carefully review all detected errors
4. **Make Corrections**: Apply suggested fixes to your citations
5. **Learn the Style**: Study the FUTMINNA style guide for better understanding

For more detailed information, see the full documentation and style guide in the `docs/` folder. 