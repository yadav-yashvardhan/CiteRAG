# import os
# import shutil
# from fastapi import FastAPI, UploadFile, File, Form, HTTPException
# from pypdf import PdfReader
# from database import get_db_connection

# app = FastAPI(title="CiteRAG API")

# # Uploaded PDFs ko store karne ke liye folder banana
# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# @app.get("/")
# def home():
#     return {"message": "CiteRAG Backend is running!"}

# @app.post("/upload-pdf")
# async def upload_pdf(
#     user_id: int = Form(...),
#     file: UploadFile = File(...)
# ):
#     # 1. Check karo ki file PDF hi hai ya nahi
#     if not file.filename.endswith(".pdf"):
#         raise HTTPException(status_code=400, detail="Sirf PDF files hi allowed hain!")

#     # 2. File ko 'uploads/' folder mein save karo
#     file_path = os.path.join(UPLOAD_DIR, file.filename)
#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     # 3. PDF ke har page se text nikalo
#     reader = PdfReader(file_path)
#     extracted_pages = []
#     for index, page in enumerate(reader.pages):
#         text = page.extract_text()
#         if text and text.strip():
#             extracted_pages.append({
#                 "page_number": index + 1,
#                 "text_preview": text[:150] + "..." # Sirf shuru ke 150 letters preview ke liye
#             })

#     # 4. Database ki 'documents' table mein record save karo
#     conn = get_db_connection()
#     cur = conn.cursor()
#     cur.execute(
#         """
#         INSERT INTO documents (user_id, file_name, file_path)
#         VALUES (%s, %s, %s)
#         RETURNING id;
#         """,
#         (user_id, file.filename, file_path)
#     )
#     doc_id = cur.fetchone()["id"]
#     conn.commit()
#     cur.close()
#     conn.close()

#     return {
#         "message": "PDF successfully uploaded and read!",
#         "document_id": doc_id,
#         "total_pages_with_text": len(extracted_pages),
#         "pages_preview": extracted_pages
#     }


# import os
# import shutil
# from fastapi import FastAPI, UploadFile, File, Form, HTTPException
# from pypdf import PdfReader
# from database import get_db_connection
# from ai_utils import split_text_into_chunks, get_embedding

# app = FastAPI(title="CiteRAG API")

# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# @app.get("/")
# def home():
#     return {"message": "CiteRAG Backend is running!"}

# @app.post("/upload-pdf")
# async def upload_pdf(
#     user_id: int = Form(...),
#     file: UploadFile = File(...)
# ):
#     if not file.filename.endswith(".pdf"):
#         raise HTTPException(status_code=400, detail="Sirf PDF files hi allowed hain!")

#     file_path = os.path.join(UPLOAD_DIR, file.filename)
#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     conn = get_db_connection()
#     cur = conn.cursor()

#     try:
#         # 1. Documents table mein entry karo
#         cur.execute(
#             """
#             INSERT INTO documents (user_id, file_name, file_path)
#             VALUES (%s, %s, %s)
#             RETURNING id;
#             """,
#             (user_id, file.filename, file_path)
#         )
#         doc_id = cur.fetchone()["id"]

#         # 2. PDF padho, chunks banao, aur har chunk ka embedding save karo
#         reader = PdfReader(file_path)
#         total_chunks = 0

#         for index, page in enumerate(reader.pages):
#             page_num = index + 1
#             text = page.extract_text()
#             if not text or not text.strip():
#                 continue

#             chunks = split_text_into_chunks(text)
#             for chunk in chunks:
#                 vector = get_embedding(chunk)
#                 # Vector ko PostgreSQL format '[0.12, -0.45, ...]' mein bhejna
#                 vector_str = "[" + ",".join(map(str, vector)) + "]"

#                 cur.execute(
#                     """
#                     INSERT INTO document_chunks (document_id, page_number, chunk_text, embedding)
#                     VALUES (%s, %s, %s, %s::vector);
#                     """,
#                     (doc_id, page_num, chunk, vector_str)
#                 )
#                 total_chunks += 1

#         conn.commit()
#         return {
#             "message": "PDF processed and vectors saved!",
#             "document_id": doc_id,
#             "total_chunks_saved": total_chunks
#         }

#     except Exception as e:
#         conn.rollback()
#         raise HTTPException(status_code=500, detail=str(e))
#     finally:
#         cur.close()
#         conn.close()


# import os
# import shutil
# from fastapi import FastAPI, UploadFile, File, Form, HTTPException
# from pydantic import BaseModel
# from pypdf import PdfReader
# from database import get_db_connection
# from ai_utils import split_text_into_chunks, get_embedding, generate_cited_answer

