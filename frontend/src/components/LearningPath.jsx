import React, { useState } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Alert,
  CircularProgress,
  Stepper,
  Step,
  StepLabel,
  StepContent,
  Card,
  CardContent,
  List,
  ListItem,
  ListItemText,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Grid
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  School as SchoolIcon,
  Timer as TimerIcon,
  CheckCircle as CheckCircleIcon
} from '@mui/icons-material';
import { learningPathAPI } from '../services/api';

const LearningPath = () => {
  const [formData, setFormData] = useState({
    topic: '',
    skill_level: 'beginner',
    time_commitment: '',
    learning_style: 'mixed',
    goals: []
  });
  const [goalInput, setGoalInput] = useState('');
  const [learningPath, setLearningPath] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [completedSteps, setCompletedSteps] = useState(new Set());

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleAddGoal = () => {
    if (goalInput.trim() && !formData.goals.includes(goalInput.trim())) {
      setFormData(prev => ({
        ...prev,
        goals: [...prev.goals, goalInput.trim()]
      }));
      setGoalInput('');
    }
  };

  const handleRemoveGoal = (goal) => {
    setFormData(prev => ({
      ...prev,
      goals: prev.goals.filter(g => g !== goal)
    }));
  };

  const handleGenerateLearningPath = async () => {
    if (!formData.topic.trim()) {
      setError('Please enter a topic');
      return;
    }

    setLoading(true);
    setError('');
    setLearningPath(null);
    setCompletedSteps(new Set());

    try {
      const response = await learningPathAPI.generatePath(formData);
      setLearningPath(response);
    } catch (err) {
      setError('Failed to generate learning path. Please try again.');
      console.error('Learning path error:', err);
    } finally {
      setLoading(false);
    }
  };

  const toggleStepCompletion = (stepNumber) => {
    setCompletedSteps(prev => {
      const newSet = new Set(prev);
      if (newSet.has(stepNumber)) {
        newSet.delete(stepNumber);
      } else {
        newSet.add(stepNumber);
      }
      return newSet;
    });
  };

  const getDifficultyColor = (difficulty) => {
    switch (difficulty.toLowerCase()) {
      case 'beginner': return 'success';
      case 'intermediate': return 'warning';
      case 'advanced': return 'error';
      default: return 'default';
    }
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Dynamic Learning Path Generator
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={4}>
          <Paper elevation={3} sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Learning Preferences
            </Typography>

            <TextField
              fullWidth
              label="Topic"
              value={formData.topic}
              onChange={(e) => handleInputChange('topic', e.target.value)}
              placeholder="e.g., Machine Learning, React, Python"
              sx={{ mb: 2 }}
            />

            <FormControl fullWidth sx={{ mb: 2 }}>
              <InputLabel>Skill Level</InputLabel>
              <Select
                value={formData.skill_level}
                label="Skill Level"
                onChange={(e) => handleInputChange('skill_level', e.target.value)}
              >
                <MenuItem value="beginner">Beginner</MenuItem>
                <MenuItem value="intermediate">Intermediate</MenuItem>
                <MenuItem value="advanced">Advanced</MenuItem>
              </Select>
            </FormControl>

            <TextField
              fullWidth
              label="Time Commitment (hours/week)"
              type="number"
              value={formData.time_commitment}
              onChange={(e) => handleInputChange('time_commitment', e.target.value)}
              placeholder="e.g., 10"
              sx={{ mb: 2 }}
            />

            <FormControl fullWidth sx={{ mb: 2 }}>
              <InputLabel>Learning Style</InputLabel>
              <Select
                value={formData.learning_style}
                label="Learning Style"
                onChange={(e) => handleInputChange('learning_style', e.target.value)}
              >
                <MenuItem value="visual">Visual</MenuItem>
                <MenuItem value="auditory">Auditory</MenuItem>
                <MenuItem value="kinesthetic">Hands-on</MenuItem>
                <MenuItem value="mixed">Mixed</MenuItem>
              </Select>
            </FormControl>

            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                Learning Goals
              </Typography>
              
              <Box sx={{ display: 'flex', gap: 1, mb: 1 }}>
                <TextField
                  size="small"
                  placeholder="Add a specific goal"
                  value={goalInput}
                  onChange={(e) => setGoalInput(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddGoal()}
                  sx={{ flexGrow: 1 }}
                />
                <Button variant="outlined" onClick={handleAddGoal}>
                  Add
                </Button>
              </Box>

              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                {formData.goals.map((goal, index) => (
                  <Chip
                    key={index}
                    label={goal}
                    onDelete={() => handleRemoveGoal(goal)}
                    size="small"
                  />
                ))}
              </Box>
            </Box>

            <Button
              fullWidth
              variant="contained"
              onClick={handleGenerateLearningPath}
              disabled={loading || !formData.topic.trim()}
              startIcon={loading ? <CircularProgress size={20} /> : <SchoolIcon />}
              sx={{ mt: 2 }}
            >
              {loading ? 'Generating...' : 'Generate Learning Path'}
            </Button>

            {error && (
              <Alert severity="error" sx={{ mt: 2 }}>
                {error}
              </Alert>
            )}
          </Paper>
        </Grid>

        <Grid item xs={12} md={8}>
          {learningPath ? (
            <Paper elevation={3} sx={{ p: 3 }}>
              <Box sx={{ mb: 3 }}>
                <Typography variant="h5" gutterBottom>
                  Learning Path: {learningPath.topic}
                </Typography>
                
                <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
                  <Chip
                    icon={<TimerIcon />}
                    label={`Duration: ${learningPath.total_duration}`}
                    color="primary"
                  />
                  <Chip
                    label={`${learningPath.steps.length} Steps`}
                    color="secondary"
                  />
                  <Chip
                    label={`${completedSteps.size}/${learningPath.steps.length} Completed`}
                    color={completedSteps.size === learningPath.steps.length ? 'success' : 'default'}
                  />
                </Box>

                <Typography variant="body2" color="text.secondary" paragraph>
                  {learningPath.difficulty_progression}
                </Typography>
              </Box>

              <Stepper orientation="vertical">
                {learningPath.steps.map((step) => (
                  <Step key={step.step_number} completed={completedSteps.has(step.step_number)}>
                    <StepLabel
                      optional={
                        <Box sx={{ display: 'flex', gap: 1, mt: 0.5 }}>
                          <Chip
                            label={step.difficulty}
                            size="small"
                            color={getDifficultyColor(step.difficulty)}
                          />
                          <Chip
                            label={step.estimated_time}
                            size="small"
                            icon={<TimerIcon />}
                          />
                        </Box>
                      }
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Typography variant="h6">
                          {step.title}
                        </Typography>
                        <Button
                          size="small"
                          variant={completedSteps.has(step.step_number) ? "contained" : "outlined"}
                          color={completedSteps.has(step.step_number) ? "success" : "primary"}
                          onClick={() => toggleStepCompletion(step.step_number)}
                          startIcon={completedSteps.has(step.step_number) ? <CheckCircleIcon /> : null}
                        >
                          {completedSteps.has(step.step_number) ? 'Completed' : 'Mark Complete'}
                        </Button>
                      </Box>
                    </StepLabel>
                    <StepContent>
                      <Card variant="outlined" sx={{ mb: 2 }}>
                        <CardContent>
                          <Typography variant="body1" paragraph>
                            {step.description}
                          </Typography>

                          {step.prerequisites.length > 0 && (
                            <Box sx={{ mb: 2 }}>
                              <Typography variant="subtitle2" gutterBottom>
                                Prerequisites:
                              </Typography>
                              <List dense>
                                {step.prerequisites.map((prereq, index) => (
                                  <ListItem key={index} sx={{ py: 0 }}>
                                    <ListItemText primary={prereq} />
                                  </ListItem>
                                ))}
                              </List>
                            </Box>
                          )}

                          {step.resources.length > 0 && (
                            <Accordion>
                              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                                <Typography variant="subtitle2">
                                  Resources ({step.resources.length})
                                </Typography>
                              </AccordionSummary>
                              <AccordionDetails>
                                <List dense>
                                  {step.resources.map((resource, index) => (
                                    <ListItem key={index} sx={{ py: 0 }}>
                                      <ListItemText primary={resource} />
                                    </ListItem>
                                  ))}
                                </List>
                              </AccordionDetails>
                            </Accordion>
                          )}
                        </CardContent>
                      </Card>
                    </StepContent>
                  </Step>
                ))}
              </Stepper>

              {learningPath.additional_resources.length > 0 && (
                <Box sx={{ mt: 4 }}>
                  <Typography variant="h6" gutterBottom>
                    Additional Resources
                  </Typography>
                  <List>
                    {learningPath.additional_resources.map((resource, index) => (
                      <ListItem key={index}>
                        <ListItemText primary={resource} />
                      </ListItem>
                    ))}
                  </List>
                </Box>
              )}
            </Paper>
          ) : (
            <Paper elevation={3} sx={{ p: 3 }}>
              <Box sx={{ 
                height: 400, 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center',
                textAlign: 'center'
              }}>
                <Box>
                  <SchoolIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
                  <Typography variant="h6" color="text.secondary" gutterBottom>
                    Generate Your Personalized Learning Path
                  </Typography>
                  <Typography color="text.secondary">
                    Fill in your preferences and click "Generate Learning Path" to get started
                  </Typography>
                </Box>
              </Box>
            </Paper>
          )}
        </Grid>
      </Grid>
    </Container>
  );
};

export default LearningPath;