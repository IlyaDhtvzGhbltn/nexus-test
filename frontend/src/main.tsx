import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import CssBaseline from '@mui/material/CssBaseline';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import App from './App';
import { AuthProvider } from './auth';
import './brand/brand.css';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: { main: '#62A744', dark: '#327000', contrastText: '#FFFFFF' },
    secondary: { main: '#343449' },
    success: { main: '#4F9616', contrastText: '#FFFFFF' },
    info: { main: '#C3D7AA', contrastText: '#000000' },
    warning: { main: '#FFDD00', contrastText: '#000000' },
    error: { main: '#F51C1C' },
    text: { primary: '#000000', secondary: '#343449', disabled: '#828282' },
    divider: '#E2E2E2',
    background: { default: '#F7F7F7', paper: '#FFFFFF' },
  },
  shape: { borderRadius: 8 },
  typography: {
    fontFamily: '"Moscow Sans", Arial, sans-serif',
    h4: { fontWeight: 800 },
    h5: { fontWeight: 800 },
    h6: { fontWeight: 800 },
    button: { fontWeight: 800, textTransform: 'none' },
  },
  components: {
    MuiPaper: {
      styleOverrides: { rounded: { borderRadius: 16 } },
    },
    MuiDialog: {
      styleOverrides: { paper: { borderRadius: 16 } },
    },
    MuiAppBar: {
      styleOverrides: {
        root: {
          background: '#FFFFFF',
          color: '#62A744',
          boxShadow: 'none',
          borderBottom: '1px solid #E2E2E2',
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        colorDefault: {
          backgroundColor: '#F3F3F3',
          color: '#000000',
          border: '1px solid #E2E2E2',
        },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        head: { backgroundColor: '#F3F3F3', fontWeight: 800 },
      },
    },
    MuiInputLabel: {
      styleOverrides: {
        root: { color: '#828282' },
      },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        notchedOutline: { borderColor: '#828282' },
        input: {
          color: '#000000',
          '&:-webkit-autofill': {
            WebkitBoxShadow: '0 0 0 1000px #FFFFFF inset',
            WebkitTextFillColor: '#000000',
          },
        },
      },
    },
  },
});

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <BrowserRouter>
        <AuthProvider>
          <App />
        </AuthProvider>
      </BrowserRouter>
    </ThemeProvider>
  </React.StrictMode>,
);
