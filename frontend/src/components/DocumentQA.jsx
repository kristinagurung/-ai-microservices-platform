import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Button,
  TextField,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Alert,
  CircularProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Chip,
  Grid
} from '@mui/material';
import {
  Delete as DeleteIcon,
  Upload as UploadIcon,
  QuestionAnswer as QuestionIcon,
  Description as DocumentIcon
} from '@mui/icons-material';
import { useDropzone } from 'react-dropzone';
import { documentQAAPI } from '../services/api';

const DocumentQA = () => {
  const [documents, setDocuments] = useState([]);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState(null);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [selectedDoc, setSelectedDoc] = useState(null);

  const onDrop = async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setUploading(true);
    setError('');

    try {
      const response = await documentQAAPI.uploadFile(file);
      setDocuments(prev => [...prev, response]);
    } catch (err) {
      setError('Failed to upload document. Please try again.');
      console.error('Upload error:', err);
    } finally {
      setUploading(false);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
      'application/vnd.ms-excel': ['.xls'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx']
    },
    multiple: false
  });

  const loadDocuments = async () => {
    try {
      const docs = await documentQAAPI.listDocuments();
      setDocuments(docs);
    } catch (err) {
      console.error('Failed to load documents:', err);
    }
  };

  const handleAskQuestion = async () => {
    if (!question.trim()) {
      setError('Please enter a question');
      return;
    }

    setLoading(true);
    setError('');
    setAnswer(null);

    try {
      const response = await documentQAAPI.askQuestion({
        question,
        document_ids: selectedDoc ? [selectedDoc.id] : undefined,
        max_results: 5
      });

      setAnswer(response);
    } catch (err) {
      setError('Failed to get answer. Please try again.');
      console.error('Q&A error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteDocument = async (docId) => {
    try {
      await documentQAAPI.deleteDocument(docId);
      setDocuments(prev => prev.filter(doc => doc.id !== docId));
      if (selectedDoc && selectedDoc.id === docId) {
        setSelectedDoc(null);
      }
    } catch (err) {
      setError('Failed to delete document.');
      console.error('Delete error:', err);
    }
  };

  useEffect(() => {
    loadDocuments();
  }, []);

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Document Q&A
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={4}>
          <Paper elevation={3} sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Upload Documents
            </Typography>

            <Box
              {...getRootProps()}
              sx={{
                border: '2px dashed #ccc',
                borderRadius: 2,
                p: 3,
                textAlign: 'center',
                cursor: 'pointer',
                mb: 2,
                backgroundColor: isDragActive ? '#f5f5f5' : 'transparent'
              }}
            >
              <input {...getInputProps()} />
              <UploadIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 1 }} />
              <Typography>
                {isDragActive
                  ? 'Drop the file here...'
                  : 'Drag & drop a file here, or click to select'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Supports PDF, DOCX, TXT, Excel files
              </Typography>
            </Box>

            {uploading && (
              <Box sx={{ display: 'flex', justifyContent: 'center', mb: 2 }}>
                <CircularProgress />
              </Box>
            )}

            <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
              Uploaded Documents ({documents.length})
            </Typography>

            <List>
              {documents.map((doc) => (
                <ListItem
                  key={doc.id}
                  button
                  selected={selectedDoc?.id === doc.id}
                  onClick={() => setSelectedDoc(doc)}
                  sx={{ 
                    border: selectedDoc?.id === doc.id ? '2px solid #1976d2' : '1px solid #e0e0e0',
                    borderRadius: 1,
                    mb: 1
                  }}
                >
                  <DocumentIcon sx={{ mr: 2 }} />
                  <ListItemText
                    primary={doc.filename}
                    secondary={
                      <Box>
                        <Chip label={doc.file_type.toUpperCase()} size="small" sx={{ mr: 1 }} />
                        <Typography variant="caption">
                          {doc.chunk_count} chunks
                        </Typography>
                      </Box>
                    }
                  />
                  <ListItemSecondaryAction>
                    <IconButton
                      edge="end"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDeleteDocument(doc.id);
                      }}
                    >
                      <DeleteIcon />
                    </IconButton>
                  </ListItemSecondaryAction>
                </ListItem>
              ))}
            </List>

            {documents.length === 0 && (
              <Typography color="text.secondary" textAlign="center">
                No documents uploaded yet
              </Typography>
            )}
          </Paper>
        </Grid>

        <Grid item xs={12} md={8}>
          <Paper elevation={3} sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Ask Questions
            </Typography>

            {selectedDoc && (
              <Alert severity="info" sx={{ mb: 2 }}>
                Searching in: <strong>{selectedDoc.filename}</strong>
                <Button
                  size="small"
                  onClick={() => setSelectedDoc(null)}
                  sx={{ ml: 1 }}
                >
                  Search all documents
                </Button>
              </Alert>
            )}

            <Box sx={{ display: 'flex', gap: 2, mb: 3 }}>
              <TextField
                fullWidth
                variant="outlined"
                placeholder="Ask a question about your documents..."
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleAskQuestion()}
              />
              <Button
                variant="contained"
                onClick={handleAskQuestion}
                disabled={loading || !question.trim() || documents.length === 0}
                startIcon={loading ? <CircularProgress size={20} /> : <QuestionIcon />}
                sx={{ minWidth: 120 }}
              >
                Ask
              </Button>
            </Box>

            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}

            {documents.length === 0 && (
              <Alert severity="warning" sx={{ mb: 2 }}>
                Please upload at least one document to start asking questions.
              </Alert>
            )}

            {answer && (
              <Box>
                <Typography variant="h6" gutterBottom>
                  Answer
                </Typography>
                
                <Paper elevation={1} sx={{ p: 2, mb: 2, backgroundColor: '#f8f9fa' }}>
                  <Typography variant="body1" paragraph>
                    {answer.answer}
                  </Typography>
                  
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Chip 
                      label={`Confidence: ${Math.round(answer.confidence_score * 100)}%`}
                      color={answer.confidence_score > 0.7 ? 'success' : answer.confidence_score > 0.4 ? 'warning' : 'error'}
                      size="small"
                    />
                    <Typography variant="caption" color="text.secondary">
                      {new Date(answer.timestamp).toLocaleString()}
                    </Typography>
                  </Box>
                </Paper>

                {answer.sources && answer.sources.length > 0 && (
                  <Box>
                    <Typography variant="h6" gutterBottom>
                      Sources ({answer.sources.length})
                    </Typography>
                    
                    <List>
                      {answer.sources.map((source, index) => (
                        <ListItem key={index} sx={{ border: '1px solid #e0e0e0', borderRadius: 1, mb: 1 }}>
                          <ListItemText
                            primary={source.filename || 'Unknown Document'}
                            secondary={
                              <Box>
                                <Typography variant="body2">
                                  Chunk {source.chunk_index + 1}
                                </Typography>
                                <Chip 
                                  label={`Relevance: ${Math.round(source.relevance_score * 100)}%`}
                                  size="small"
                                  sx={{ mt: 0.5 }}
                                />
                              </Box>
                            }
                          />
                        </ListItem>
                      ))}
                    </List>
                  </Box>
                )}
              </Box>
            )}
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default DocumentQA;