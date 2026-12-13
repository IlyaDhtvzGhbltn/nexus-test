import { FormEvent, useEffect, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Link,
  Paper,
  TextField,
  Typography,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../auth';
import { api, apiErrorMessage } from '../api';

const BOT_HINT =
  'To receive codes, open the TDMVerify bot in TDM and press "Start chat" (one time only).';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [loginName, setLoginName] = useState('');
  const [password, setPassword] = useState('');
  const [code, setCode] = useState('');
  const [codeStep, setCodeStep] = useState(false);
  const [twoFactor, setTwoFactor] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [reset, setReset] = useState<{ sent: boolean; code: string; newPassword: string } | null>(
    null,
  );

  useEffect(() => {
    api
      .get<{ two_factor: boolean }>('/api/auth/features')
      .then((res) => setTwoFactor(res.data.two_factor))
      .catch(() => {});
  }, []);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setInfo(null);
    setSubmitting(true);
    try {
      const result = await login(loginName, password, codeStep ? code : undefined);
      if (result === 'code_required') {
        setCodeStep(true);
        setInfo('Code sent to your TDM. Enter it below.');
      } else {
        navigate('/repositories');
      }
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  const resendCode = async () => {
    setError(null);
    setInfo(null);
    try {
      await login(loginName, password);
      setInfo('New code sent to your TDM.');
    } catch (err) {
      setError(apiErrorMessage(err));
    }
  };

  const resetSend = async () => {
    setError(null);
    try {
      await api.post('/api/auth/password-reset/send', { login: loginName });
      setReset({ sent: true, code: '', newPassword: '' });
    } catch (err) {
      setError(apiErrorMessage(err));
    }
  };

  const resetConfirm = async () => {
    if (!reset) return;
    setError(null);
    try {
      await api.post('/api/auth/password-reset/confirm', {
        login: loginName,
        code: reset.code,
        new_password: reset.newPassword,
      });
      setReset(null);
      setInfo('Password changed. Sign in with the new password.');
      setPassword('');
      setCodeStep(false);
      setCode('');
    } catch (err) {
      setError(apiErrorMessage(err));
    }
  };

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', mt: 12 }}>
      <Paper sx={{ p: 4, width: 380 }}>
        <Typography variant="h5" gutterBottom>
          Artifact Repository
        </Typography>
        <Typography color="text.secondary" gutterBottom>
          Admin panel sign in
        </Typography>
        <form onSubmit={handleSubmit}>
          <TextField
            label="Login"
            fullWidth
            margin="normal"
            value={loginName}
            onChange={(e) => setLoginName(e.target.value)}
            autoFocus
            disabled={codeStep}
          />
          <TextField
            label="Password"
            type="password"
            fullWidth
            margin="normal"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            disabled={codeStep}
          />
          {codeStep && (
            <>
              <TextField
                label="Code from TDM"
                fullWidth
                margin="normal"
                value={code}
                onChange={(e) => setCode(e.target.value)}
                autoFocus
              />
              <Typography color="text.secondary" variant="body2">
                {BOT_HINT}
              </Typography>
              <Link component="button" type="button" variant="body2" onClick={resendCode}>
                Send code again
              </Link>
            </>
          )}
          {info && (
            <Alert severity="info" sx={{ mt: 1 }}>
              {info}
            </Alert>
          )}
          {error && (
            <Alert severity="error" sx={{ mt: 1 }}>
              {error}
            </Alert>
          )}
          <Button
            type="submit"
            variant="contained"
            fullWidth
            sx={{ mt: 3 }}
            disabled={submitting || !loginName || !password || (codeStep && !code)}
          >
            Sign in
          </Button>
        </form>
        {twoFactor && !codeStep && (
          <Box sx={{ mt: 2, textAlign: 'center' }}>
            <Link
              component="button"
              type="button"
              variant="body2"
              onClick={() => setReset({ sent: false, code: '', newPassword: '' })}
            >
              Forgot password?
            </Link>
          </Box>
        )}
      </Paper>

      <Dialog open={reset !== null} onClose={() => setReset(null)} fullWidth maxWidth="xs">
        <DialogTitle>Password reset</DialogTitle>
        {reset && (
          <DialogContent>
            <TextField
              label="Login"
              fullWidth
              margin="normal"
              value={loginName}
              onChange={(e) => setLoginName(e.target.value)}
              disabled={reset.sent}
            />
            {!reset.sent ? (
              <Typography color="text.secondary" variant="body2">
                A code will be sent to the TDM linked to this account's phone. {BOT_HINT}
              </Typography>
            ) : (
              <>
                <TextField
                  label="Code from TDM"
                  fullWidth
                  margin="normal"
                  value={reset.code}
                  onChange={(e) => setReset({ ...reset, code: e.target.value })}
                  autoFocus
                />
                <TextField
                  label="New password"
                  type="password"
                  fullWidth
                  margin="normal"
                  value={reset.newPassword}
                  onChange={(e) => setReset({ ...reset, newPassword: e.target.value })}
                />
              </>
            )}
            {error && (
              <Alert severity="error" sx={{ mt: 1 }}>
                {error}
              </Alert>
            )}
          </DialogContent>
        )}
        <DialogActions>
          <Button onClick={() => setReset(null)}>Cancel</Button>
          {reset && !reset.sent ? (
            <Button variant="contained" onClick={resetSend} disabled={!loginName}>
              Send code
            </Button>
          ) : (
            <Button
              variant="contained"
              onClick={resetConfirm}
              disabled={!reset || !reset.code || !reset.newPassword}
            >
              Set new password
            </Button>
          )}
        </DialogActions>
      </Dialog>
    </Box>
  );
}
