# 🚀 Phase 4 - Frontend Implementation Guide

## Premium Galaxy-Themed Space Biology Knowledge Engine

This guide provides complete code for building the frontend shown in your reference image.

---

## 📋 Table of Contents
1. [Project Setup](#project-setup)
2. [Tech Stack](#tech-stack)
3. [File Structure](#file-structure)
4. [Component Code](#component-code)
5. [Styling & Theme](#styling--theme)
6. [Backend Integration](#backend-integration)
7. [Deployment](#deployment)

---

## 🎯 Project Setup

### Step 1: Create React + Vite Project

```bash
# Navigate to nasa folder
cd "c:\frontend partice\nasa"

# Create frontend project
npm create vite@latest frontend -- --template react

# Navigate to frontend
cd frontend

# Install dependencies
npm install
```

### Step 2: Install Required Packages

```bash
npm install tailwindcss postcss autoprefixer
npm install framer-motion
npm install recharts
npm install d3
npm install firebase
npm install axios
npm install lucide-react
npm install react-router-dom
npm install jspdf
```

### Step 3: Initialize Tailwind CSS

```bash
npx tailwindcss init -p
```

---

## ⚙️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **React 18** | UI framework |
| **Vite** | Build tool (fast HMR) |
| **TailwindCSS** | Utility-first styling |
| **Framer Motion** | Animations & transitions |
| **Recharts** | Charts (line, pie) |
| **D3.js** | Constellation map |
| **Firebase** | Auth + Hosting |
| **Axios** | API calls to FastAPI backend |
| **Lucide React** | Icons |
| **jsPDF** | Export reports |

---

## 📂 File Structure

```
frontend/
├── public/
│   └── stars-bg.jpg
├── src/
│   ├── components/
│   │   ├── Header.jsx
│   │   ├── SearchBar.jsx
│   │   ├── ResultCard.jsx
│   │   ├── Filters.jsx
│   │   ├── TrendsChart.jsx
│   │   ├── OrganismPie.jsx
│   │   ├── ConstellationMap.jsx
│   │   └── FollowUpChips.jsx
│   ├── pages/
│   │   ├── Home.jsx
│   │   └── Dashboard.jsx
│   ├── services/
│   │   ├── api.js
│   │   └── firebase.js
│   ├── styles/
│   │   └── galaxy.css
│   ├── App.jsx
│   ├── main.jsx
│   └── index.css
├── tailwind.config.js
├── vite.config.js
├── package.json
└── .env
```

---

## 🎨 Configuration Files

### `tailwind.config.js`

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        space: {
          dark: '#0a0e27',
          darker: '#050814',
          blue: '#1e3a8a',
          purple: '#7c3aed',
          cyan: '#06b6d4',
          pink: '#ec4899',
        },
        glow: {
          blue: '#3b82f6',
          purple: '#a855f7',
          cyan: '#22d3ee',
        }
      },
      boxShadow: {
        'glow-blue': '0 0 20px rgba(59, 130, 246, 0.5)',
        'glow-purple': '0 0 20px rgba(168, 85, 247, 0.5)',
        'glow-cyan': '0 0 20px rgba(34, 211, 238, 0.5)',
      },
      animation: {
        'twinkle': 'twinkle 3s ease-in-out infinite',
        'float': 'float 6s ease-in-out infinite',
        'glow-pulse': 'glow-pulse 2s ease-in-out infinite',
      },
      keyframes: {
        twinkle: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.3' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-20px)' },
        },
        'glow-pulse': {
          '0%, 100%': { boxShadow: '0 0 20px rgba(59, 130, 246, 0.5)' },
          '50%': { boxShadow: '0 0 40px rgba(59, 130, 246, 0.8)' },
        },
      },
    },
  },
  plugins: [],
}
```

### `vite.config.js`

```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
```

### `.env`

```env
VITE_API_URL=http://127.0.0.1:8000
VITE_FIREBASE_API_KEY=your_firebase_api_key
VITE_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=nasa-7442e
```

### `package.json` (scripts section)

```json
{
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "deploy": "npm run build && firebase deploy"
  }
}
```

---

## 🧩 Component Code

### `src/index.css`

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  body {
    @apply bg-space-darker text-white font-sans antialiased;
    background-image: 
      radial-gradient(2px 2px at 20px 30px, white, transparent),
      radial-gradient(2px 2px at 60px 70px, white, transparent),
      radial-gradient(1px 1px at 50px 50px, white, transparent),
      radial-gradient(1px 1px at 130px 80px, white, transparent),
      radial-gradient(2px 2px at 90px 10px, white, transparent),
      linear-gradient(to bottom, #0a0e27, #050814);
    background-size: 200px 200px, 200px 200px, 200px 200px, 200px 200px, 200px 200px, 100% 100%;
    background-position: 0 0, 40px 60px, 130px 270px, 70px 100px, 150px 50px, 0 0;
    animation: twinkle 3s ease-in-out infinite;
  }
}

@layer components {
  .glass-card {
    @apply bg-white/5 backdrop-blur-md border border-white/10 rounded-2xl;
  }
  
  .glow-border {
    @apply border-2 border-glow-blue shadow-glow-blue;
  }
  
  .glow-text {
    @apply text-transparent bg-clip-text bg-gradient-to-r from-glow-blue to-glow-purple;
  }
}
```

