# API Usage Examples

## Python

### Using requests
```python
import requests

def extract_pdf_text(pdf_path, api_url="http://localhost:8000"):
    """Extracts text and form fields from a PDF"""
    
    with open(pdf_path, 'rb') as file:
        files = {'file': file}
        response = requests.post(f"{api_url}/extract-pdf", files=files)
    
    if response.status_code == 200:
        result = response.json()
        
        print("PDF Type:", result['pdf_type'])
        print("Extracted text:")
        print(result['text_content'][:500] + "...")
        
        print("\nForm fields:")
        for field in result['form_fields']:
            print(f"- {field['field_name']}: {field['field_value']}")
            
        print(f"\nTotal pages: {result['total_pages']}")
        
        return result
    else:
        print(f"Error: {response.status_code}")
        return None

# Usage
result = extract_pdf_text("document.pdf")
```

### Handling different PDF types
```python
import requests

def analyze_pdf_type(pdf_path, api_url="http://localhost:8000"):
    """Analyzes PDF and handles different types appropriately"""
    
    with open(pdf_path, 'rb') as file:
        files = {'file': file}
        response = requests.post(f"{api_url}/extract-pdf", files=files)
    
    if response.status_code == 200:
        result = response.json()
        pdf_type = result['pdf_type']
        
        print(f"PDF Type: {pdf_type}")
        
        if pdf_type == "text_based":
            print("✅ This is a text-based PDF. Text extraction should work well.")
            print(f"Text length: {len(result['text_content'])} characters")
            
        elif pdf_type == "image_based":
            print("⚠️  This is an image-based PDF (scanned document).")
            print("   No text can be extracted without OCR processing.")
            print("   Consider using an OCR service for text extraction.")
            
        elif pdf_type == "mixed":
            print("🔄 This PDF contains both text and images.")
            print("   Text extraction may be partial.")
            print(f"   Extracted text length: {len(result['text_content'])} characters")
            
        elif pdf_type == "unknown":
            print("❓ PDF type could not be determined.")
            print("   Text extraction may or may not work.")
        
        # Show detailed analysis
        if 'extraction_info' in result and 'pdf_analysis' in result['extraction_info']:
            analysis = result['extraction_info']['pdf_analysis']
            print(f"\nDetailed Analysis:")
            print(f"  Confidence: {analysis.get('confidence', 0):.2f}")
            print(f"  Pages with text: {analysis.get('pages_with_text', 0)}")
            print(f"  Pages with images: {analysis.get('pages_with_images', 0)}")
            print(f"  Text pages ratio: {analysis.get('text_pages_ratio', 0):.2f}")
        
        return result
    else:
        print(f"Error: {response.status_code}")
        return None

# Usage
result = analyze_pdf_type("document.pdf")
```

### Using aiohttp (asynchronous)
```python
import aiohttp
import asyncio

async def extract_pdf_async(pdf_path, api_url="http://localhost:8000"):
    """Asynchronous version of PDF extraction"""
    
    async with aiohttp.ClientSession() as session:
        with open(pdf_path, 'rb') as file:
            data = aiohttp.FormData()
            data.add_field('file', file, filename='document.pdf')
            
            async with session.post(f"{api_url}/extract-pdf", data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    print(f"PDF Type: {result['pdf_type']}")
                    return result
                else:
                    print(f"Error: {response.status}")
                    return None

# Usage
result = asyncio.run(extract_pdf_async("document.pdf"))
```

## JavaScript/Node.js

### Using fetch
```javascript
const fs = require('fs');
const FormData = require('form-data');

async function extractPdfText(pdfPath, apiUrl = 'http://localhost:8000') {
    try {
        const form = new FormData();
        form.append('file', fs.createReadStream(pdfPath));
        
        const response = await fetch(`${apiUrl}/extract-pdf`, {
            method: 'POST',
            body: form
        });
        
        if (response.ok) {
            const result = await response.json();
            
            console.log('PDF Type:', result.pdf_type);
            console.log('Extracted text:', result.text_content.substring(0, 500) + '...');
            
            console.log('Form fields:');
            result.form_fields.forEach(field => {
                console.log(`- ${field.field_name}: ${field.field_value}`);
            });
            
            console.log(`Total pages: ${result.total_pages}`);
            
            return result;
        } else {
            console.error('Error:', response.status);
            return null;
        }
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}
```

