import { motion } from 'framer-motion';
import { LogOut, User, FileText, MessageCircle } from 'lucide-react';
import { logout } from '../services/firebase';
import type { User as FirebaseUser } from 'firebase/auth';
import jsPDF from 'jspdf';
import { useNavigate } from 'react-router-dom';

interface HeaderProps {
  user: FirebaseUser | null;
  onUserChange: (user: FirebaseUser | null) => void;
  onOpenChat?: () => void;
}

export default function Header({ user, onUserChange, onOpenChat }: HeaderProps) {
  const navigate = useNavigate();
  const handleLogin = () => {
    navigate('/login');
  };

  const handleLogout = async () => {
    try {
      await logout();
      onUserChange(null);
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  const exportReport = () => {
    const doc = new jsPDF();
    doc.setFontSize(20);
    doc.text('Space Biology Knowledge Engine Report', 20, 20);
    doc.setFontSize(12);
    doc.text('Generated on: ' + new Date().toLocaleDateString(), 20, 30);
    doc.text('User: ' + (user?.displayName || 'Guest'), 20, 40);
    doc.save('space-biology-report.pdf');
  };

  return (
    <motion.header
      initial={{ y: -100, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className="glass-card p-4 mb-6 flex justify-between items-center"
    >
      <h1 className="text-2xl font-bold glow-text">
        Space Biology Knowledge Engine
      </h1>
      
      <div className="flex items-center gap-4">
        {user ? (
          <>
            <div className="flex items-center gap-2">
              <img
                src={user.photoURL || ''}
                alt={user.displayName || 'User'}
                className="w-10 h-10 rounded-full border-2 border-glow-blue"
              />
              <span className="text-sm">{user.displayName}</span>
            </div>
            <button
              onClick={onOpenChat}
              className="px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg flex items-center gap-2 transition-all shadow-glow-purple"
            >
              <MessageCircle size={18} />
              Chat
            </button>
            <button
              onClick={exportReport}
              className="px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg flex items-center gap-2 transition-all"
            >
              <FileText size={18} />
              Export Report
            </button>
            <button
              onClick={handleLogout}
              className="px-4 py-2 bg-red-600 hover:bg-red-700 rounded-lg flex items-center gap-2 transition-all"
            >
              <LogOut size={18} />
              Logout
            </button>
          </>
        ) : (
          <button
            onClick={handleLogin}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg flex items-center gap-2 transition-all shadow-glow-blue"
          >
            <User size={18} />
            My Logbook
          </button>
        )}
        {!user && (
          <button
            onClick={onOpenChat}
            className="px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg flex items-center gap-2 transition-all shadow-glow-purple"
          >
            <MessageCircle size={18} />
            Chat
          </button>
        )}
      </div>
    </motion.header>
  );
}