### `src/services/api.js`

```javascript
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const searchPapers = async (query, filters = null, sessionId = null) => {
  const response = await api.post('/search', {
    query,
    filters,
    session_id: sessionId,
    remember_context: !!sessionId,
  });
  return response.data;
};

export const chatWithEngine = async (query, sessionId) => {
  const response = await api.post('/chat', {
    query,
    session_id: sessionId,
    remember_context: true,
  });
  return response.data;
};

export const getTrends = async () => {
  const response = await api.get('/trends');
  return response.data;
};

export const getPaper = async (pmcid) => {
  const response = await api.get(`/paper/${pmcid}`);
  return response.data;
};

export const getHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
```

### `src/services/firebase.js`

```javascript
import { initializeApp } from 'firebase/app';
import { getAuth, GoogleAuthProvider, signInWithPopup, signOut } from 'firebase/auth';

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const googleProvider = new GoogleAuthProvider();

export const signInWithGoogle = async () => {
  try {
    const result = await signInWithPopup(auth, googleProvider);
    return result.user;
  } catch (error) {
    console.error('Error signing in with Google:', error);
    throw error;
  }
};

export const logout = async () => {
  try {
    await signOut(auth);
  } catch (error) {
    console.error('Error signing out:', error);
    throw error;
  }
};
```

---

## 📄 Component Files

### `src/components/Header.jsx`

```jsx
import { useState } from 'react';
import { motion } from 'framer-motion';
import { LogOut, User, FileText } from 'lucide-react';
import { signInWithGoogle, logout } from '../services/firebase';
import jsPDF from 'jspdf';

export default function Header({ user, onUserChange }) {
  const handleLogin = async () => {
    try {
      const user = await signInWithGoogle();
      onUserChange(user);
    } catch (error) {
      console.error('Login failed:', error);
    }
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
                src={user.photoURL}
                alt={user.displayName}
                className="w-10 h-10 rounded-full border-2 border-glow-blue"
              />
              <span className="text-sm">{user.displayName}</span>
            </div>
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
      </div>
    </motion.header>
  );
}
```

### `src/components/SearchBar.jsx`

```jsx
import { useState } from 'react';
import { motion } from 'framer-motion';
import { Search, Mic } from 'lucide-react';

export default function SearchBar({ onSearch, isLoading }) {
  const [query, setQuery] = useState('');
  const [isListening, setIsListening] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query);
    }
  };

  const startVoiceRecognition = () => {
    if ('webkitSpeechRecognition' in window) {
      const recognition = new webkitSpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = false;

      recognition.onstart = () => setIsListening(true);
      recognition.onend = () => setIsListening(false);
      
      recognition.onresult = (event) => {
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
```

### `src/components/ResultCard.jsx`

