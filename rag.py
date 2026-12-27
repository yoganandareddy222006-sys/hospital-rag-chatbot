import os
import pandas as pd

from dotenv import load_dotenv
from groq import Groq

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

# ----------------------------------------------------
# Load Environment Variables
# ----------------------------------------------------

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=GROQ_API_KEY)

# ----------------------------------------------------
# Embeddings
# ----------------------------------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# ----------------------------------------------------
# Vector Database
# ----------------------------------------------------

vector_db = FAISS.load_local(
    "vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

retriever = vector_db.as_retriever(
    search_kwargs={"k": 8}
)

# ----------------------------------------------------
# Load Excel Files
# ----------------------------------------------------

doctors_df = pd.read_excel(
    "docs/doctors.xlsx",
    header=3
)

fees_df = pd.read_excel(
    "docs/fees.xlsx",
    header=3
)

# Remove empty rows

doctors_df = doctors_df.dropna(how="all")
fees_df = fees_df.dropna(how="all")

# Fill empty cells

doctors_df = doctors_df.fillna("")
fees_df = fees_df.fillna("")
# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def show_all_doctors():
    """Return all doctors in a formatted list."""

    response = "## 👨‍⚕️ Our Doctors\n\n"

    for _, row in doctors_df.iterrows():

        response += f"""### 🩺 {row['Name']}

🏥 Department : {row['Department']}
💼 Designation : {row['Designation']}
🎓 Qualification : {row['Qualification']}
⭐ Experience : {row['Experience (Years)']} Years
🗓 Availability : {row['Availability (Days)']}
🕒 OPD Time : {row['OPD Time']}
⏰ Consultation : {row['Consultation Time']}
☎ Extension : {row['Phone Extension']}

-------------------------------------

"""

    return response


# ----------------------------------------------------------

def search_doctor(name):

    name = name.lower()

    results = doctors_df[
        doctors_df["Name"].str.lower().str.contains(name, na=False)
    ]

    if results.empty:
        return None

    response = ""

    for _, row in results.iterrows():

        response += f"""## 👨‍⚕️ {row['Name']}

🏥 Department : {row['Department']}

💼 Designation : {row['Designation']}

🎓 Qualification :

{row['Qualification']}

⭐ Experience :

{row['Experience (Years)']} Years

🗓 Availability :

{row['Availability (Days)']}

🕒 OPD :

{row['OPD Time']}

⏰ Consultation :

{row['Consultation Time']}

☎ Extension :

{row['Phone Extension']}

----------------------------------

"""

    return response


# ----------------------------------------------------------

def search_department(department):

    department = department.lower()

    results = doctors_df[
        doctors_df["Department"].str.lower().str.contains(department, na=False)
    ]

    if results.empty:
        return None

    response = f"## 🏥 {department.title()} Department\n\n"

    for _, row in results.iterrows():

        response += f"""👨‍⚕️ {row['Name']}

Designation : {row['Designation']}

Experience : {row['Experience (Years)']} Years

Availability : {row['Availability (Days)']}

OPD : {row['OPD Time']}

--------------------------------

"""

    return response


# ----------------------------------------------------------

def show_departments():

    departments = sorted(
        doctors_df["Department"].dropna().unique()
    )

    response = "## 🏥 Hospital Departments\n\n"

    for dept in departments:

        response += f"• {dept}\n"

    return response


# ----------------------------------------------------------

def consultation_fee(query):

    query = query.lower()

    results = fees_df[
        fees_df["Consultation Category"].str.lower().str.contains(query, na=False)
    ]

    if results.empty:
        return None

    response = ""

    for _, row in results.iterrows():

        response += f"""## 💰 {row['Consultation Category']}

💵 New Patient Fee :

₹ {row['New Patient Fee']}

🔄 Follow-up Fee :

₹ {row['Follow-up Fee (within 7 days)']}

📝 Notes :

{row['Notes']}

--------------------------------

"""

    return response


# ----------------------------------------------------------

def show_all_fees():

    response = "## 💰 Consultation Fees\n\n"

    for _, row in fees_df.iterrows():

        response += f"""### {row['Consultation Category']}

New Patient : ₹{row['New Patient Fee']}

Follow-up : ₹{row['Follow-up Fee (within 7 days)']}

--------------------------------

"""

    return response
# ==========================================================
# MAIN CHATBOT FUNCTION
# ==========================================================

def ask_hospital_bot(question):

    question_lower = question.lower().strip()

    # =====================================================
    # Greetings
    # =====================================================

    greetings = [
        "hi", "hello", "hey", "good morning",
        "good evening", "good afternoon"
    ]

    if question_lower in greetings:
        return """
## 👋 Welcome to Suganthi Hospital

I'm your AI Medical Assistant.

I can help you with:

• 👨‍⚕️ Doctors
• 🏥 Departments
• 💰 Consultation Fees
• 💳 Insurance
• 📋 Hospital Policies
• 🩺 Facilities
• ❓ FAQs

How can I assist you today?
"""

    # =====================================================
    # Show all doctors
    # =====================================================

    if any(word in question_lower for word in [
        "show all doctors",
        "list doctors",
        "all doctors",
        "doctor list"
    ]):
        return show_all_doctors()

    # =====================================================
    # Departments
    # =====================================================

    if any(word in question_lower for word in [
        "departments",
        "department list",
        "show departments"
    ]):
        return show_departments()

    # =====================================================
    # Consultation Fees
    # =====================================================

    if any(word in question_lower for word in [
        "consultation fees",
        "consultation fee",
        "fee structure",
        "fees"
    ]):
        return show_all_fees()

    # =====================================================
    # Doctor Name Search
    # =====================================================

    for doctor in doctors_df["Name"]:

        if doctor.lower() in question_lower:

            result = search_doctor(doctor)

            if result:
                return result

    # =====================================================
    # Department Search
    # =====================================================

    for department in doctors_df["Department"].unique():

        if department.lower() in question_lower:

            result = search_department(department)

            if result:
                return result

    # =====================================================
    # Fee Search
    # =====================================================

    for category in fees_df["Consultation Category"]:

        if str(category).lower() in question_lower:

            result = consultation_fee(category)

            if result:
                return result

    # =====================================================
    # RAG Search
    # =====================================================

    docs = retriever.invoke(question)

    if not docs:
        return "I couldn't find that information in the hospital documents."

    context = "\n\n".join(doc.page_content for doc in docs)

    prompt = f"""
You are the official AI Assistant of Suganthi Hospital.

Use ONLY the hospital documents below.

Never invent information.

If the answer is unavailable, reply exactly:

I couldn't find that information in the hospital documents.

-------------------------

Hospital Documents

{context}

-------------------------

User Question

{question}

-------------------------

Rules

1. Answer professionally.

2. Use headings.

3. Use bullet points.

4. Keep answers concise.

5. Never expose raw document text.

6. Never hallucinate.
"""

    try:

        response = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=[
                {
                    "role": "system",
                    "content": "You are a professional hospital AI assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.2,
            max_tokens=700

        )

        return response.choices[0].message.content

    except Exception as e:

        return f"Error: {str(e)}"