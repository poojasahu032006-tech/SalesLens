
import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');

    if (password.length < 8) {
      setError('Password must be at least 8 characters long.');
      return;
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    setSubmitting(true);

    try {
      await register(username.trim(), email.trim(), password);
      navigate('/login', {
        replace: true,
        state: { registered: true, email: email.trim() },
      });
    } catch (err) {
      setError(err.message || 'Unable to create account. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-vh-100 bg-light d-flex align-items-center justify-content-center p-3">
      <div className="card border-0 shadow-sm rounded-4 w-100" style={{ maxWidth: '460px' }}>
        <div className="card-body p-4 p-md-5">
          <div className="text-center mb-4">
            <div
              className="bg-primary text-white rounded-3 d-inline-flex align-items-center justify-content-center mb-3"
              style={{ width: '54px', height: '54px' }}
            >
              <i className="bi bi-person-plus fs-3"></i>
            </div>
            <h1 className="h3 fw-bold mb-1">Create your account</h1>
            <p className="text-secondary mb-0">Get started with SalesLens</p>
          </div>

          {error && <div className="alert alert-danger" role="alert">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label htmlFor="username" className="form-label fw-semibold">Username</label>
              <input
                id="username"
                type="text"
                className="form-control"
                placeholder="Choose a username"
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                minLength={3}
                maxLength={50}
                pattern="[A-Za-z0-9_]+"
                title="Use 3-50 letters, numbers, or underscores."
                autoComplete="username"
                required
              />
              <small className="text-secondary">3–50 letters, numbers, or underscores.</small>
            </div>

            <div className="mb-3">
              <label htmlFor="register-email" className="form-label fw-semibold">Email address</label>
              <input
                id="register-email"
                type="email"
                className="form-control"
                placeholder="you@example.com"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                autoComplete="email"
                required
              />
            </div>

            <div className="mb-3">
              <label htmlFor="register-password" className="form-label fw-semibold">Password</label>
              <input
                id="register-password"
                type="password"
                className="form-control"
                placeholder="At least 8 characters"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                minLength={8}
                autoComplete="new-password"
                required
              />
            </div>

            <div className="mb-4">
              <label htmlFor="confirm-password" className="form-label fw-semibold">Confirm password</label>
              <input
                id="confirm-password"
                type="password"
                className="form-control"
                placeholder="Re-enter your password"
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
                autoComplete="new-password"
                required
              />
            </div>

            <button type="submit" className="btn btn-primary btn-lg w-100" disabled={submitting}>
              {submitting ? 'Creating account...' : 'Create Account'}
            </button>
          </form>

          <p className="text-center text-secondary mt-4 mb-0">
            Already registered? <Link to="/login" className="fw-semibold text-decoration-none">Sign in</Link>
          </p>

          <div className="text-center border-top mt-4 pt-3">
            <small className="text-secondary">New accounts receive the viewer role.</small>
          </div>
        </div>
      </div>
    </div>
  );
}
