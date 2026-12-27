import os
import pandas as pd
from docx import Document

from langchain_community.document_loaders import PyPDFLoader
from langchain.schema import Document as LangchainDocument
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

DOCS_FOLDER = "docs"

documents = []

# -----------------------
# Load PDF files
# -----------------------
pdf_files = [
    "hospital_info.pdf",
    "departments.pdf",
    "insurance.pdf"
]

for pdf in pdf_files:
    path = os.path.join(DOCS_FOLDER, pdf)

    if os.path.exists(path):
        loader = PyPDFLoader(path)
        documents.extend(loader.load())
        print(f"Loaded: {pdf}")

# -----------------------
# Load DOCX
# -----------------------
docx_path = os.path.join(DOCS_FOLDER, "faq.docx")

if os.path.exists(docx_path):
    doc = Document(docx_path)

    text = "\n".join([p.text for p in doc.paragraphs])

    documents.append(
        LangchainDocument(
            page_content=text,
            metadata={"source": "faq.docx"}
        )
    )

    print("Loaded: faq.docx")

# -----------------------
# Load Excel
# -----------------------
excel_files = [
    "doctors.xlsx",
    "fees.xlsx"
]

for excel in excel_files:

    path = os.path.join(DOCS_FOLDER, excel)

    if not os.path.exists(path):
        continue

    sheets = pd.read_excel(path, sheet_name=None)

    for sheet_name, df in sheets.items():

        df = df.fillna("")

        # Clean column names
        df.columns = [
            str(col).replace("Unnamed", "").strip()
            for col in df.columns
        ]

        for _, row in df.iterrows():

            text = f"Source File: {excel}\n"
            text += f"Sheet: {sheet_name}\n\n"

            for column in df.columns:

                value = str(row[column]).strip()

                if value != "":
                    text += f"{column}: {value}\n"

            documents.append(
                LangchainDocument(
                    page_content=text,
                    metadata={
                        "source": excel,
                        "sheet": sheet_name
                    }
                )
            )

    print(f"Loaded: {excel}")
# -----------------------
# Split documents
# -----------------------
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = splitter.split_documents(documents)

print(f"\nTotal Chunks: {len(chunks)}")

# -----------------------
# Embedding model
# -----------------------
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# -----------------------
# Create Vector Store
# -----------------------
vector_db = FAISS.from_documents(chunks, embeddings)

os.makedirs("vectorstore", exist_ok=True)

vector_db.save_local("vectorstore")

print("\n✅ Vector Database Created Successfully!")