```jsx
import { motion } from 'framer-motion';
import { ExternalLink, Calendar, Dna } from 'lucide-react';

export default function ResultCard({ paper, index }) {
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
        {paper.snippet}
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
        
        <a
          href={paper.link}
          target="_blank"
          rel="noopener noreferrer"
          className="ml-auto flex items-center gap-1 text-blue-400 hover:text-blue-300 transition-colors"
        >
          <span>View Paper</span>
          <ExternalLink size={16} />
        </a>
      </div>
    </motion.div>
  );
}
```

### `src/components/Filters.jsx`

```jsx
import { useState } from 'react';
import { motion } from 'framer-motion';
import { Mouse, User, Leaf, Microscope, Sliders } from 'lucide-react';

const organisms = [
  { id: 'mouse', icon: Mouse, label: 'Mouse' },
  { id: 'human', icon: User, label: 'Human' },
  { id: 'plant', icon: Leaf, label: 'Plant' },
  { id: 'microbe', icon: Microscope, label: 'Microbe' },
];

export default function Filters({ onFilterChange }) {
  const [selectedOrganism, setSelectedOrganism] = useState(null);
  const [yearRange, setYearRange] = useState([2000, 2025]);
  const [rememberSession, setRememberSession] = useState(false);

  const handleOrganismClick = (organism) => {
    const newOrganism = selectedOrganism === organism ? null : organism;
    setSelectedOrganism(newOrganism);
    onFilterChange({
      organism: newOrganism,
      yearRange,
      rememberSession,
    });
  };

  const handleYearChange = (index, value) => {
    const newRange = [...yearRange];
    newRange[index] = parseInt(value);
    setYearRange(newRange);
    onFilterChange({
      organism: selectedOrganism,
      yearRange: newRange,
      rememberSession,
    });
  };

  return (
    <motion.div
      initial={{ x: -100, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      className="glass-card p-6 h-fit sticky top-6"
    >
      <div className="flex items-center gap-2 mb-6">
        <Sliders size={20} className="text-glow-blue" />
        <h2 className="text-xl font-semibold">Filters</h2>
      </div>
      
      {/* Organism Filter */}
      <div className="mb-6">
        <h3 className="text-sm font-medium mb-3 text-gray-400">Organism</h3>
        <div className="grid grid-cols-2 gap-3">
          {organisms.map(({ id, icon: Icon, label }) => (
            <button
              key={id}
              onClick={() => handleOrganismClick(id)}
              className={`p-3 rounded-xl flex flex-col items-center gap-2 transition-all ${
                selectedOrganism === id
                  ? 'bg-glow-blue/20 border-2 border-glow-blue shadow-glow-blue'
                  : 'bg-white/5 border border-white/10 hover:bg-white/10'
              }`}
            >
              <Icon size={24} />
              <span className="text-xs">{label}</span>
            </button>
          ))}
        </div>
      </div>
      
      {/* Year Range */}
      <div className="mb-6">
        <h3 className="text-sm font-medium mb-3 text-gray-400">Year Range</h3>
        <div className="space-y-4">
          <div>
            <label className="text-xs text-gray-500">From: {yearRange[0]}</label>
            <input
              type="range"
              min="2000"
              max="2025"
              value={yearRange[0]}
              onChange={(e) => handleYearChange(0, e.target.value)}
              className="w-full accent-glow-blue"
            />
          </div>
          <div>
            <label className="text-xs text-gray-500">To: {yearRange[1]}</label>
            <input
              type="range"
              min="2000"
              max="2025"
              value={yearRange[1]}
              onChange={(e) => handleYearChange(1, e.target.value)}
              className="w-full accent-glow-blue"
            />
          </div>
        </div>
      </div>
      
      {/* Remember Session */}
      <div className="flex items-center gap-3">
        <input
          type="checkbox"
          id="remember"
          checked={rememberSession}
          onChange={(e) => {
            setRememberSession(e.target.checked);
            onFilterChange({
              organism: selectedOrganism,
              yearRange,
              rememberSession: e.target.checked,
            });
          }}
          className="w-5 h-5 accent-glow-blue"
        />
        <label htmlFor="remember" className="text-sm cursor-pointer">
          Remember my session
        </label>
      </div>
    </motion.div>
  );
}
```

