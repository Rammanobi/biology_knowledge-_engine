import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import type { User as FirebaseUser } from 'firebase/auth';
import { onAuthStateChanged } from 'firebase/auth';
import { auth } from '../services/firebase';
import Header from '../components/Header';
import SearchBar from '../components/SearchBar';
import ResultCard from '../components/ResultCard';
import Filters from '../components/Filters';
import TrendsChart from '../components/TrendsChart';
import OrganismPie from '../components/OrganismPie';
import ConstellationMap from '../components/ConstellationMap';
import FollowUpChips from '../components/FollowUpChips';
import ChatPanel from '../components/ChatPanel';
import { searchPapers, getTrends } from '../services/api';
import type { Paper, SearchFilters } from '../services/api';

export default function Home() {
  const [user, setUser] = useState<FirebaseUser | null>(null);
  const [results, setResults] = useState<Paper[]>([]);
  const [trends, setTrends] = useState<any>(null);
  const [filters, setFilters] = useState<any>({});
  const [isLoading, setIsLoading] = useState(false);
  const [summary, setSummary] = useState('');
  const [isChatOpen, setIsChatOpen] = useState(false);

  useEffect(() => {
    loadTrends();
  }, []);

  // Keep user state in sync with Firebase Auth
  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, (u) => setUser(u));
    return () => unsubscribe();
  }, []);

  const loadTrends = async () => {
    try {
      const data = await getTrends();
      setTrends(data);
    } catch (error) {
      console.error('Failed to load trends:', error);
    }
  };

  const handleSearch = async (query: string) => {
    setIsLoading(true);
    try {
      const searchFilters: SearchFilters = {};
      if (filters.organism) searchFilters.organism = filters.organism;
      if (filters.yearRange) {
        searchFilters.year_min = filters.yearRange[0];
        searchFilters.year_max = filters.yearRange[1];
      }

      const sessionId = filters.rememberSession ? user?.uid || 'guest' : null;
      const data = await searchPapers(query, searchFilters, sessionId);
      
      setResults(data);
      setSummary(`Found ${data.length} papers related to "${query}"`);
    } catch (error) {
      console.error('Search failed:', error);
      setSummary('Search failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-7xl mx-auto">
        <Header user={user} onUserChange={setUser} onOpenChat={() => setIsChatOpen(true)} />
        
        {/* Hero Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <div className="inline-block mb-6">
            <div className="text-6xl font-bold glow-text mb-2">
              SPACE BIOLOGY
            </div>
            <div className="text-sm text-gray-400">Knowledge Engine</div>
          </div>
          
          <SearchBar onSearch={handleSearch} isLoading={isLoading} />
          
          {summary && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="glass-card p-4 mb-4"
            >
              <p className="text-sm text-gray-300">{summary}</p>
            </motion.div>
          )}
          
          <FollowUpChips onQuestionClick={handleSearch} />
        </motion.div>

        {/* Main Content */}
        <div className="grid grid-cols-12 gap-6">
          {/* Filters Sidebar */}
          <div className="col-span-3">
            <Filters onFilterChange={setFilters} />
          </div>
          
          {/* Results & Charts */}
          <div className="col-span-9 space-y-6">
            {/* Search Results */}
            {results.length > 0 && (
              <div className="space-y-4">
                <h2 className="text-2xl font-semibold">Search Results</h2>
                {results.map((paper, index) => (
                  <ResultCard key={paper.pmcid} paper={paper} index={index} />
                ))}
              </div>
            )}
            
            {/* Charts */}
            {trends && (
              <div className="grid grid-cols-2 gap-6">
                <TrendsChart data={trends.yearly} />
                <OrganismPie data={trends.organisms} />
              </div>
            )}
            
            {/* Constellation Map */}
            {results.length > 0 && (
              <ConstellationMap papers={results} />
            )}
          </div>
        </div>
        <ChatPanel
          isOpen={isChatOpen}
          onClose={() => setIsChatOpen(false)}
          user={user}
          rememberSession={!!filters.rememberSession}
        />
      </div>
    </div>
  );
}
