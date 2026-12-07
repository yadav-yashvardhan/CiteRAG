import { useState, useEffect } from "react";
import api from "./api";
import { FileText, Upload, Send, LogOut, BookOpen, ShieldCheck, Loader2 } from "lucide-react";

export default function App() {
  // Auth States
  const [user, setUser] = useState(null);
  const [isSignup, setIsSignup] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [authError, setAuthError] = useState("");

  // Workspace States
  const [documents, setDocuments] = useState([]);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [uploading, setUploading] = useState(false);

  // Chat States
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [asking, setAsking] = useState(false);

  // User login hone par uski uploaded PDFs fetch karna
  useEffect(() => {
    if (user) {
      fetchDocuments();
    }
  }, [user]);

  const fetchDocuments = async () => {
    try {
      const res = await api.get(`/documents/${user.id}`);
      setDocuments(res.data.documents);
      if (res.data.documents.length > 0 && !selectedDoc) {
        setSelectedDoc(res.data.documents[0]);
      }
    } catch (err) {
      console.error("Documents fetch error:", err);
    }
  };

  // Login / Signup Handler
  const handleAuth = async (e) => {
    e.preventDefault();
    setAuthError("");
    try {
      const endpoint = isSignup ? "/signup" : "/login";
      const payload = isSignup ? { name, email, password } : { email, password };
      const res = await api.post(endpoint, payload);
      setUser(res.data.user);
    } catch (err) {
      setAuthError(err.response?.data?.detail || "Authentication failed!");
    }
  };

  // PDF Upload Handler
  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("user_id", user.id);
    formData.append("file", file);

    setUploading(true);
    try {
      const res = await api.post("/upload-pdf", formData);
      await fetchDocuments();
      alert(`PDF uploaded! ${res.data.total_chunks_saved} chunks indexed.`);
    } catch (err) {
      alert(err.response?.data?.detail || "Upload failed!");
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  };

  // Ask Question Handler
  const handleAsk = async (e) => {
    e.preventDefault();
    if (!question.trim() || !selectedDoc) return;

    const currentQuestion = question;
    setQuestion("");
    setMessages((prev) => [...prev, { role: "user", text: currentQuestion }]);
    setAsking(true);

    try {
      const res = await api.post("/ask", {
        document_id: selectedDoc.id,
        question: currentQuestion,
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "ai",
          text: res.data.answer,
          confidence: res.data.confidence,
          sources: res.data.sources,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "ai", text: "Error generating answer. Please try again.", confidence: 0, sources: [] },
      ]);
    } finally {
      setAsking(false);
    }
  };

  // SCREEN 1: Login / Signup Screen
  if (!user) {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-4">
        <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-xl">
          <div className="flex items-center gap-2 mb-6 justify-center">
            <BookOpen className="w-8 h-8 text-indigo-400" />
            <h1 className="text-2xl font-bold tracking-tight">CiteRAG</h1>
          </div>
          <p className="text-slate-400 text-sm text-center mb-6">
            Source-Grounded Document Intelligence Assistant
          </p>

          {authError && (
            <div className="bg-red-500/10 border border-red-500/40 text-red-400 text-sm p-3 rounded-lg mb-4">
              {authError}
            </div>
          )}

          <form onSubmit={handleAuth} className="space-y-4">
            {isSignup && (
              <div>
                <label className="block text-xs text-slate-400 mb-1">Full Name</label>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500"
                  placeholder="Yashvardhan"
                />
              </div>
            )}
            <div>
              <label className="block text-xs text-slate-400 mb-1">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500"
                placeholder="you@example.com"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Password</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500"
                placeholder="••••••••"
              />
            </div>
            <button
              type="submit"
              className="w-full bg-indigo-600 hover:bg-indigo-500 font-medium py-2.5 rounded-lg text-sm transition cursor-pointer"
            >
              {isSignup ? "Create Account" : "Sign In"}
            </button>
          </form>

          <p className="text-center text-xs text-slate-400 mt-6">
            {isSignup ? "Already have an account?" : "Don't have an account?"}{" "}
            <button
              onClick={() => setIsSignup(!isSignup)}
              className="text-indigo-400 hover:underline font-medium cursor-pointer"
            >
              {isSignup ? "Sign In" : "Sign Up"}
            </button>
          </p>
        </div>
      </div>
    );
  }

  // SCREEN 2: Main Split-Screen Workspace
  return (
    <div className="h-screen bg-slate-950 text-slate-100 flex overflow-hidden">
      {/* Left Sidebar: Documents */}
      <aside className="w-72 bg-slate-900 border-r border-slate-800 flex flex-col">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-indigo-400" />
            <span className="font-bold text-lg">CiteRAG</span>
          </div>
          <button
            onClick={() => {
              setUser(null);
              setDocuments([]);
              setSelectedDoc(null);
              setMessages([]);
            }}
            title="Logout"
            className="text-slate-400 hover:text-red-400 transition cursor-pointer"
          >
            <LogOut className="w-5 h-5" />
          </button>
        </div>

        {/* Upload Button */}
        <div className="p-4">
          <label className="flex items-center justify-center gap-2 w-full bg-indigo-600 hover:bg-indigo-500 text-sm font-medium py-2.5 px-4 rounded-lg cursor-pointer transition">
            {uploading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Indexing PDF...</span>
              </>
            ) : (
              <>
                <Upload className="w-4 h-4" />
                <span>Upload PDF</span>
              </>
            )}
            <input
              type="file"
              accept=".pdf"
              disabled={uploading}
              onChange={handleFileUpload}
              className="hidden"
            />
          </label>
        </div>

        {/* Document List */}
        <div className="flex-1 overflow-y-auto px-3 space-y-1">
          <p className="text-xs font-semibold text-slate-500 uppercase px-2 mb-2">
            Your Documents ({documents.length})
          </p>
          {documents.map((doc) => (
            <button
              key={doc.id}
              onClick={() => {
                setSelectedDoc(doc);
                setMessages([]);
              }}
              className={`w-full flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-left text-sm transition cursor-pointer ${
                selectedDoc?.id === doc.id
                  ? "bg-indigo-600/20 text-indigo-300 border border-indigo-500/30"
                  : "text-slate-300 hover:bg-slate-800"
              }`}
            >
              <FileText className="w-4 h-4 shrink-0" />
              <span className="truncate">{doc.file_name}</span>
            </button>
          ))}
        </div>

        <div className="p-4 border-t border-slate-800 text-xs text-slate-400">
          Logged in as <span className="text-slate-200 font-medium">{user.name}</span>
        </div>
      </aside>

      {/* Right Chat Area */}
      <main className="flex-1 flex flex-col">
        {/* Top Header */}
        <header className="h-14 border-b border-slate-800 px-6 flex items-center justify-between bg-slate-900/50">
          <div className="flex items-center gap-2">
            <span className="text-sm text-slate-400">Active Document:</span>
            <span className="text-sm font-semibold text-indigo-300">
              {selectedDoc ? selectedDoc.file_name : "No PDF selected"}
            </span>
          </div>
          <div className="flex items-center gap-1.5 text-xs text-emerald-400 bg-emerald-500/10 px-2.5 py-1 rounded-full border border-emerald-500/20">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Citation Guard Active</span>
          </div>
        </header>

        {/* Messages Feed */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {!selectedDoc ? (
            <div className="h-full flex items-center justify-center text-slate-500 text-sm">
              Upload a PDF from the left sidebar to start asking cited questions.
            </div>
          ) : messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto">
              <BookOpen className="w-10 h-10 text-indigo-400/60 mb-3" />
              <h2 className="text-lg font-semibold text-slate-200">Ask anything about {selectedDoc.file_name}</h2>
              <p className="text-xs text-slate-400 mt-1">
                Every answer is strictly grounded in your document with page-level citations and similarity confidence scores.
              </p>
            </div>
          ) : (
            messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex flex-col max-w-3xl ${
                  msg.role === "user" ? "ml-auto items-end" : "mr-auto items-start"
                }`}
              >
                <div
                  className={`px-4 py-3 rounded-2xl text-sm leading-relaxed ${
                    msg.role === "user"
                      ? "bg-indigo-600 text-white"
                      : "bg-slate-900 border border-slate-800 text-slate-200"
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.text}</p>

                  {/* Confidence & Citations Footer for AI Messages */}
                  {msg.role === "ai" && (
                    <div className="mt-3 pt-3 border-t border-slate-800 space-y-2">
                      <div className="flex items-center gap-2 text-xs">
                        <span className="text-slate-400">Match Confidence:</span>
                        <span
                          className={`px-2 py-0.5 rounded font-medium ${
                            msg.confidence >= 0.5
                              ? "bg-emerald-500/15 text-emerald-400"
                              : msg.confidence >= 0.35
                              ? "bg-amber-500/15 text-amber-400"
                              : "bg-red-500/15 text-red-400"
                          }`}
                        >
                          {(msg.confidence * 100).toFixed(1)}%
                        </span>
                      </div>

                      {msg.sources && msg.sources.length > 0 && (
                        <div className="space-y-1.5">
                          <p className="text-xs font-medium text-slate-400">Retrieved Sources:</p>
                          <div className="grid gap-1.5">
                            {msg.sources.map((src, sIdx) => (
                              <div
                                key={sIdx}
                                className="text-xs bg-slate-950/70 border border-slate-800/80 rounded-lg p-2 text-slate-300"
                              >
                                <span className="font-semibold text-indigo-400 mr-2">
                                  [Page {src.page_number}]
                                </span>
                                <span className="text-slate-400">{src.snippet}</span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))
          )}
        </div>

        {/* Bottom Input Box */}
        <form onSubmit={handleAsk} className="p-4 border-t border-slate-800 bg-slate-900/50">
          <div className="max-w-3xl mx-auto flex gap-2">
            <input
              type="text"
              disabled={!selectedDoc || asking}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder={
                selectedDoc
                  ? "Ask a question from this document..."
                  : "Upload a PDF first..."
              }
              className="flex-1 bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-indigo-500 disabled:opacity-50"
            />
            <button
              type="submit"
              disabled={!selectedDoc || asking || !question.trim()}
              className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-5 rounded-xl flex items-center justify-center transition cursor-pointer"
            >
              {asking ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}