import { useState } from 'react';
import { motion } from 'framer-motion';
import { Mouse, User, Leaf, Microscope, Sliders } from 'lucide-react';

const organisms = [
  { id: 'mouse', icon: Mouse, label: 'Mouse' },
  { id: 'human', icon: User, label: 'Human' },
  { id: 'plant', icon: Leaf, label: 'Plant' },
  { id: 'microbe', icon: Microscope, label: 'Microbe' },
];

interface FiltersState {
  organism: string | null;
  yearRange: [number, number];
  rememberSession: boolean;
}

interface FiltersProps {
  onFilterChange: (filters: FiltersState) => void;
}

export default function Filters({ onFilterChange }: FiltersProps) {
  const [selectedOrganism, setSelectedOrganism] = useState<string | null>(null);
  const [yearRange, setYearRange] = useState<[number, number]>([2000, 2025]);
  const [rememberSession, setRememberSession] = useState(false);

  const handleOrganismClick = (organism: string) => {
    const newOrganism = selectedOrganism === organism ? null : organism;
    setSelectedOrganism(newOrganism);
    onFilterChange({
      organism: newOrganism,
      yearRange,
      rememberSession,
    });
  };

  const handleYearChange = (index: number, value: string) => {
    const newRange: [number, number] = [...yearRange];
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
