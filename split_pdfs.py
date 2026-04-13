#!/usr/bin/env python3
"""
Split large PDF files into smaller chunks for Kendra indexing.
"""
import os
import sys
from pathlib import Path
from pypdf import PdfReader, PdfWriter

# PDFs that failed to index
FAILED_PDFS = [
    "ca-idms-reference-19-next.pdf",
    "ca-idms-messages-19-0.pdf",
    "using.pdf",
    "administrating.pdf"
]

STAGED_DIR = Path("staged")
MAX_PAGES_PER_CHUNK = 400  # Conservative limit for Kendra processing

def get_pdf_info(pdf_path):
    """Get page count and file size of a PDF."""
    reader = PdfReader(pdf_path)
    return {
        "pages": len(reader.pages),
        "size_mb": pdf_path.stat().st_size / (1024 * 1024)
    }

def split_pdf(pdf_path, max_pages):
    """Split a PDF into smaller chunks."""
    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    base_name = pdf_path.stem

    print(f"\n📄 Processing: {pdf_path.name}")
    print(f"   Total pages: {total_pages}")
    print(f"   File size: {pdf_path.stat().st_size / (1024*1024):.1f} MB")

    if total_pages <= max_pages:
        print(f"   ✓ File is within limits ({total_pages} pages), no split needed")
        return False

    # Calculate number of chunks needed
    num_chunks = (total_pages + max_pages - 1) // max_pages
    print(f"   → Splitting into {num_chunks} chunks...")

    # Create backup
    backup_path = pdf_path.parent / f"{base_name}.original.pdf"
    if not backup_path.exists():
        pdf_path.rename(backup_path)
        print(f"   ✓ Original backed up to: {backup_path.name}")
    else:
        pdf_path.unlink()  # Remove if backup already exists

    # Split into chunks
    for chunk_idx in range(num_chunks):
        start_page = chunk_idx * max_pages
        end_page = min(start_page + max_pages, total_pages)

        writer = PdfWriter()
        for page_num in range(start_page, end_page):
            writer.add_page(reader.pages[page_num])

        chunk_name = f"{base_name}-part{chunk_idx + 1}of{num_chunks}.pdf"
        chunk_path = pdf_path.parent / chunk_name

        with open(chunk_path, 'wb') as output_file:
            writer.write(output_file)

        print(f"   ✓ Created: {chunk_name} (pages {start_page+1}-{end_page})")

    return True

def main():
    print("🔍 Analyzing failed PDFs...\n")

    any_split = False

    for pdf_name in FAILED_PDFS:
        pdf_path = STAGED_DIR / pdf_name

        if not pdf_path.exists():
            # Check if it was already split
            if (STAGED_DIR / f"{pdf_path.stem}.original.pdf").exists():
                print(f"✓ {pdf_name} was already split previously")
                continue
            else:
                print(f"⚠️  {pdf_name} not found in staged/")
                continue

        try:
            info = get_pdf_info(pdf_path)
            if split_pdf(pdf_path, MAX_PAGES_PER_CHUNK):
                any_split = True
        except Exception as e:
            print(f"❌ Error processing {pdf_name}: {e}")

    if any_split:
        print("\n✅ PDF splitting complete!")
        print("\nNext steps:")
        print("  1. Run: make stage    # Upload split PDFs to S3")
        print("  2. Run: make sync     # Re-sync Kendra index")
    else:
        print("\n✓ All PDFs are within size limits or already split")

    return 0 if not any_split else 1

if __name__ == "__main__":
    sys.exit(main())
