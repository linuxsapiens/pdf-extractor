#!/usr/bin/env python3
"""
Test client for the PDF extraction API
"""

import requests
import json
import sys
import os
from pathlib import Path

def test_api_health(base_url="http://localhost:8000"):
    """Tests the API health endpoint"""
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ API is working correctly")
            return True
        else:
            print(f"❌ API is not responding correctly: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to the API. Make sure it's running.")
        return False

def extract_pdf(pdf_path, base_url="http://localhost:8000"):
    """Extracts text and form fields from a PDF"""
    
    if not os.path.exists(pdf_path):
        print(f"❌ File {pdf_path} does not exist")
        return None
    
    if not pdf_path.lower().endswith('.pdf'):
        print(f"❌ File {pdf_path} is not a PDF")
        return None
    
    try:
        print(f"📄 Processing: {pdf_path}")
        
        with open(pdf_path, 'rb') as file:
            files = {'file': file}
            response = requests.post(f"{base_url}/extract-pdf", files=files)
        
        if response.status_code == 200:
            result = response.json()
            return result
        else:
            print(f"❌ API error: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error processing file: {e}")
        return None

def display_results(result):
    """Displays extraction results in a formatted way"""
    
    print("\n" + "="*60)
    print("📋 EXTRACTION RESULTS")
    print("="*60)
    
    # Basic information
    print(f"📄 Total pages: {result['total_pages']}")
    
    # PDF Type Analysis
    if 'pdf_type' in result:
        print(f"\n🔍 PDF TYPE ANALYSIS:")
        print(f"   Type: {result['pdf_type']}")
        
        # Show detailed analysis if available
        if 'extraction_info' in result and 'pdf_analysis' in result['extraction_info']:
            analysis = result['extraction_info']['pdf_analysis']
            print(f"   Confidence: {analysis.get('confidence', 0):.2f}")
            print(f"   Pages with text: {analysis.get('pages_with_text', 0)}")
            print(f"   Pages with images: {analysis.get('pages_with_images', 0)}")
            print(f"   Total text length: {analysis.get('total_text_length', 0)} characters")
            print(f"   Text pages ratio: {analysis.get('text_pages_ratio', 0):.2f}")
            print(f"   Image pages ratio: {analysis.get('image_pages_ratio', 0):.2f}")
    
    # Metadata
    print("\n📊 METADATA:")
    metadata = result['metadata']
    for key, value in metadata.items():
        if value:  # Only show fields with values
            print(f"   {key.replace('_', ' ').title()}: {value}")
    
    # Form fields
    form_fields = result['form_fields']
    if form_fields:
        print(f"\n📝 FORM FIELDS ({len(form_fields)} found):")
        for i, field in enumerate(form_fields, 1):
            print(f"   {i}. {field['field_name']}")
            print(f"      Type: {field['field_type']}")
            if field['field_value']:
                print(f"      Value: {field['field_value']}")
            print(f"      Page: {field['page_number']}")
            if field['coordinates']:
                coords = field['coordinates']
                print(f"      Coordinates: ({coords['x1']:.1f}, {coords['y1']:.1f}) - ({coords['x2']:.1f}, {coords['y2']:.1f})")
            print()
    else:
        print("\n📝 No form fields found")
    
    # Extracted text (show only first lines)
    text_content = result['text_content']
    if text_content:
        print(f"\n📄 EXTRACTED TEXT (first 500 characters):")
        print("-" * 40)
        preview = text_content[:500]
        if len(text_content) > 500:
            preview += "..."
        print(preview)
        print(f"\n📏 Total characters extracted: {len(text_content)}")
        
        # Show warning if it's an image-based PDF
        if result.get('pdf_type') == 'image_based' and '[WARNING:' in text_content:
            print("\n⚠️  NOTE: This PDF appears to be image-based (scanned document).")
            print("   No text could be extracted without OCR processing.")
    else:
        print("\n📄 Could not extract text from PDF")

def save_results(result, output_file="extraction_result.json"):
    """Saves results to a JSON file"""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Results saved to: {output_file}")
    except Exception as e:
        print(f"❌ Error saving results: {e}")

def main():
    """Main function"""
    
    print("🚀 Test client for PDF Text Extractor API")
    print("=" * 50)
    
    # Check if API is working
    if not test_api_health():
        sys.exit(1)
    
    # Get PDF file from user
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        pdf_path = input("📁 Enter the path to the PDF file: ").strip()
    
    # Process the PDF
    result = extract_pdf(pdf_path)
    
    if result:
        # Show results
        display_results(result)
        
        # Ask if save results
        save_option = input("\n💾 Save results to JSON file? (y/n): ").strip().lower()
        if save_option in ['y', 'yes', 's', 'si', 'sí']:
            output_file = input("📄 Output filename (default: extraction_result.json): ").strip()
            if not output_file:
                output_file = "extraction_result.json"
            save_results(result, output_file)
    else:
        print("❌ Could not process the PDF")

if __name__ == "__main__":
    main() 