import { useState } from 'react';
import { motion } from 'framer-motion';
import { Search, Mic } from 'lucide-react';

interface SearchBarProps {
  onSearch: (query: string) => void;
  isLoading: boolean;
}

export default function SearchBar({ onSearch, isLoading }: SearchBarProps) {
  const [query, setQuery] = useState('');
  const [isListening, setIsListening] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query);
    }
  };

  const startVoiceRecognition = () => {
    if ('webkitSpeechRecognition' in window) {
      const recognition = new (window as any).webkitSpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = false;

      recognition.onstart = () => setIsListening(true);
      recognition.onend = () => setIsListening(false);
      
      recognition.onresult = (event: any) => {
        const transcript = event.results[0][0].transcript;
        setQuery(transcript);
        onSearch(transcript);
      };

      recognition.start();
    } else {
      alert('Voice recognition not supported in this browser');
    }
  };

  return (
    <motion.div
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      className="relative mb-8"
    >
      <form onSubmit={handleSubmit} className="relative">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask about space biology experiments..."
          className="w-full px-6 py-4 pr-24 bg-white/10 backdrop-blur-md border-2 border-glow-blue rounded-2xl text-white placeholder-gray-400 focus:outline-none focus:border-glow-purple shadow-glow-blue transition-all"
          disabled={isLoading}
        />
        
        <div className="absolute right-2 top-1/2 -translate-y-1/2 flex gap-2">
          <button
            type="button"
            onClick={startVoiceRecognition}
            className={`p-3 rounded-xl transition-all ${
              isListening
                ? 'bg-red-500 animate-pulse'
                : 'bg-purple-600 hover:bg-purple-700'
            }`}
          >
            <Mic size={20} />
          </button>
          
          <button
            type="submit"
            disabled={isLoading}
            className="p-3 bg-blue-600 hover:bg-blue-700 rounded-xl transition-all disabled:opacity-50"
          >
            <Search size={20} />
          </button>
        </div>
      </form>
    </motion.div>
  );
}
