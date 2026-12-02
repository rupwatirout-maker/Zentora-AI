import { useEffect, useRef, useState } from "react";
import { ArrowUp, Loader2, Mic, MicOff, Paperclip } from "lucide-react";
import { useChatContext } from "../../hooks/useChat";
import { useAuthContext } from "../../hooks/useAuth";
import uploadService from "../../services/upload";

export default function ChatInput() {
  const [message, setMessage] = useState("");
  const [uploading, setUploading] = useState(false);
  const [listening, setListening] = useState(false);
  const [inputNotice, setInputNotice] = useState("");
  const fileInputRef = useRef(null);
  const recognitionRef = useRef(null);

  const { sendMessage, loading } = useChatContext();
  const { user, token } = useAuthContext();

  // Clean up speech recognition session if component unmounts
  useEffect(() => {
    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
        recognitionRef.current = null;
      }
    };
  }, []);

  // Submit current text message
  const handleSubmit = async (e) => {
    e?.preventDefault();
    const trimmed = message.trim();
    if (!trimmed || loading || uploading) return;

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
    }

    setInputNotice("");
    setMessage("");
    await sendMessage(trimmed);
  };

  // Submit on Enter while allowing Shift+Enter for new lines
  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  // Upload selected document and summarize it in chat
  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file || !user?.id || !token) return;

    setInputNotice("");
    setUploading(true);
    try {
      await uploadService.upload(file, user.id);
      await sendMessage(
        `Please summarize the uploaded document "${file.name}" and list its key points.`
      );
    } catch (err) {
      console.error("Upload error:", err);
      const detail = err.response?.data?.detail;
      const formattedDetail = Array.isArray(detail)
        ? detail.map((item) => item?.msg || "Upload failed.").join(" ")
        : detail;
      setInputNotice(formattedDetail || err.message || "Failed to upload file.");
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  // Start or stop browser voice dictation into the chat input box
  const handleToggleVoice = () => {
    setInputNotice("");

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }

    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      setInputNotice(
        "Voice typing is not supported in this browser. Use Chrome or Edge."
      );
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = true;
    recognition.continuous = false;

    const baseText = message.trim();

    recognition.onresult = (event) => {
      let transcript = "";
      for (let i = 0; i < event.results.length; i += 1) {
        transcript += event.results[i][0].transcript;
      }
      const combined = baseText
        ? `${baseText} ${transcript.trim()}`
        : transcript.trim();
      setMessage(combined);
    };

    recognition.onerror = (event) => {
      setListening(false);
      if (event.error === "not-allowed") {
        setInputNotice(
          "Microphone access was blocked. Allow microphone permission in the browser."
        );
      } else if (event.error !== "aborted") {
        setInputNotice(`Voice input error: ${event.error}`);
      }
    };

    recognition.onend = () => {
      setListening(false);
      recognitionRef.current = null;
    };

    recognitionRef.current = recognition;
    setListening(true);
    recognition.start();
  };

  return (
    <div className="w-full min-w-0 p-4 sm:p-6 bg-[#030712] border-t border-white/5 shrink-0">
      <div className="max-w-4xl w-full min-w-0 mx-auto">
        {inputNotice && (
          <div className="mb-2 px-3 py-2 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-300">
            {inputNotice}
          </div>
        )}

        <form
          onSubmit={handleSubmit}
          className="relative w-full min-w-0 flex items-center gap-1 bg-[#090d1a] border border-white/10 focus-within:border-purple-500/50 rounded-2xl p-2 shadow-2xl transition"
        >
          {/* File Upload Attachment Button */}
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileUpload}
            className="hidden"
            accept=".pdf,.docx,.txt"
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading || loading}
            title="Upload PDF, DOCX, or TXT document"
            aria-label="Upload document"
            className="p-2.5 rounded-xl text-slate-400 hover:text-white hover:bg-white/5 transition disabled:opacity-40 shrink-0"
          >
            {uploading ? (
              <Loader2 size={18} className="animate-spin text-purple-400" />
            ) : (
              <Paperclip size={18} />
            )}
          </button>

          {/* Text input */}
          <textarea
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
            disabled={loading || uploading}
            placeholder={
              listening
                ? "Listening... speak now"
                : loading
                ? "Zentora AI is generating a response..."
                : uploading
                ? "Uploading and indexing document..."
                : "Message Zentora AI..."
            }
            className="flex-1 min-w-0 bg-transparent border-none text-white text-xs sm:text-sm px-2 py-2 outline-none resize-none placeholder:text-slate-500 max-h-32"
          />

          {/* Voice Dictation Button */}
          <button
            type="button"
            onClick={handleToggleVoice}
            disabled={loading || uploading}
            title={listening ? "Stop voice input" : "Start voice input"}
            aria-label={listening ? "Stop voice input" : "Start voice input"}
            className={`p-2 rounded-xl transition disabled:opacity-40 shrink-0 ${
              listening
                ? "bg-red-500/20 text-red-400 hover:bg-red-500/30 animate-pulse"
                : "text-slate-400 hover:text-white hover:bg-white/5"
            }`}
          >
            {listening ? <MicOff size={18} /> : <Mic size={18} />}
          </button>

          {/* Send Button */}
          <button
            type="submit"
            disabled={!message.trim() || loading || uploading}
            aria-label="Send message"
            className="w-8 h-8 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white flex items-center justify-center transition disabled:opacity-30 disabled:pointer-events-none shrink-0 shadow-md shadow-blue-900/30"
          >
            <ArrowUp size={16} />
          </button>
        </form>

        {/* Disclaimer text */}
        <p className="text-[10px] text-slate-500 text-center mt-2 font-mono">
          Zentora AI can make mistakes. Verify important information.
        </p>
      </div>
    </div>
  );
}
