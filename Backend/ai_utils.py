import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=600,
    chunk_overlap=100,
    separators=["\n\n", "\n", ".", " ", ""]
)

def split_text_into_chunks(text: str) -> list[str]:
    return text_splitter.split_text(text)

def get_embedding(text: str) -> list[float]:
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=768)
    )
    return response.embeddings[0].values

def generate_cited_answer(question: str, retrieved_chunks: list[dict]) -> str:
    context_blocks = []
    for chunk in retrieved_chunks:
        context_blocks.append(f"[Page {chunk['page_number']}]: {chunk['chunk_text']}")
    
    context_text = "\n\n---\n\n".join(context_blocks)

    prompt = f"""You are CiteRAG, a helpful and strictly grounded document assistant.
Answer the user's question using ONLY the provided context below.
Rules:
1. You may summarize, explain, or synthesize information as long as it is directly supported by the context.
2. Cite the exact page number like [Page X] after every fact you state.
3. Do NOT use any outside knowledge.
4. ONLY if the context has completely unrelated information and cannot answer the question at all, reply with: "Not found in the uploaded document."

Context:
{context_text}

User Question: {question}
Answer:"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text.strip()