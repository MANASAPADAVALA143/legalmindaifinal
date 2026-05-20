import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const schema = z.object({
  email: z.string().email(),
  password: z.string().min(8),
  remember: z.boolean().optional(),
});

type FormValues = z.infer<typeof schema>;

const Login = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { register, handleSubmit, formState } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { remember: true },
  });

  const onSubmit = async (values: FormValues) => {
    setError(null);
    setSubmitting(true);
    try {
      await login(values.email, values.password);
      navigate('/dashboard');
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Login failed');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-50">
      <form onSubmit={handleSubmit(onSubmit)} className="w-full max-w-md bg-slate-900 p-6 rounded-xl shadow-xl space-y-4">
        <h1 className="text-xl font-semibold text-center">Sign in to AttorneyAI</h1>
        {error && <p className="text-xs text-red-400">{error}</p>}
        <div>
          <label className="text-xs text-slate-400">Email</label>
          <input
            {...register('email')}
            className="w-full mt-1 px-3 py-2 rounded-md bg-slate-800 border border-slate-700 text-sm"
          />
          {formState.errors.email && (
            <p className="text-xs text-red-400 mt-1">{formState.errors.email.message}</p>
          )}
        </div>
        <div>
          <label className="text-xs text-slate-400">Password</label>
          <input
            type="password"
            {...register('password')}
            className="w-full mt-1 px-3 py-2 rounded-md bg-slate-800 border border-slate-700 text-sm"
          />
          {formState.errors.password && (
            <p className="text-xs text-red-400 mt-1">{formState.errors.password.message}</p>
          )}
        </div>
        <div className="flex items-center justify-between text-xs">
          <label className="flex items-center gap-2">
            <input type="checkbox" {...register('remember')} className="accent-amber-400" />
            Remember me
          </label>
          <Link to="/forgot-password" className="text-amber-300 hover:underline">
            Forgot password?
          </Link>
        </div>
        <button
          type="submit"
          disabled={submitting}
          className="w-full mt-2 py-2 rounded-md bg-amber-400 text-slate-900 text-sm font-semibold hover:bg-amber-300 disabled:opacity-60"
        >
          {submitting ? 'Signing in…' : 'Sign in'}
        </button>
        <div className="mt-3 text-xs text-slate-400 text-center">
          Don&apos;t have an account?{' '}
          <Link to="/signup" className="text-amber-300 hover:underline">
            Sign up
          </Link>
        </div>
      </form>
    </div>
  );
};

export default Login;