# app = FastAPI(title="CiteRAG API")

# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# class QuestionRequest(BaseModel):
#     document_id: int
#     question: str


# # Home endpoint
# @app.get("/")
# def home():
#     return {"message": "CiteRAG Backend is running!"}

# # PDF upload aur process karne ke liye endpoint
# @app.post("/upload-pdf")
# async def upload_pdf(
#     user_id: int = Form(...),
#     file: UploadFile = File(...)
# ):
#     if not file.filename.endswith(".pdf"):
#         raise HTTPException(status_code=400, detail="Sirf PDF files hi allowed hain!")

#     file_path = os.path.join(UPLOAD_DIR, file.filename)
#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     conn = get_db_connection()
#     cur = conn.cursor()

#     try:
#         cur.execute(
#             """
#             INSERT INTO documents (user_id, file_name, file_path)
#             VALUES (%s, %s, %s)
#             RETURNING id;
#             """,
#             (user_id, file.filename, file_path)
#         )
#         doc_id = cur.fetchone()["id"]

#         reader = PdfReader(file_path)
#         total_chunks = 0

#         for index, page in enumerate(reader.pages):
#             page_num = index + 1
#             text = page.extract_text()
#             if not text or not text.strip():
#                 continue

#             chunks = split_text_into_chunks(text)
#             for chunk in chunks:
#                 vector = get_embedding(chunk)
#                 vector_str = "[" + ",".join(map(str, vector)) + "]"

#                 cur.execute(
#                     """
#                     INSERT INTO document_chunks (document_id, page_number, chunk_text, embedding)
#                     VALUES (%s, %s, %s, %s::vector);
#                     """,
#                     (doc_id, page_num, chunk, vector_str)
#                 )
#                 total_chunks += 1

#         conn.commit()
#         return {
#             "message": "PDF processed and vectors saved!",
#             "document_id": doc_id,
#             "total_chunks_saved": total_chunks
#         }

#     except Exception as e:
#         conn.rollback()
#         raise HTTPException(status_code=500, detail=str(e))
#     finally:
#         cur.close()
#         conn.close()


# # Question ask karne ke liye endpoint
# @app.post("/ask")
# def ask_question(request: QuestionRequest):
#     if not request.question.strip():
#         raise HTTPException(status_code=400, detail="Question khali nahi ho sakta!")

#     # 1. Question ko vector mein badlo
#     question_vector = get_embedding(request.question)
#     vector_str = "[" + ",".join(map(str, question_vector)) + "]"

#     conn = get_db_connection()
#     cur = conn.cursor()

#     try:
#         # 2. pgvector se Top 3 matching chunks dhundho (Cosine Similarity)
#         cur.execute(
#             """
#             SELECT 
#                 page_number, 
#                 chunk_text,
#                 1 - (embedding <=> %s::vector) AS similarity
#             FROM document_chunks
#             WHERE document_id = %s
#             ORDER BY embedding <=> %s::vector
#             LIMIT 3;
#             """,
#             (vector_str, request.document_id, vector_str)
#         )
#         results = cur.fetchall()

#         if not results:
#             return {
#                 "answer": "Is document ke liye koi data nahi mila.",
#                 "confidence": 0.0,
#                 "sources": []
#             }

#         top_similarity = round(float(results[0]["similarity"]), 3)

#         # 3. Anti-Hallucination Threshold Check
#         if top_similarity < 0.35:
#             return {
#                 "answer": "Not found in the uploaded document.",
#                 "confidence": top_similarity,
#                 "sources": []
#             }

#         # 4. Gemini se cited answer generate karwao
#         answer = generate_cited_answer(request.question, results)

#         return {
#             "answer": answer,
#             "confidence": top_similarity,
#             "sources": [
#                 {
#                     "page_number": r["page_number"],
#                     "similarity": round(float(r["similarity"]), 3),
#                     "snippet": r["chunk_text"][:120] + "..."
#                 }
#                 for r in results
#             ]
#         }
#     finally:
#         cur.close()
#         conn.close()



import os
import shutil
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Response, Cookie
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from database import get_db_connection
from ai_utils import split_text_into_chunks, get_embedding, generate_cited_answer
from auth_utils import hash_password, verify_password, create_access_token, decode_access_token

app = FastAPI(title="CiteRAG API")

# React Frontend ko backend se baat karne ki permission dena
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Pydantic models for request validation
class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

