#!/usr/bin/env python3
"""
PDF analyzer to diagnose form field detection problems
"""

import sys
import json
import PyPDF2
import pdfplumber
from pathlib import Path

def analyze_pdf_structure(pdf_path: str):
    """Analyzes the complete PDF structure to find form fields"""
    
    print(f"🔍 Analyzing PDF: {pdf_path}")
    print("=" * 60)
    
    # Analysis with PyPDF2
    print("\n📊 ANALYSIS WITH PyPDF2:")
    print("-" * 30)
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            print(f"Total pages: {len(pdf_reader.pages)}")
            
            # Analyze metadata
            if pdf_reader.metadata:
                print(f"Metadata found: {len(pdf_reader.metadata)}")
                for key, value in pdf_reader.metadata.items():
                    print(f"  {key}: {value}")
            else:
                print("No metadata found")
            
            # Search for form fields in each page
            for page_num, page in enumerate(pdf_reader.pages, 1):
                print(f"\n📄 Page {page_num}:")
                
                # Search for annotations
                if '/Annots' in page:
                    annotations = page['/Annots']
                    print(f"  Annotations found: {len(annotations)}")
                    
                    for i, annot_ref in enumerate(annotations):
                        try:
                            annot_obj = annot_ref.get_object()
                            print(f"    Annotation {i+1}:")
                            print(f"      Type: {annot_obj.get('/Subtype', 'N/A')}")
                            print(f"      Rectangle: {annot_obj.get('/Rect', 'N/A')}")
                            
                            if annot_obj.get('/Subtype') == '/Widget':
                                print(f"      ✅ It's a form field!")
                                print(f"      Name: {annot_obj.get('/T', 'N/A')}")
                                print(f"      Field type: {annot_obj.get('/FT', 'N/A')}")
                                print(f"      Value: {annot_obj.get('/V', 'N/A')}")
                                print(f"      Flags: {annot_obj.get('/F', 'N/A')}")
                                print(f"      Appearance state: {annot_obj.get('/AS', 'N/A')}")
                        except Exception as e:
                            print(f"      Error analyzing annotation: {e}")
                else:
                    print("  No annotations found")
                
                # Search in page dictionary
                page_dict = dict(page)
                print(f"  Keys in page dictionary: {list(page_dict.keys())}")
                
    except Exception as e:
        print(f"❌ Error with PyPDF2: {e}")
    
    # Analysis with pdfplumber
    print("\n\n📊 ANALYSIS WITH pdfplumber:")
    print("-" * 30)
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Total pages: {len(pdf.pages)}")
            
            for page_num, page in enumerate(pdf.pages, 1):
                print(f"\n📄 Page {page_num}:")
                
                # Check page attributes
                print(f"  Page attributes: {[attr for attr in dir(page) if not attr.startswith('_')]}")
                
                # Search for annotations
                if hasattr(page, 'annotations') and page.annotations:
                    print(f"  Annotations found: {len(page.annotations)}")
                    
                    for i, annot in enumerate(page.annotations):
                        print(f"    Annotation {i+1}:")
                        print(f"      Type: {annot.get('subtype', 'N/A')}")
                        print(f"      Available keys: {list(annot.keys())}")
                        
                        if annot.get('subtype') == '/Widget':
                            print(f"      ✅ It's a form field!")
                            print(f"      Name: {annot.get('T', 'N/A')}")
                            print(f"      Field type: {annot.get('FT', 'N/A')}")
                            print(f"      Value: {annot.get('V', 'N/A')}")
                else:
                    print("  No annotations found")
                
                # Try extract_form_fields
                try:
                    forms = page.extract_form_fields()
                    if forms:
                        print(f"  extract_form_fields found: {len(forms)} fields")
                        for field_name, field_value in forms.items():
                            print(f"    Field: {field_name} = {field_value}")
                    else:
                        print("  extract_form_fields found no fields")
                except Exception as e:
                    print(f"  Error in extract_form_fields: {e}")
                
                # Analyze page object
                if hasattr(page, 'page_obj'):
                    page_obj = page.page_obj
                    if hasattr(page_obj, 'get'):
                        print(f"  Keys in page_obj: {list(page_obj.keys())}")
                        
                        if '/Annots' in page_obj:
                            annotations = page_obj['/Annots']
                            print(f"  Annotations in page_obj: {len(annotations)}")
                            
                            for i, annot_ref in enumerate(annotations):
                                try:
                                    if hasattr(annot_ref, 'get_object'):
                                        annot_obj = annot_ref.get_object()
                                        print(f"    Annotation {i+1} in page_obj:")
                                        print(f"      Type: {annot_obj.get('/Subtype', 'N/A')}")
                                        if annot_obj.get('/Subtype') == '/Widget':
                                            print(f"      ✅ It's a form field!")
                                            print(f"      Name: {annot_obj.get('/T', 'N/A')}")
                                            print(f"      Field type: {annot_obj.get('/FT', 'N/A')}")
                                except Exception as e:
                                    print(f"      Error analyzing annotation in page_obj: {e}")
                
    except Exception as e:
        print(f"❌ Error with pdfplumber: {e}")
    
    # Text analysis
    print("\n\n📊 TEXT ANALYSIS:")
    print("-" * 30)
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                print(f"\n📄 Page {page_num}:")
                
                # Extract text
                text = page.extract_text()
                if text:
                    print(f"  Extracted text ({len(text)} characters):")
                    print(f"    {text[:200]}{'...' if len(text) > 200 else ''}")
                else:
                    print("  Could not extract text")
                
                # Search for keywords that might indicate form fields
                if text:
                    keywords = ['name', 'surname', 'email', 'phone', 'address', 'date', 'signature', 'check', 'radio', 'select']
                    found_keywords = [kw for kw in keywords if kw.lower() in text.lower()]
                    if found_keywords:
                        print(f"  Keywords found: {found_keywords}")
                
    except Exception as e:
        print(f"❌ Error analyzing text: {e}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python pdf_analyzer.py <file.pdf>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    if not Path(pdf_path).exists():
        print(f"❌ File {pdf_path} does not exist")
        sys.exit(1)
    
    if not pdf_path.lower().endswith('.pdf'):
        print(f"❌ File {pdf_path} is not a PDF")
        sys.exit(1)
    
    analyze_pdf_structure(pdf_path)

if __name__ == "__main__":
    main() 