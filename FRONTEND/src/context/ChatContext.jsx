import React, {
  createContext,
  useState,
  useCallback,
  useEffect,
  useMemo,
} from "react";
import chatService from "../services/chat";
import { useAuthContext } from "../hooks/useAuth";

export const ChatContext = createContext(null);

export function ChatProvider({ children }) {
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const { user, token } = useAuthContext();

  // Fetch recent chats for the signed-in user
  const refreshHistory = useCallback(async () => {
    if (!user?.id || !token) {
      setHistory([]);
      return;
    }

    setHistoryLoading(true);
    try {
      const items = await chatService.getHistory(user.id);
      setHistory(Array.isArray(items) ? items : []);
    } catch (err) {
      console.error("Failed to load recent chats:", err);
    } finally {
      setHistoryLoading(false);
    }
  }, [user?.id, token]);

  useEffect(() => {
    refreshHistory();
  }, [refreshHistory]);

  // Reset active thread for a new conversation
  const newChat = useCallback(() => {
    setMessages([]);
  }, []);

  // Load a saved conversation record into the active chat window
  const selectHistoryItem = useCallback((item) => {
    if (!item) return;

    setMessages([
      {
        id: `user-${item.id}`,
        role: "user",
        content: item.user_message,
        created_at: item.created_at,
      },
      {
        id: `assistant-${item.id}`,
        role: "assistant",
        content: item.ai_response,
        created_at: item.created_at,
      },
    ]);
  }, []);

  // Send a message to the backend and append the returned reply
  const sendMessage = useCallback(
    async (content) => {
      if (!content || !content.trim()) return;
      if (!user?.id || !token) return;

      const trimmedContent = content.trim();
      const userMessage = {
        id: `user-${Date.now()}`,
        role: "user",
        content: trimmedContent,
        created_at: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setLoading(true);

      try {
        const response = await chatService.sendMessage(
          trimmedContent,
          user.id,
          token
        );

        const replyText =
          response?.ai_response ||
          response?.response ||
          response?.reply ||
          response?.message;

        if (!replyText) {
          throw new Error("Server returned an empty response.");
        }

        const assistantMessage = {
          id: `assistant-${response?.id || Date.now()}`,
          role: "assistant",
          content: replyText,
          created_at: response?.created_at || new Date().toISOString(),
        };

        setMessages((prev) => [...prev, assistantMessage]);

        if (response?.id) {
          setHistory((prev) => [response, ...prev]);
        } else {
          refreshHistory();
        }
      } catch (err) {
        console.error("Chat error:", err);
        const detail = err.response?.data?.detail;
        const formattedDetail = Array.isArray(detail)
          ? detail.map((item) => item?.msg || "Request error.").join(" ")
          : detail;

        const errorMessage = {
          id: `err-${Date.now()}`,
          role: "assistant",
          content:
            formattedDetail ||
            err.message ||
            "Unable to reach the backend server.",
          isError: true,
          created_at: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, errorMessage]);
      } finally {
        setLoading(false);
      }
    },
    [user?.id, token, refreshHistory]
  );

  const value = useMemo(
    () => ({
      messages,
      history,
      loading,
      historyLoading,
      sendMessage,
      newChat,
      refreshHistory,
      selectHistoryItem,
      setMessages,
    }),
    [
      messages,
      history,
      loading,
      historyLoading,
      sendMessage,
      newChat,
      refreshHistory,
      selectHistoryItem,
    ]
  );

  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>;
}

export default ChatContext;