### `src/components/TrendsChart.jsx`

```jsx
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { motion } from 'framer-motion';

export default function TrendsChart({ data }) {
  const chartData = Object.entries(data || {}).map(([year, count]) => ({
    year: parseInt(year),
    papers: count,
  })).sort((a, b) => a.year - b.year);

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className="glass-card p-6"
    >
      <h2 className="text-xl font-semibold mb-4">Publications per Year</h2>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#ffffff20" />
          <XAxis 
            dataKey="year" 
            stroke="#9ca3af"
            style={{ fontSize: '12px' }}
          />
          <YAxis 
            stroke="#9ca3af"
            style={{ fontSize: '12px' }}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: '#1e293b',
              border: '1px solid #3b82f6',
              borderRadius: '8px',
            }}
          />
          <Line
            type="monotone"
            dataKey="papers"
            stroke="#3b82f6"
            strokeWidth={3}
            dot={{ fill: '#3b82f6', r: 5 }}
            activeDot={{ r: 8 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
```

### `src/components/OrganismPie.jsx`

```jsx
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { motion } from 'framer-motion';

const COLORS = ['#3b82f6', '#a855f7', '#22d3ee', '#ec4899', '#f59e0b'];

export default function OrganismPie({ data }) {
  const chartData = Object.entries(data || {}).map(([organism, count]) => ({
    name: organism.charAt(0).toUpperCase() + organism.slice(1),
    value: count,
  }));

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ delay: 0.2 }}
      className="glass-card p-6"
    >
      <h2 className="text-xl font-semibold mb-4">Distribution by Organism</h2>
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={100}
            paddingAngle={5}
            dataKey="value"
          >
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{
              backgroundColor: '#1e293b',
              border: '1px solid #3b82f6',
              borderRadius: '8px',
            }}
          />
          <Legend
            verticalAlign="bottom"
            height={36}
            iconType="circle"
            formatter={(value) => <span style={{ color: '#9ca3af' }}>{value}</span>}
          />
        </PieChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
```

### `src/components/ConstellationMap.jsx`

```jsx
import { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import * as d3 from 'd3';

export default function ConstellationMap({ papers }) {
  const svgRef = useRef();

  useEffect(() => {
    if (!papers || papers.length === 0) return;

    const width = 800;
    const height = 400;

    // Clear previous content
    d3.select(svgRef.current).selectAll('*').remove();

    const svg = d3.select(svgRef.current)
      .attr('width', width)
      .attr('height', height);

    // Create nodes from papers
    const nodes = papers.map((paper, i) => ({
      id: paper.pmcid,
      name: paper.title.substring(0, 30) + '...',
      organism: paper.organism,
      x: Math.random() * width,
      y: Math.random() * height,
    }));

    // Create links between similar organisms
    const links = [];
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        if (nodes[i].organism === nodes[j].organism && Math.random() > 0.7) {
          links.push({ source: nodes[i], target: nodes[j] });
        }
      }
    }

    // Force simulation
    const simulation = d3.forceSimulation(nodes)
      .force('link', d3.forceLink(links).distance(100))
      .force('charge', d3.forceManyBody().strength(-200))
      .force('center', d3.forceCenter(width / 2, height / 2));

    // Draw links
    const link = svg.append('g')
      .selectAll('line')
      .data(links)
      .enter().append('line')
      .attr('stroke', '#3b82f6')
      .attr('stroke-opacity', 0.3)
      .attr('stroke-width', 1);

    // Draw nodes
    const node = svg.append('g')
      .selectAll('circle')
      .data(nodes)
      .enter().append('circle')
      .attr('r', 8)
      .attr('fill', '#22d3ee')
      .attr('stroke', '#fff')
      .attr('stroke-width', 2)
      .style('cursor', 'pointer')
      .on('mouseover', function(event, d) {
        d3.select(this).attr('r', 12);
        svg.append('text')
          .attr('id', 'tooltip')
          .attr('x', d.x + 15)
          .attr('y', d.y)
          .attr('fill', '#fff')
          .attr('font-size', '12px')
          .text(d.name);
      })
      .on('mouseout', function() {
        d3.select(this).attr('r', 8);
        svg.select('#tooltip').remove();
      });

    // Update positions
    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('cx', d => d.x)
        .attr('cy', d => d.y);
    });

  }, [papers]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.4 }}
      className="glass-card p-6"
    >
      <h2 className="text-xl font-semibold mb-4">Space Biology Constellation Map</h2>
      <div className="bg-space-dark rounded-xl p-4 overflow-hidden">
        <svg ref={svgRef} className="w-full"></svg>
      </div>
      <p className="text-sm text-gray-400 mt-4">
        Interactive network showing relationships between papers. Hover over nodes to see details.
      </p>
    </motion.div>
  );
}
```

