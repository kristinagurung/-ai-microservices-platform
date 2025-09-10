import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Text Summarization API
export const textSummarizationAPI = {
  summarize: async (data) => {
    const response = await api.post('/api/v1/summarize', data);
    return response.data;
  },
  
  batchSummarize: async (texts, options = {}) => {
    const response = await api.post('/api/v1/summarize/batch', {
      texts,
      ...options
    });
    return response.data;
  }
};

// Document Q&A API
export const documentQAAPI = {
  uploadDocument: async (data) => {
    const response = await api.post('/api/v1/documents/upload', data);
    return response.data;
  },
  
  uploadFile: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/api/v1/documents/upload-file', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
  
  askQuestion: async (data) => {
    const response = await api.post('/api/v1/documents/qa', data);
    return response.data;
  },
  
  listDocuments: async () => {
    const response = await api.get('/api/v1/documents');
    return response.data;
  },
  
  getDocument: async (documentId) => {
    const response = await api.get(`/api/v1/documents/${documentId}`);
    return response.data;
  },
  
  deleteDocument: async (documentId) => {
    const response = await api.delete(`/api/v1/documents/${documentId}`);
    return response.data;
  },
  
  generateSummary: async (documentId) => {
    const response = await api.post(`/api/v1/documents/${documentId}/summary`);
    return response.data;
  }
};

// Learning Path API
export const learningPathAPI = {
  generatePath: async (data) => {
    const response = await api.post('/api/v1/learning-path', data);
    return response.data;
  },
  
  getRecommendations: async (topic, completedSteps) => {
    const response = await api.post('/api/v1/learning-path/recommendations', null, {
      params: { topic, completed_steps: completedSteps }
    });
    return response.data;
  },
  
  assessProgress: async (topic, selfAssessment) => {
    const response = await api.post('/api/v1/learning-path/assessment', null, {
      params: { topic, self_assessment: JSON.stringify(selfAssessment) }
    });
    return response.data;
  }
};

// Health API
export const healthAPI = {
  check: async () => {
    const response = await api.get('/health');
    return response.data;
  },
  
  getInfo: async () => {
    const response = await api.get('/api/v1/info');
    return response.data;
  }
};

export default api;