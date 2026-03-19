# verify_setup.py
import sys
import importlib

def check_package(package_name):
    try:
        module = importlib.import_module(package_name)
        version = getattr(module, '__version__', 'unknown')
        return True, version
    except ImportError:
        return False, None

print("=" * 60)
print("🔍 VERIFYING RESUME ANALYZER SETUP")
print("=" * 60)
print(f"Python version: {sys.version}")
print()

packages = [
    'flask', 'PyPDF2', 'pdfplumber', 'torch', 'transformers',
    'sentence_transformers', 'spacy', 'numpy', 'pandas', 'nltk'
]

print("📦 Package Status:")
print("-" * 40)
for package in packages:
    installed, version = check_package(package)
    status = "✅" if installed else "❌"
    print(f"{status} {package:20} {version or ''}")
print("=" * 60)

# Test spaCy
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    print("✅ spaCy model loaded successfully")
except:
    print("❌ spaCy model not loaded")