import { motion } from 'framer-motion';
import { ExternalLink, Calendar, Dna } from 'lucide-react';
import type { Paper } from '../services/api';

interface ResultCardProps {
  paper: Paper;
  index: number;
}

export default function ResultCard({ paper, index }: ResultCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="glass-card p-6 hover:border-glow-purple transition-all cursor-pointer group"
    >
      <div className="flex justify-between items-start mb-3">
        <h3 className="text-lg font-semibold text-glow-blue group-hover:text-glow-purple transition-colors">
          {paper.title}
        </h3>
        {paper.similarity_score && (
          <span className="px-3 py-1 bg-green-500/20 text-green-400 rounded-full text-sm">
            {(paper.similarity_score * 100).toFixed(0)}% match
          </span>
        )}
      </div>
      
      <p className="text-gray-300 text-sm mb-4 line-clamp-3">
        {paper.snippet || paper.abstract}
      </p>
      
      <div className="flex items-center gap-4 text-sm text-gray-400">
        {paper.year && (
          <div className="flex items-center gap-1">
            <Calendar size={16} />
            <span>{paper.year}</span>
          </div>
        )}
        
        {paper.organism && (
          <div className="flex items-center gap-1">
            <Dna size={16} />
            <span className="capitalize">{paper.organism}</span>
          </div>
        )}
        
        {paper.link && (
          <a
            href={paper.link}
            target="_blank"
            rel="noopener noreferrer"
            className="ml-auto flex items-center gap-1 text-blue-400 hover:text-blue-300 transition-colors"
          >
            <span>View Paper</span>
            <ExternalLink size={16} />
          </a>
        )}
      </div>
    </motion.div>
  );
}
