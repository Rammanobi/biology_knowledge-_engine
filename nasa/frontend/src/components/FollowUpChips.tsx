import { motion } from 'framer-motion';

const followUpQuestions = [
  "What are the effects of microgravity?",
  "How does space affect bone density?",
  "Tell me about muscle atrophy in space",
  "What organisms are studied in space?",
];

interface FollowUpChipsProps {
  onQuestionClick: (question: string) => void;
}

export default function FollowUpChips({ onQuestionClick }: FollowUpChipsProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-wrap gap-3 mb-6"
    >
      {followUpQuestions.map((question, index) => (
        <motion.button
          key={index}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => onQuestionClick(question)}
          className="px-4 py-2 bg-blue-600/20 border border-blue-500/50 rounded-full text-sm hover:bg-blue-600/30 transition-all"
        >
          {question}
        </motion.button>
      ))}
    </motion.div>
  );
}
