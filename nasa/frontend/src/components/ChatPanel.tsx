import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Send, Loader2 } from 'lucide-react';
import { chatWithEngine } from '../services/api';
import { saveMessage, subscribeToMessages } from '../services/firebase';
import type { User as FirebaseUser } from 'firebase/auth';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface ChatPanelProps {
  isOpen: boolean;
  onClose: () => void;
  user: FirebaseUser | null;
  rememberSession: boolean;
}

export default function ChatPanel({ isOpen, onClose, user, rememberSession }: ChatPanelProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const sessionId = user?.uid || 'guest';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      role: 'user',
      content: input.trim(),
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await chatWithEngine(input.trim(), rememberSession ? sessionId : 'temp');
      
      const aiMessage: Message = {
        role: 'assistant',
        content: response.answer,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMessage]);
      if (rememberSession) {
        // persist both user and ai messages
        saveMessage(sessionId, userMessage);
        saveMessage(sessionId, aiMessage);
      }
    } catch (e) {
      const errMsg: Message = {
        role: 'assistant',
        content: 'Sorry, I could not process that. Please try again.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setIsLoading(false);
    }
  
  };

  // Subscribe to messages from Firestore when panel is open and remembering
  useEffect(() => {
    if (!isOpen || !rememberSession) return;
    const unsub = subscribeToMessages(sessionId, (msgs) => setMessages(msgs));
    return () => unsub && unsub();
  }, [isOpen, rememberSession, sessionId]);

  const onKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Overlay */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 0.4 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black z-40"
            onClick={onClose}
          />

          {/* Panel */}
          <motion.aside
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', stiffness: 260, damping: 30 }}
            className="fixed top-0 right-0 h-full w-full sm:w-[420px] z-50 glass-card bg-space-dark/80 backdrop-blur-2xl flex flex-col"
          >
            {/* Header */}
            <div className="p-4 border-b border-white/10 flex items-center justify-between">
              <div className="font-semibold">Assistant</div>
              <button onClick={onClose} className="p-2 hover:bg-white/10 rounded-lg">
                <X size={18} />
              </button>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {messages.map((m, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`max-w-[85%] p-3 rounded-2xl ${
                    m.role === 'user'
                      ? 'ml-auto bg-blue-600 text-white shadow-glow-blue'
                      : 'bg-purple-600/80 text-white shadow-glow-purple'
                  }`}
                >
                  {m.content}
                </motion.div>
              ))}
              {isLoading && (
                <div className="flex items-center gap-2 text-sm text-gray-300"><Loader2 className="animate-spin" size={16}/> Thinking…</div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Composer */}
            <div className="p-3 border-t border-white/10 flex gap-2">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={onKeyDown}
                placeholder="Ask anything about space biology…"
                className="flex-1 px-3 py-2 rounded-xl bg-white/10 border border-white/10 focus:outline-none focus:border-glow-purple"
              />
              <button
                onClick={sendMessage}
                disabled={isLoading || !input.trim()}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-purple-600 to-blue-600 disabled:opacity-50"
              >
                <Send size={16} />
              </button>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
}
