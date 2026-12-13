import { ReactNode } from 'react';
import { AppBar, Box, Button, Container, Toolbar, Typography } from '@mui/material';
import LogoutIcon from '@mui/icons-material/Logout';
import logo from '../brand/logo.png';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../auth';

const navItems = [
  { label: 'Repositories', path: '/repositories' },
  { label: 'Users', path: '/users' },
  { label: 'Roles', path: '/roles' },
  { label: 'Security', path: '/security' },
];

export default function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const location = useLocation();

  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <Box component="img" src={logo} alt="ЦОДД" sx={{ height: 44, mr: 1.5, my: 0.5 }} />
          <Typography variant="h6" sx={{ mr: 4 }}>
            Artifact Repository
          </Typography>
          {navItems.map((item) => (
            <Button
              key={item.path}
              component={Link}
              to={item.path}
              color="inherit"
              sx={{
                color: '#000000',
                borderBottom: location.pathname === item.path ? '2px solid #62A744' : 'none',
                borderRadius: 0,
              }}
            >
              {item.label}
            </Button>
          ))}
          <Box sx={{ flexGrow: 1 }} />
          <Typography sx={{ mr: 2, color: '#000000' }}>{user?.login}</Typography>
          <Button startIcon={<LogoutIcon />} onClick={logout} sx={{ color: '#000000' }}>
            Logout
          </Button>
        </Toolbar>
      </AppBar>
      <Container maxWidth="lg" sx={{ py: 4 }}>
        {children}
      </Container>
    </>
  );
}
