import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import json
from pypdf import PdfReader

from config.settings import RAW_DATA_PATH

BASE_URL = "https://www.bvuniversity.edu.in/admission-brochures"

documents = []


def extract_pdf(url, pdf_name):
    """Extract text from a PDF URL"""
    try:
        print(f"📄 Downloading: {pdf_name}...")
        response = requests.get(url, timeout=30)
        
        pdf_path = "temp.pdf"
        with open(pdf_path, "wb") as f:
            f.write(response.content)
        
        reader = PdfReader(pdf_path)
        text = ""
        
        for page in reader.pages:
            text += page.extract_text() or ""
        
        documents.append({
            "source": url,
            "name": pdf_name,
            "type": "pdf",
            "content": text
        })
        
        os.remove(pdf_path)
        print(f"✔ Extracted: {pdf_name} ({len(text)} characters)")
        
    except Exception as e:
        print(f"❌ Failed: {pdf_name} -> {e}")


def scrape_pdfs():
    """Scrape only PDFs from the admission brochures page"""
    try:
        print(f"🔍 Fetching page: {BASE_URL}")
        response = requests.get(BASE_URL, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Find all links that point to PDFs
        pdf_links = []
        for link in soup.find_all("a", href=True):
            href = link["href"]
            full_url = urljoin(BASE_URL, href)
            
            # Check if it's a PDF
            if href.lower().endswith(".pdf") or ".pdf" in href.lower():
                pdf_name = link.get_text(strip=True) or os.path.basename(href)
                pdf_links.append((full_url, pdf_name))
        
        print(f"📋 Found {len(pdf_links)} PDF(s)")
        
        # Extract each PDF
        for url, name in pdf_links:
            extract_pdf(url, name)
            
    except Exception as e:
        print(f"❌ Failed to fetch page: {e}")


def save_documents():
    """Save all extracted documents to JSON"""
    os.makedirs(os.path.dirname(RAW_DATA_PATH), exist_ok=True)
    
    with open(RAW_DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(documents, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(documents)} document(s) to {RAW_DATA_PATH}")


if __name__ == "__main__":
    print("� Starting PDF extraction...")
    scrape_pdfs()
    save_documents()