# Pydantic models for request validation
class LoginRequest(BaseModel):
    email: str
    password: str

# Pydantic model for question request
class QuestionRequest(BaseModel):
    document_id: int
    question: str

# home endpoint
@app.get("/")
def home():
    return {"message": "CiteRAG Backend is running!"}

# signup endpoint
@app.post("/signup")
def signup(req: SignupRequest, response: Response):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        hashed_pw = hash_password(req.password)
        cur.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
            RETURNING id, name, email;
            """,
            (req.name, req.email, hashed_pw)
        )
        user = cur.fetchone()
        conn.commit()

        token = create_access_token(user["id"], user["email"])
        response.set_cookie(key="access_token", value=token, httponly=True, samesite="lax")
        return {"message": "Signup successful!", "user": user, "token": token}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Email pehle se registered hai ya invalid data hai.")
    finally:
        cur.close()
        conn.close()

# login endpoint
@app.post("/login")
def login(req: LoginRequest, response: Response):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id, name, email, password_hash FROM users WHERE email = %s;", (req.email,))
        user = cur.fetchone()
        if not user or not verify_password(req.password, user["password_hash"]):
            raise HTTPException(status_code=401, detail="Galat email ya password!")

        token = create_access_token(user["id"], user["email"])
        response.set_cookie(key="access_token", value=token, httponly=True, samesite="lax")
        return {
            "message": "Login successful!",
            "user": {"id": user["id"], "name": user["name"], "email": user["email"]},
            "token": token
        }
    finally:
        cur.close()
        conn.close()

# documents ko retrieve karne ke liye endpoint
@app.get("/documents/{user_id}")
def get_user_documents(user_id: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT id, file_name, uploaded_at 
            FROM documents 
            WHERE user_id = %s 
            ORDER BY uploaded_at DESC;
            """,
            (user_id,)
        )
        docs = cur.fetchall()
        return {"documents": docs}
    finally:
        cur.close()
        conn.close()

# pdf upload aur process karne ke liye endpoint
@app.post("/upload-pdf")
async def upload_pdf(
    user_id: int = Form(...),
    file: UploadFile = File(...)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Sirf PDF files hi allowed hain!")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            INSERT INTO documents (user_id, file_name, file_path)
            VALUES (%s, %s, %s)
            RETURNING id;
            """,
            (user_id, file.filename, file_path)
        )
        doc_id = cur.fetchone()["id"]

        reader = PdfReader(file_path)
        total_chunks = 0

        for index, page in enumerate(reader.pages):
            page_num = index + 1
            text = page.extract_text()
            if not text or not text.strip():
                continue

            chunks = split_text_into_chunks(text)
            for chunk in chunks:
                vector = get_embedding(chunk)
                vector_str = "[" + ",".join(map(str, vector)) + "]"

                cur.execute(
                    """
                    INSERT INTO document_chunks (document_id, page_number, chunk_text, embedding)
                    VALUES (%s, %s, %s, %s::vector);
                    """,
                    (doc_id, page_num, chunk, vector_str)
                )
                total_chunks += 1

        conn.commit()
        return {
            "message": "PDF processed and vectors saved!",
            "document_id": doc_id,
            "total_chunks_saved": total_chunks
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

# Question ask karne ke liye endpoint
@app.post("/ask")
def ask_question(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question khali nahi ho sakta!")

    question_vector = get_embedding(request.question)
    vector_str = "[" + ",".join(map(str, question_vector)) + "]"

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT 
                page_number, 
                chunk_text,
                1 - (embedding <=> %s::vector) AS similarity
            FROM document_chunks
            WHERE document_id = %s
            ORDER BY embedding <=> %s::vector
            LIMIT 3;
            """,
            (vector_str, request.document_id, vector_str)
        )
        results = cur.fetchall()

        if not results:
            return {
                "answer": "Is document ke liye koi data nahi mila.",
                "confidence": 0.0,
                "sources": []
            }

        top_similarity = round(float(results[0]["similarity"]), 3)

        if top_similarity < 0.45:
            return {
                "answer": "Not found in the uploaded document.",
                "confidence": top_similarity,
                "sources": []
            }

        answer = generate_cited_answer(request.question, results)

        return {
            "answer": answer,
            "confidence": top_similarity,
            "sources": [
                {
                    "page_number": r["page_number"],
                    "similarity": round(float(r["similarity"]), 3),
                    "snippet": r["chunk_text"][:120] + "..."
                }
                for r in results
            ]
        }
    finally:
        cur.close()
        conn.close()