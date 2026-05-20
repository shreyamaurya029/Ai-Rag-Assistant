import { useState } from "react";
import axios from "axios";
import "./App.css";

interface Message {
  role: "user" | "ai";
  content: string;
}

function App() {
  const [question, setQuestion] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const uploadPDF = async () => {
    if (!selectedFile) {
      alert("Please select a PDF first");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      await axios.post(
        "http://127.0.0.1:8000/upload",
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      alert("PDF uploaded successfully!");

    } catch (error) {
      console.error(error);
      alert("Error uploading PDF");
    }
  };

  const askQuestion = async () => {
    if (!question.trim()) return;

    const userMessage: Message = {
      role: "user",
      content: question,
    };

    setMessages((prev) => [...prev, userMessage]);

    const currentQuestion = question;

    setQuestion("");
    setLoading(true);

    try {
      const response = await axios.post(
        "http://127.0.0.1:8000/ask",
        {
          question: currentQuestion,
        }
      );

      const aiMessage: Message = {
        role: "ai",
        content: response.data.answer,
      };

      setMessages((prev) => [...prev, aiMessage]);

    } catch (error) {
      console.error(error);

      setMessages((prev) => [
        ...prev,
        {
          role: "ai",
          content: "Error getting AI response",
        },
      ]);
    }

    setLoading(false);
  };

  return (
    <div className="app">
      <div className="container">

        <h1 className="title">
          AI PDF Assistant
        </h1>

        <div className="chat-box">

          {messages.length === 0 && (
            <div className="empty-chat">
              Ask questions from your uploaded PDF...
            </div>
          )}

          {messages.map((msg, index) => (
            <div
              key={index}
              className={
                msg.role === "user"
                  ? "message user-message"
                  : "message ai-message"
              }
            >
              {msg.content}
            </div>
          ))}

          {loading && (
            <div className="thinking">
              AI is thinking...
            </div>
          )}

        </div>

        <div className="upload-section">

          <input
            type="file"
            accept=".pdf"
            onChange={(e) => {
              if (e.target.files && e.target.files[0]) {
                setSelectedFile(e.target.files[0]);
              }
            }}
            className="file-input"
          />

          <button
            onClick={uploadPDF}
            className="upload-btn"
          >
            Upload PDF
          </button>

        </div>

        <div className="question-section">

          <textarea
            rows={3}
            placeholder="Ask something from your PDF..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            className="question-input"
          />

          <button
            onClick={askQuestion}
            className="ask-btn"
          >
            Ask AI
          </button>

        </div>

      </div>
    </div>
  );
}

export default App;