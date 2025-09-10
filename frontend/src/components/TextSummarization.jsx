import React, { useState } from 'react';
import {
  Container,
  Paper,
  TextField,
  Button,
  Typography,
  Box,
  CircularProgress,
  Alert,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
  Grid
} from '@mui/material';
import { textSummarizationAPI } from '../services/api';

const TextSummarization = () => {
  const [text, setText] = useState('');
  const [summary, setSummary] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [summaryType, setSummaryType] = useState('abstractive');
  const [maxLength, setMaxLength] = useState(150);
  const [minLength, setMinLength] = useState(50);

  const handleSummarize = async () => {
    if (!text.trim()) {
      setError('Please enter text to summarize');
      return;
    }

    setLoading(true);
    setError('');
    setSummary('');

    try {
      const response = await textSummarizationAPI.summarize({
        text,
        max_length: maxLength,
        min_length: minLength,
        summary_type: summaryType
      });

      setSummary(response.summary);
    } catch (err) {
      setError('Failed to generate summary. Please try again.');
      console.error('Summarization error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setText('');
    setSummary('');
    setError('');
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Text Summarization
      </Typography>
      
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper elevation={3} sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Input Text
            </Typography>
            
            <TextField
              fullWidth
              multiline
              rows={12}
              variant="outlined"
              placeholder="Enter the text you want to summarize..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              sx={{ mb: 2 }}
            />

            <Box sx={{ mb: 2 }}>
              <FormControl fullWidth sx={{ mb: 2 }}>
                <InputLabel>Summary Type</InputLabel>
                <Select
                  value={summaryType}
                  label="Summary Type"
                  onChange={(e) => setSummaryType(e.target.value)}
                >
                  <MenuItem value="abstractive">Abstractive</MenuItem>
                  <MenuItem value="extractive">Extractive</MenuItem>
                </Select>
              </FormControl>

              <Typography gutterBottom>
                Summary Length: {minLength} - {maxLength} words
              </Typography>
              
              <Typography variant="body2" gutterBottom>
                Minimum Length: {minLength}
              </Typography>
              <Slider
                value={minLength}
                onChange={(e, newValue) => setMinLength(newValue)}
                min={10}
                max={200}
                valueLabelDisplay="auto"
                sx={{ mb: 2 }}
              />
              
              <Typography variant="body2" gutterBottom>
                Maximum Length: {maxLength}
              </Typography>
              <Slider
                value={maxLength}
                onChange={(e, newValue) => setMaxLength(newValue)}
                min={50}
                max={500}
                valueLabelDisplay="auto"
                sx={{ mb: 2 }}
              />
            </Box>

            <Box sx={{ display: 'flex', gap: 2 }}>
              <Button
                variant="contained"
                onClick={handleSummarize}
                disabled={loading || !text.trim()}
                sx={{ flexGrow: 1 }}
              >
                {loading ? <CircularProgress size={24} /> : 'Summarize'}
              </Button>
              
              <Button
                variant="outlined"
                onClick={handleClear}
                disabled={loading}
              >
                Clear
              </Button>
            </Box>
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper elevation={3} sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Summary
            </Typography>

            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}

            {loading ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
                <CircularProgress />
              </Box>
            ) : summary ? (
              <Box>
                <TextField
                  fullWidth
                  multiline
                  rows={12}
                  variant="outlined"
                  value={summary}
                  InputProps={{
                    readOnly: true,
                  }}
                  sx={{ mb: 2 }}
                />
                
                <Typography variant="body2" color="text.secondary">
                  Original: {text.length} characters | Summary: {summary.length} characters
                </Typography>
              </Box>
            ) : (
              <Box sx={{ 
                height: 300, 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center',
                border: '1px dashed #ccc',
                borderRadius: 1
              }}>
                <Typography color="text.secondary">
                  Summary will appear here...
                </Typography>
              </Box>
            )}
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default TextSummarization;