### Handling different PDF types in JavaScript
```javascript
async function analyzePdfType(pdfPath, apiUrl = 'http://localhost:8000') {
    try {
        const form = new FormData();
        form.append('file', fs.createReadStream(pdfPath));
        
        const response = await fetch(`${apiUrl}/extract-pdf`, {
            method: 'POST',
            body: form
        });
        
        if (response.ok) {
            const result = await response.json();
            const pdfType = result.pdf_type;
            
            console.log(`PDF Type: ${pdfType}`);
            
            switch (pdfType) {
                case 'text_based':
                    console.log('✅ This is a text-based PDF. Text extraction should work well.');
                    console.log(`Text length: ${result.text_content.length} characters`);
                    break;
                    
                case 'image_based':
                    console.log('⚠️  This is an image-based PDF (scanned document).');
                    console.log('   No text can be extracted without OCR processing.');
                    console.log('   Consider using an OCR service for text extraction.');
                    break;
                    
                case 'mixed':
                    console.log('🔄 This PDF contains both text and images.');
                    console.log('   Text extraction may be partial.');
                    console.log(`   Extracted text length: ${result.text_content.length} characters`);
                    break;
                    
                case 'unknown':
                    console.log('❓ PDF type could not be determined.');
                    console.log('   Text extraction may or may not work.');
                    break;
            }
            
            // Show detailed analysis
            if (result.extraction_info && result.extraction_info.pdf_analysis) {
                const analysis = result.extraction_info.pdf_analysis;
                console.log('\nDetailed Analysis:');
                console.log(`  Confidence: ${analysis.confidence.toFixed(2)}`);
                console.log(`  Pages with text: ${analysis.pages_with_text}`);
                console.log(`  Pages with images: ${analysis.pages_with_images}`);
                console.log(`  Text pages ratio: ${analysis.text_pages_ratio.toFixed(2)}`);
            }
            
            return result;
        } else {
            console.error('Error:', response.status);
            return null;
        }
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}
```

## cURL

### Basic extraction
```bash
curl -X POST "http://localhost:8000/extract-pdf" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@document.pdf"
```

### Save response to file
```bash
curl -X POST "http://localhost:8000/extract-pdf" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@document.pdf" \
     -o result.json
```

### Verbose output
```bash
curl -v -X POST "http://localhost:8000/extract-pdf" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@document.pdf"
```

## PHP

### Using cURL
```php
<?php

function extractPdfText($pdfPath, $apiUrl = 'http://localhost:8000') {
    $curl = curl_init();
    
    $postData = [
        'file' => new CURLFile($pdfPath, 'application/pdf', basename($pdfPath))
    ];
    
    curl_setopt_array($curl, [
        CURLOPT_URL => $apiUrl . '/extract-pdf',
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => $postData,
        CURLOPT_HTTPHEADER => [
            'Accept: application/json'
        ]
    ]);
    
    $response = curl_exec($curl);
    $httpCode = curl_getinfo($curl, CURLINFO_HTTP_CODE);
    curl_close($curl);
    
    if ($httpCode === 200) {
        $result = json_decode($response, true);
        
        echo "Extracted text: " . substr($result['text_content'], 0, 500) . "...\n";
        echo "Form fields: " . count($result['form_fields']) . "\n";
        echo "Total pages: " . $result['total_pages'] . "\n";
        
        return $result;
    } else {
        echo "Error: HTTP $httpCode\n";
        return null;
    }
}

// Usage
$result = extractPdfText('document.pdf');
?>
```

## Go

### Using standard library
```go
package main

import (
    "bytes"
    "encoding/json"
    "fmt"
    "io"
    "mime/multipart"
    "net/http"
    "os"
)

type FormField struct {
    FieldName  string             `json:"field_name"`
    FieldType  string             `json:"field_type"`
    FieldValue string             `json:"field_value"`
    PageNumber int                `json:"page_number"`
    Coordinates map[string]float64 `json:"coordinates"`
}

type PDFExtractionResult struct {
    TextContent    string      `json:"text_content"`
    FormFields     []FormField `json:"form_fields"`
    Metadata       map[string]interface{} `json:"metadata"`
    TotalPages     int         `json:"total_pages"`
    ExtractionInfo map[string]interface{} `json:"extraction_info"`
}

func extractPdfText(pdfPath, apiUrl string) (*PDFExtractionResult, error) {
    file, err := os.Open(pdfPath)
    if err != nil {
        return nil, err
    }
    defer file.Close()
    
    var buf bytes.Buffer
    writer := multipart.NewWriter(&buf)
    
    part, err := writer.CreateFormFile("file", "document.pdf")
    if err != nil {
        return nil, err
    }
    
    _, err = io.Copy(part, file)
    if err != nil {
        return nil, err
    }
    
    writer.Close()
    
    req, err := http.NewRequest("POST", apiUrl+"/extract-pdf", &buf)
    if err != nil {
        return nil, err
    }
    
    req.Header.Set("Content-Type", writer.FormDataContentType())
    req.Header.Set("Accept", "application/json")
    
    client := &http.Client{}
    resp, err := client.Do(req)
    if err != nil {
        return nil, err
    }
    defer resp.Body.Close()
    
    if resp.StatusCode != http.StatusOK {
        return nil, fmt.Errorf("HTTP error: %d", resp.StatusCode)
    }
    
    var result PDFExtractionResult
    err = json.NewDecoder(resp.Body).Decode(&result)
    if err != nil {
        return nil, err
    }
    
    return &result, nil
}

func main() {
    result, err := extractPdfText("document.pdf", "http://localhost:8000")
    if err != nil {
        fmt.Printf("Error: %v\n", err)
        return
    }
    
    fmt.Printf("Extracted text: %s...\n", result.TextContent[:500])
    fmt.Printf("Form fields: %d\n", len(result.FormFields))
    fmt.Printf("Total pages: %d\n", result.TotalPages)
}
```