### `src/components/FollowUpChips.jsx`

```jsx
import { motion } from 'framer-motion';

const followUpQuestions = [
  "What are the effects of microgravity?",
  "How does space affect bone density?",
  "Tell me about muscle atrophy in space",
  "What organisms are studied in space?",
];

export default function FollowUpChips({ onQuestionClick }) {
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
```

---

## 📄 Page Files

### `src/pages/Home.jsx`

```jsx
import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import Header from '../components/Header';
import SearchBar from '../components/SearchBar';
import ResultCard from '../components/ResultCard';
import Filters from '../components/Filters';
import TrendsChart from '../components/TrendsChart';
import OrganismPie from '../components/OrganismPie';
import ConstellationMap from '../components/ConstellationMap';
import FollowUpChips from '../components/FollowUpChips';
import { searchPapers, getTrends } from '../services/api';

export default function Home() {
  const [user, setUser] = useState(null);
  const [results, setResults] = useState([]);
  const [trends, setTrends] = useState(null);
  const [filters, setFilters] = useState({});
  const [isLoading, setIsLoading] = useState(false);
  const [summary, setSummary] = useState('');

  useEffect(() => {
    loadTrends();
  }, []);

  const loadTrends = async () => {
    try {
      const data = await getTrends();
      setTrends(data);
    } catch (error) {
      console.error('Failed to load trends:', error);
    }
  };

  const handleSearch = async (query) => {
    setIsLoading(true);
    try {
      const searchFilters = {};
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
        <Header user={user} onUserChange={setUser} />
        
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
      </div>
    </div>
  );
}
```

### `src/App.jsx`

```jsx
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Home from './pages/Home';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
      </Routes>
    </Router>
  );
}

export default App;
```

### `src/main.jsx`

```jsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
```

---

## 🚀 Deployment

### Step 1: Build the Project

```bash
cd "c:\frontend partice\nasa\frontend"
npm run build
```

### Step 2: Install Firebase CLI

```bash
npm install -g firebase-tools
```

### Step 3: Initialize Firebase

```bash
firebase login
firebase init hosting
```

Select:
- Use existing project: `nasa-7442e`
- Public directory: `dist`
- Single-page app: `Yes`
- GitHub deploys: `No`

### Step 4: Deploy

```bash
firebase deploy
```

You'll get a live URL like: `https://nasa-7442e.web.app`

---

## ✅ Testing Checklist

- [ ] Backend running at http://127.0.0.1:8000
- [ ] Frontend running at http://localhost:3000
- [ ] Search returns results
- [ ] Filters work correctly
- [ ] Charts display data
- [ ] Constellation map renders
- [ ] Voice search works
- [ ] Firebase login works
- [ ] Export PDF works
- [ ] Mobile responsive

---

## 🎨 Premium Features Implemented

✅ Galaxy-themed dark background with twinkling stars  
✅ Glowing neon borders and hover effects  
✅ Smooth Framer Motion animations  
✅ Interactive D3.js constellation map  
✅ Voice search with Web Speech API  
✅ Firebase Google authentication  
✅ PDF export functionality  
✅ Responsive charts (Recharts)  
✅ Real-time search with backend integration  
✅ Session memory toggle  

---

## 📚 Quick Start Commands

```bash
# Install dependencies
cd "c:\frontend partice\nasa\frontend"
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Deploy to Firebase
npm run deploy
```

---

**Your premium Space Biology Knowledge Engine frontend is ready!** 🚀✨
