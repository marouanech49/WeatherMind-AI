import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { CheckCircle2, Eye, EyeOff, Info, UserPlus } from 'lucide-react'
import AsyncBoundary from '../components/common/AsyncBoundary'
import DataTable from '../components/common/DataTable'
import type { Column } from '../components/common/DataTable'
import ErrorMessage from '../components/common/ErrorMessage'
import { toApiError } from '../api/ApiError'
import type { ApiError } from '../api/ApiError'
import { getUsers, registerUser } from '../api/userApi'
import { useApiResource } from '../hooks/useApiResource'
import { registrationSchema } from '../types/user'
import type { RegistrationForm, User } from '../types/user'

const COLUMNS: Column<User>[] = [
  { key: 'id', header: 'ID', render: (u) => String(u.id ?? '—'), sortValue: (u) => (typeof u.id === 'number' ? u.id : String(u.id ?? '')) },
  { key: 'username', header: 'Username', render: (u) => u.username, sortValue: (u) => u.username },
  { key: 'email', header: 'Email', render: (u) => u.email, sortValue: (u) => u.email },
]

const inputClass = 'mt-1 w-full rounded-xl border bg-white px-3 py-2 text-sm shadow-sm'

export default function Users() {
  const users = useApiResource(getUsers)
  const [showPassword, setShowPassword] = useState(false)
  const [submitError, setSubmitError] = useState<ApiError | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<RegistrationForm>({
    resolver: zodResolver(registrationSchema),
    defaultValues: { username: '', email: '', password: '' },
  })

  const onSubmit = async (values: RegistrationForm) => {
    setSubmitError(null)
    setSuccess(null)
    try {
      await registerUser(values)
      reset()
      setSuccess(`Account "${values.username}" was registered.`)
      users.reload()
    } catch (error: unknown) {
      setSubmitError(toApiError(error))
    }
  }

  const fieldClass = (hasError: boolean) => `${inputClass} ${hasError ? 'border-red-400' : 'border-line'}`

  return (
    <div className="mx-auto grid max-w-7xl gap-6 xl:grid-cols-5">
      <div className="space-y-4 xl:col-span-2">
        <div className="flex items-start gap-3 rounded-2xl border border-sky-200 bg-sky-50 p-4 text-sm text-sky-900">
          <Info size={18} className="mt-0.5 shrink-0" aria-hidden="true" />
          <p>The backend has no login or authentication endpoint. This page only registers accounts and lists them; nobody can sign in.</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4 rounded-2xl border border-line bg-white p-5 shadow-sm">
          <h2 className="text-sm font-semibold">Register a user</h2>

          <div>
            <label htmlFor="username" className="text-sm font-medium">Username</label>
            <input
              id="username"
              type="text"
              autoComplete="username"
              aria-invalid={errors.username ? 'true' : 'false'}
              aria-describedby={errors.username ? 'username-error' : undefined}
              className={fieldClass(Boolean(errors.username))}
              {...register('username')}
            />
            {errors.username && <p id="username-error" className="mt-1 text-xs text-red-700">{errors.username.message}</p>}
          </div>

          <div>
            <label htmlFor="email" className="text-sm font-medium">Email</label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              aria-invalid={errors.email ? 'true' : 'false'}
              aria-describedby={errors.email ? 'email-error' : undefined}
              className={fieldClass(Boolean(errors.email))}
              {...register('email')}
            />
            {errors.email && <p id="email-error" className="mt-1 text-xs text-red-700">{errors.email.message}</p>}
          </div>

          <div>
            <label htmlFor="password" className="text-sm font-medium">Password</label>
            <div className="relative">
              <input
                id="password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="new-password"
                aria-invalid={errors.password ? 'true' : 'false'}
                aria-describedby={errors.password ? 'password-error' : 'password-hint'}
                className={`${fieldClass(Boolean(errors.password))} pr-10`}
                {...register('password')}
              />
              <button
                type="button"
                onClick={() => setShowPassword((visible) => !visible)}
                className="absolute right-2 top-1/2 -translate-y-1/2 rounded p-1 text-ink-soft hover:text-ink"
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
            {errors.password ? (
              <p id="password-error" className="mt-1 text-xs text-red-700">{errors.password.message}</p>
            ) : (
              <p id="password-hint" className="mt-1 text-xs text-ink-soft">At least 8 characters. It is sent to the backend and never kept by this page.</p>
            )}
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex items-center gap-2 rounded-xl bg-brand px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-60"
          >
            <UserPlus size={16} aria-hidden="true" />
            {isSubmitting ? 'Registering…' : 'Register user'}
          </button>

          {success && (
            <p role="status" className="flex items-center gap-2 text-sm text-emerald-800">
              <CheckCircle2 size={16} aria-hidden="true" />
              {success}
            </p>
          )}
          {submitError && <ErrorMessage title="Registration failed" error={submitError} />}
        </form>
      </div>

      <div className="xl:col-span-3">
        <h2 className="mb-3 text-sm font-semibold">Registered users</h2>
        <AsyncBoundary data={users.data} error={users.error} onRetry={users.reload} loadingLabel="Loading users…" errorTitle="User list unavailable">
          {(rows) => (
            <DataTable
              caption="Registered users"
              columns={COLUMNS}
              rows={rows}
              getRowKey={(row) => `${row.id ?? ''}-${row.username}`}
              pageSize={10}
              emptyTitle="No users registered yet"
              emptyDescription="Use the form to register the first account."
            />
          )}
        </AsyncBoundary>
      </div>
    </div>
  )
}
