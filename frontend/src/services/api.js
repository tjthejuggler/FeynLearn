import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Error handler
const handleError = (error) => {
  if (error.response) {
    console.error('API Error:', error.response.data);
    throw new Error(error.response.data.detail || 'An error occurred');
  } else if (error.request) {
    console.error('Network Error:', error.request);
    throw new Error('Network error - please check your connection');
  } else {
    console.error('Error:', error.message);
    throw error;
  }
};

// Sessions API
export const getSessions = async (filters = {}) => {
  try {
    const params = new URLSearchParams();
    if (filters.dewey_code) params.append('dewey_code', filters.dewey_code);
    if (filters.start_date) params.append('start_date', filters.start_date);
    if (filters.end_date) params.append('end_date', filters.end_date);
    if (filters.skip !== undefined) params.append('skip', filters.skip);
    if (filters.limit !== undefined) params.append('limit', filters.limit);
    
    const response = await api.get(`/sessions?${params.toString()}`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getSession = async (sessionId) => {
  try {
    const response = await api.get(`/sessions/${sessionId}`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

// Visualization API
export const getVisualizationTree = async () => {
  try {
    const response = await api.get('/visualization/tree');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getVisualizationStats = async () => {
  try {
    const response = await api.get('/visualization/stats');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

// Timeline API
export const getTimeline = async (groupBy = 'day') => {
  try {
    const response = await api.get(`/visualization/timeline?group_by=${groupBy}`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

// Dewey API
export const getDeweyCategories = async () => {
  try {
    const response = await api.get('/dewey/categories');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getDeweyStats = async (deweyCode) => {
  try {
    const response = await api.get(`/dewey/${deweyCode}/stats`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

// Claims API
export const getClaims = async (filters = {}) => {
  try {
    const params = new URLSearchParams();
    if (filters.session_id) params.append('session_id', filters.session_id);
    if (filters.dewey_code) params.append('dewey_code', filters.dewey_code);
    if (filters.is_true !== undefined) params.append('is_true', filters.is_true);
    if (filters.error_type) params.append('error_type', filters.error_type);
    if (filters.min_confidence !== undefined) params.append('min_confidence', filters.min_confidence);
    if (filters.skip !== undefined) params.append('skip', filters.skip);
    if (filters.limit !== undefined) params.append('limit', filters.limit);
    
    const response = await api.get(`/claims?${params.toString()}`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

// Analysis API
export const getAnalysisProgress = async (deweyCode = null) => {
  try {
    const url = deweyCode 
      ? `/analysis/progress?dewey_code=${deweyCode}`
      : '/analysis/progress';
    const response = await api.get(url);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getAnalysisRegressions = async () => {
  try {
    const response = await api.get('/analysis/regressions');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

// Prompts API
export const getFeynmanPrompt = async () => {
  try {
    const response = await api.get('/prompts/feynman');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getExplorationPrompt = async (dewey = null) => {
  try {
    const url = dewey
      ? `/prompts/exploration?dewey=${dewey}`
      : '/prompts/exploration';
    const response = await api.get(url);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getExpansionPrompt = async (dewey) => {
  try {
    const response = await api.get(`/prompts/expansion/${dewey}`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getSocraticPrompt = async (claimIds) => {
  try {
    const response = await api.post('/prompts/socratic', claimIds);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getResearchPrompt = async (dewey) => {
  try {
    const response = await api.get(`/prompts/research/${dewey}`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

// Search API
export const searchClaims = async (query, limit = 50) => {
  try {
    const response = await api.get(`/search/claims?q=${encodeURIComponent(query)}&limit=${limit}`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getSearchStats = async (query) => {
  try {
    const response = await api.get(`/search/stats?q=${encodeURIComponent(query)}`);
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

// Admin API
export const clearDatabase = async () => {
  try {
    const response = await api.post('/admin/clear');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const backupDatabase = async () => {
  try {
    const response = await fetch('/api/admin/backup');
    if (!response.ok) {
      throw new Error('Failed to create backup');
    }
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `feynlearn_backup_${new Date().toISOString().replace(/[:.]/g, '-')}.db`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    return { success: true };
  } catch (error) {
    console.error('Backup error:', error);
    throw new Error(error.message || 'Failed to create backup');
  }
};

export const restoreDatabase = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch('/api/admin/restore', {
      method: 'POST',
      body: formData,
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to restore database');
    }
    
    return await response.json();
  } catch (error) {
    console.error('Restore error:', error);
    throw new Error(error.message || 'Failed to restore database');
  }
};

// Housekeeping API
export const getHousekeepingPrompt = async () => {
  try {
    const response = await api.get('/housekeeping/prompt');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const importHousekeepingLabels = async (labels, merge = true) => {
  try {
    const response = await api.post('/housekeeping/import', { labels, merge });
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getHousekeepingLabels = async () => {
  try {
    const response = await api.get('/housekeeping/labels');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export const getHousekeepingStatistics = async () => {
  try {
    const response = await api.get('/housekeeping/statistics');
    return response.data;
  } catch (error) {
    handleError(error);
  }
};

export default api;