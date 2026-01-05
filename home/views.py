from django.shortcuts import render
import PyPDF2
import re

def index(request):
    return render(request, 'index.html')

def summarize(request):
    raw_text = ""

    if request.method == "POST":

        # ---------- PDF INGESTION ----------
        if request.FILES.get("pdf"):
            pdf_file = request.FILES["pdf"]
            reader = PyPDF2.PdfReader(pdf_file)

            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    raw_text += extracted + "\n"

        # ---------- TEXT INGESTION ----------
        elif request.POST.get("text"):
            raw_text = request.POST.get("text")

        # ---------- METADATA NORMALIZATION ----------
        metadata = extract_metadata(raw_text)

        # ---------- OFFLINE SUMMARIZATION ----------
        summary = offline_summarize(metadata["content"])

        # ---------- SCHEMA DEFINITION ----------
        document_schema = {
            "title": metadata["title"],
            "authors": metadata["authors"],
            "year": metadata["year"],
            "journal": metadata["journal"],
            "abstract": metadata["abstract"],
            "content": metadata["content"],
            "summary": summary
        }

        return render(request, 'result.html', {"data": document_schema})

    return render(request, 'index.html')


# ================== METADATA NORMALIZATION ==================

def extract_metadata(text):
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    title = lines[0] if len(lines) > 0 else "Unknown Title"

    authors = lines[1] if len(lines) > 1 else "Unknown Authors"

    abstract = ""
    for line in lines:
        if "abstract" in line.lower():
            abstract = line
            break
    if not abstract and len(lines) > 2:
        abstract = lines[2]

    year_match = re.search(r"(19|20)\d{2}", text)
    year = year_match.group() if year_match else "Unknown Year"

    journal = "Not Extracted"

    return {
        "title": title,
        "authors": authors,
        "year": year,
        "journal": journal,
        "abstract": abstract,
        "content": text
    }


# ================== OFFLINE SUMMARIZATION ==================

def offline_summarize(text):
    if not text:
        return []

    sentences = [s.strip() for s in text.split(".") if s.strip()]

    sections = {
        "Overview": sentences[:3],
        "Key Concepts": sentences[3:8],
        "Important Points": sentences[8:13],
    }

    return sections

