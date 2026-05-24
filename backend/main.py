from fastapi import UploadFile, File
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import shutil
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import os

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create docs folder automatically
os.makedirs("docs", exist_ok=True)

# Embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Global vectorstore
vectorstore = Chroma(
    persist_directory="db",
    embedding_function=embeddings
)

# Retriever
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 4}
)

# LLM
llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.1-8b-instant"
)

# Request model
class QuestionRequest(BaseModel):
    question: str

# Home route
@app.get("/")
def home():
    return {
        "message": "AI PDF Assistant Running"
    }

# Ask route
@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question

    # Retrieve docs
    docs = retriever.invoke(question)

    # Context
    context = "\n\n".join(
        [doc.page_content for doc in docs]
    )

    # Better prompt
    prompt = f"""
    You are an intelligent AI PDF assistant.

    Use the provided context to answer the user's question clearly,
    professionally, and naturally.

    If the user asks for:
    - summary → provide concise summary
    - explanation → explain clearly
    - bullet points → format properly
    - resume analysis → analyze professionally

    Do not mention:
    "based on context"
    "retrieved chunks"

    If answer is not available in context,
    say:
    "I could not find that information in the uploaded PDF."

    Context:
    {context}

    Question:
    {question}
    """

    response = llm.invoke(prompt)

    return {
        "question": question,
        "answer": response.content
    }

# Upload PDF route
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    global vectorstore
    global retriever

    file_path = f"docs/{file.filename}"

    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Load PDF
    loader = PyPDFLoader(file_path)
    documents = loader.load()

    # Split text
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    docs = text_splitter.split_documents(documents)

    # Reset DB
    vectorstore.delete_collection()

    # Create new vector DB
    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory="db"
    )

    # Update retriever
    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 4}
    )

    return {
        "message": f"{file.filename} uploaded successfully"
    }