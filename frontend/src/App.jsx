import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  AppBar,
  Toolbar,
  Typography,
  Container,
  Tabs,
  Tab,
  Box,
  IconButton
} from '@mui/material';
import {
  Summarize as SummarizeIcon,
  Quiz as QuizIcon,
  School as SchoolIcon,
  Brightness4 as Brightness4Icon,
  Brightness7 as Brightness7Icon
} from '@mui/icons-material';

import TextSummarization from './components/TextSummarization';
import DocumentQA from './components/DocumentQA';
import LearningPath from './components/LearningPath';

function TabPanel({ children, value, index, ...other }) {
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`tabpanel-${index}`}
      aria-labelledby={`tab-${index}`}
      {...other}
    >
      {value === index && <Box>{children}</Box>}
    </div>
  );
}

function App() {
  const [darkMode, setDarkMode] = useState(false);
  const [tabValue, setTabValue] = useState(0);

  const theme = createTheme({
    palette: {
      mode: darkMode ? 'dark' : 'light',
      primary: {
        main: '#1976d2',
      },
      secondary: {
        main: '#dc004e',
      },
    },
  });

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const toggleDarkMode = () => {
    setDarkMode(!darkMode);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <div className="App">
        <AppBar position="static" elevation={2}>
          <Toolbar>
            <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
              AI Microservices Dashboard
            </Typography>
            <IconButton color="inherit" onClick={toggleDarkMode}>
              {darkMode ? <Brightness7Icon /> : <Brightness4Icon />}
            </IconButton>
          </Toolbar>
        </AppBar>

        <Container maxWidth={false} disableGutters>
          <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
            <Tabs
              value={tabValue}
              onChange={handleTabChange}
              aria-label="AI services tabs"
              centered
            >
              <Tab
                icon={<SummarizeIcon />}
                label="Text Summarization"
                id="tab-0"
                aria-controls="tabpanel-0"
              />
              <Tab
                icon={<QuizIcon />}
                label="Document Q&A"
                id="tab-1"
                aria-controls="tabpanel-1"
              />
              <Tab
                icon={<SchoolIcon />}
                label="Learning Path"
                id="tab-2"
                aria-controls="tabpanel-2"
              />
            </Tabs>
          </Box>

          <TabPanel value={tabValue} index={0}>
            <TextSummarization />
          </TabPanel>
          <TabPanel value={tabValue} index={1}>
            <DocumentQA />
          </TabPanel>
          <TabPanel value={tabValue} index={2}>
            <LearningPath />
          </TabPanel>
        </Container>
      </div>
    </ThemeProvider>
  );
}

export default App;