## Java

### Using OkHttp
```java
import okhttp3.*;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.File;
import java.io.IOException;

public class PDFExtractor {
    private static final String API_URL = "http://localhost:8000";
    private static final OkHttpClient client = new OkHttpClient();
    private static final ObjectMapper mapper = new ObjectMapper();
    
    public static class FormField {
        public String field_name;
        public String field_type;
        public String field_value;
        public int page_number;
        public Map<String, Double> coordinates;
    }
    
    public static class PDFExtractionResult {
        public String text_content;
        public List<FormField> form_fields;
        public Map<String, Object> metadata;
        public int total_pages;
        public Map<String, Object> extraction_info;
    }
    
    public static PDFExtractionResult extractPdfText(String pdfPath) throws IOException {
        File file = new File(pdfPath);
        
        RequestBody requestBody = new MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart("file", file.getName(),
                RequestBody.create(MediaType.parse("application/pdf"), file))
            .build();
        
        Request request = new Request.Builder()
            .url(API_URL + "/extract-pdf")
            .post(requestBody)
            .addHeader("Accept", "application/json")
            .build();
        
        try (Response response = client.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                throw new IOException("HTTP error: " + response.code());
            }
            
            String responseBody = response.body().string();
            return mapper.readValue(responseBody, PDFExtractionResult.class);
        }
    }
    
    public static void main(String[] args) {
        try {
            PDFExtractionResult result = extractPdfText("document.pdf");
            
            System.out.println("Extracted text: " + 
                result.text_content.substring(0, Math.min(500, result.text_content.length())) + "...");
            System.out.println("Form fields: " + result.form_fields.size());
            System.out.println("Total pages: " + result.total_pages);
            
        } catch (IOException e) {
            System.err.println("Error: " + e.getMessage());
        }
    }
}
```

## C#

### Using HttpClient
```csharp
using System;
using System.IO;
using System.Net.Http;
using System.Threading.Tasks;
using Newtonsoft.Json;

public class FormField
{
    public string field_name { get; set; }
    public string field_type { get; set; }
    public string field_value { get; set; }
    public int page_number { get; set; }
    public Dictionary<string, double> coordinates { get; set; }
}

public class PDFExtractionResult
{
    public string text_content { get; set; }
    public List<FormField> form_fields { get; set; }
    public Dictionary<string, object> metadata { get; set; }
    public int total_pages { get; set; }
    public Dictionary<string, object> extraction_info { get; set; }
}

public class PDFExtractor
{
    private static readonly HttpClient client = new HttpClient();
    private const string API_URL = "http://localhost:8000";
    
    public static async Task<PDFExtractionResult> ExtractPdfTextAsync(string pdfPath)
    {
        using var form = new MultipartFormDataContent();
        using var fileStream = File.OpenRead(pdfPath);
        using var streamContent = new StreamContent(fileStream);
        
        form.Add(streamContent, "file", Path.GetFileName(pdfPath));
        
        var response = await client.PostAsync($"{API_URL}/extract-pdf", form);
        
        if (!response.IsSuccessStatusCode)
        {
            throw new HttpRequestException($"HTTP error: {response.StatusCode}");
        }
        
        var responseContent = await response.Content.ReadAsStringAsync();
        return JsonConvert.DeserializeObject<PDFExtractionResult>(responseContent);
    }
    
    public static async Task Main(string[] args)
    {
        try
        {
            var result = await ExtractPdfTextAsync("document.pdf");
            
            Console.WriteLine($"Extracted text: {result.text_content.Substring(0, Math.Min(500, result.text_content.Length))}...");
            Console.WriteLine($"Form fields: {result.form_fields.Count}");
            Console.WriteLine($"Total pages: {result.total_pages}");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error: {ex.Message}");
        }
    }
}
```

## Ruby

