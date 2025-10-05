import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface SearchFilters {
  organism?: string;
  year?: number;
  year_min?: number;
  year_max?: number;
}

export interface Paper {
  pmcid: string;
  title: string;
  abstract?: string;
  year?: number;
  organism?: string;
  journal?: string;
  link?: string;
  snippet?: string;
  similarity_score?: number;
}

export interface ChatResponse {
  answer: string;
  sources: Paper[];
  session_id: string;
}

export interface TrendsData {
  yearly: Record<string, number>;
  organisms: Record<string, number>;
}

export const searchPapers = async (
  query: string,
  filters: SearchFilters | null = null,
  sessionId: string | null = null
): Promise<Paper[]> => {
  const response = await api.post('/search', {
    query,
    filters,
    session_id: sessionId,
    remember_context: !!sessionId,
  });
  return response.data;
};

export const chatWithEngine = async (
  query: string,
  sessionId: string
): Promise<ChatResponse> => {
  const response = await api.post('/chat', {
    query,
    session_id: sessionId,
    remember_context: true,
  });
  return response.data;
};

export const getTrends = async (): Promise<TrendsData> => {
  const response = await api.get('/trends');
  return response.data;
};

export const getPaper = async (pmcid: string): Promise<Paper> => {
  const response = await api.get(`/paper/${pmcid}`);
  return response.data;
};

export const getHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