### Using Net::HTTP
```ruby
require 'net/http'
require 'json'
require 'mime/types'

class PDFExtractor
  API_URL = 'http://localhost:8000'
  
  def self.extract_pdf_text(pdf_path)
    uri = URI("#{API_URL}/extract-pdf")
    
    # Create multipart form data
    boundary = "----WebKitFormBoundary#{SecureRandom.hex(16)}"
    
    post_body = []
    post_body << "--#{boundary}"
    post_body << "Content-Disposition: form-data; name=\"file\"; filename=\"#{File.basename(pdf_path)}\""
    post_body << "Content-Type: application/pdf"
    post_body << ""
    post_body << File.read(pdf_path)
    post_body << "--#{boundary}--"
    
    request = Net::HTTP::Post.new(uri)
    request.body = post_body.join("\r\n")
    request["Content-Type"] = "multipart/form-data; boundary=#{boundary}"
    request["Accept"] = "application/json"
    
    response = Net::HTTP.start(uri.hostname, uri.port) do |http|
      http.request(request)
    end
    
    if response.code == '200'
      result = JSON.parse(response.body)
      
      puts "Extracted text: #{result['text_content'][0..500]}..."
      puts "Form fields: #{result['form_fields'].length}"
      puts "Total pages: #{result['total_pages']}"
      
      return result
    else
      puts "Error: HTTP #{response.code}"
      return nil
    end
  end
end

# Usage
result = PDFExtractor.extract_pdf_text('document.pdf')
```

## PowerShell

### Using Invoke-RestMethod
```powershell
function Extract-PdfText {
    param(
        [string]$PdfPath,
        [string]$ApiUrl = "http://localhost:8000"
    )
    
    try {
        $uri = "$ApiUrl/extract-pdf"
        
        $form = @{
            file = Get-Item $PdfPath
        }
        
        $headers = @{
            "Accept" = "application/json"
        }
        
        $response = Invoke-RestMethod -Uri $uri -Method Post -Form $form -Headers $headers
        
        Write-Host "Extracted text: $($response.text_content.Substring(0, [Math]::Min(500, $response.text_content.Length)))..."
        Write-Host "Form fields: $($response.form_fields.Count)"
        Write-Host "Total pages: $($response.total_pages)"
        
        return $response
    }
    catch {
        Write-Error "Error: $($_.Exception.Message)"
        return $null
    }
}

# Usage
$result = Extract-PdfText -PdfPath "document.pdf"
```

## Error Handling Examples

### Python with error handling
```python
import requests
from requests.exceptions import RequestException

def extract_pdf_safe(pdf_path, api_url="http://localhost:8000"):
    """Extract PDF with comprehensive error handling"""
    
    try:
        with open(pdf_path, 'rb') as file:
            files = {'file': file}
            response = requests.post(f"{api_url}/extract-pdf", files=files, timeout=30)
        
        response.raise_for_status()
        result = response.json()
        
        return {
            'success': True,
            'data': result,
            'error': None
        }
        
    except FileNotFoundError:
        return {
            'success': False,
            'data': None,
            'error': f"File not found: {pdf_path}"
        }
    except RequestException as e:
        return {
            'success': False,
            'data': None,
            'error': f"Request error: {str(e)}"
        }
    except ValueError as e:
        return {
            'success': False,
            'data': None,
            'error': f"JSON parsing error: {str(e)}"
        }
    except Exception as e:
        return {
            'success': False,
            'data': None,
            'error': f"Unexpected error: {str(e)}"
        }

# Usage
result = extract_pdf_safe("document.pdf")
if result['success']:
    print("Extraction successful!")
    print(f"Text length: {len(result['data']['text_content'])}")
else:
    print(f"Extraction failed: {result['error']}")
```

### JavaScript with error handling
```javascript
async function extractPdfSafe(pdfPath, apiUrl = 'http://localhost:8000') {
    try {
        // Check if file exists
        const fs = require('fs');
        if (!fs.existsSync(pdfPath)) {
            throw new Error(`File not found: ${pdfPath}`);
        }
        
        const form = new FormData();
        form.append('file', fs.createReadStream(pdfPath));
        
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 30000); // 30 second timeout
        
        const response = await fetch(`${apiUrl}/extract-pdf`, {
            method: 'POST',
            body: form,
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP ${response.status}: ${errorText}`);
        }
        
        const result = await response.json();
        
        return {
            success: true,
            data: result,
            error: null
        };
        
    } catch (error) {
        return {
            success: false,
            data: null,
            error: error.message
        };
    }
}

// Usage
extractPdfSafe('document.pdf').then(result => {
    if (result.success) {
        console.log('Extraction successful!');
        console.log(`Text length: ${result.data.text_content.length}`);
    } else {
        console.log(`Extraction failed: ${result.error}`);
    }
});
``` 