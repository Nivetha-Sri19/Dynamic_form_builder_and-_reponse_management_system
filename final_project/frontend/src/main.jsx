import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './styles.css';

/* =========================================================
   API CONFIGURATION
   ========================================================= */

const API = '/api/v1';

async function api(path, options = {}) {
  const token = localStorage.getItem('access_token');

  const headers = {
    ...(options.body
      ? {
          'Content-Type': 'application/json',
        }
      : {}),
    ...(options.headers || {}),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API}${path}`, {
    ...options,
    headers,
  });

  const text = await response.text();

  let data = null;

  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!response.ok) {
    throw new Error(
      data?.detail
        ? typeof data.detail === 'string'
          ? data.detail
          : JSON.stringify(data.detail)
        : `Request failed (${response.status})`
    );
  }

  return data;
}

/* =========================================================
   LOGIN / REGISTER
   ========================================================= */

function Login({ onLogin }) {
  const [register, setRegister] = useState(false);

  const [username, setUsername] = useState('');
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();

    setError('');
    setLoading(true);

    try {
      if (register) {
        await api('/auth/register', {
          method: 'POST',

          body: JSON.stringify({
            username,
            first_name: firstName,
            last_name: lastName,
            email,
            password,
          }),
        });
      }

      const tokenResponse = await api('/auth/login', {
        method: 'POST',

        body: JSON.stringify({
          email,
          password,
        }),
      });

      localStorage.setItem(
        'access_token',
        tokenResponse.access_token
      );

      if (tokenResponse.refresh_token) {
        localStorage.setItem(
          'refresh_token',
          tokenResponse.refresh_token
        );
      }

      onLogin();
    } catch (error) {
      setError(error.message);
    } finally {
      setLoading(false);
    }
  }

  function switchMode() {
    setRegister((value) => !value);
    setError('');
  }

  return (
    <div className="auth">
      <div className="card auth-card">

        <h1>Dynamic Form Builder</h1>

        <p className="muted">
          Create forms, collect responses and view analytics.
        </p>

        <form onSubmit={submit}>

          {register && (
            <>
              <input
                type="text"
                placeholder="Username"
                value={username}
                onChange={(event) =>
                  setUsername(event.target.value)
                }
                required
              />

              <input
                type="text"
                placeholder="First name"
                value={firstName}
                onChange={(event) =>
                  setFirstName(event.target.value)
                }
                required
              />

              <input
                type="text"
                placeholder="Last name"
                value={lastName}
                onChange={(event) =>
                  setLastName(event.target.value)
                }
                required
              />
            </>
          )}

          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(event) =>
              setEmail(event.target.value)
            }
            required
          />

          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(event) =>
              setPassword(event.target.value)
            }
            required
          />

          <button
            type="submit"
            disabled={loading}
          >
            {loading
              ? 'Please wait...'
              : register
              ? 'Create account'
              : 'Login'}
          </button>

          {error && (
            <div className="error">
              {error}
            </div>
          )}
        </form>

        <button
          type="button"
          className="link"
          onClick={switchMode}
        >
          {register
            ? 'Already have an account? Login'
            : 'Create a new account'}
        </button>

      </div>
    </div>
  );
}

/* =========================================================
   MAIN APP
   ========================================================= */

function App() {
  const publicId = new URLSearchParams(
    window.location.search
  ).get('public');

  /*
   * Public form does not require login.
   */
  if (publicId) {
    return (
      <PublicForm
        id={publicId}
      />
    );
  }

  const [token, setToken] = useState(
    localStorage.getItem('access_token')
  );

  const [me, setMe] = useState(null);

  const [page, setPage] = useState('dashboard');

  const [selected, setSelected] = useState(null);

  useEffect(() => {
    if (!token) {
      setMe(null);
      return;
    }

    api('/auth/me')
      .then(setMe)
      .catch(() => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');

        setToken(null);
      });
  }, [token]);

  /*
   * Not logged in
   */
  if (!token) {
    return (
      <Login
        onLogin={() => {
          setToken(
            localStorage.getItem(
              'access_token'
            )
          );
        }}
      />
    );
  }

  function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');

    setToken(null);
    setMe(null);
  }

  function navigateTo(nextPage) {
    setPage(nextPage);
    setSelected(null);
  }

  return (
    <div className="app">

      {/* =====================================================
          SIDEBAR
          ===================================================== */}

      <aside>

        <div className="brand">
          Dynamic Form Builder
        </div>

        <button
          className={
            page === 'dashboard'
              ? 'nav active'
              : 'nav'
          }
          onClick={() =>
            navigateTo('dashboard')
          }
        >
          Dashboard
        </button>

        <button
          className={
            page === 'forms'
              ? 'nav active'
              : 'nav'
          }
          onClick={() =>
            navigateTo('forms')
          }
        >
          Forms
        </button>

        <button
          className={
            page === 'create'
              ? 'nav active'
              : 'nav'
          }
          onClick={() =>
            navigateTo('create')
          }
        >
          + Create Form
        </button>

        <div className="spacer" />

        {/* USER INFORMATION */}

        <div className="userbox">

          <b>
            {me?.name ||
              `${me?.first_name || ''} ${
                me?.last_name || ''
              }`.trim() ||
              me?.username ||
              'User'}
          </b>

          {me?.email && (
            <span>
              {me.email}
            </span>
          )}

          {me?.role_name && (
            <span>
              Role: {me.role_name}
            </span>
          )}

          <button
            className="nav"
            onClick={logout}
          >
            Logout
          </button>

        </div>

      </aside>

      {/* =====================================================
          MAIN CONTENT
          ===================================================== */}

      <main>

        <header>

          <h2>
            {page === 'dashboard'
              ? 'Dashboard'
              : page === 'forms'
              ? selected
                ? 'Form Details'
                : 'My Forms'
              : page === 'create'
              ? 'Create Form'
              : 'Dashboard'}
          </h2>

        </header>

        {/* DASHBOARD */}

        {page === 'dashboard' && (
          <Dashboard />
        )}

        {/* FORMS LIST */}

        {page === 'forms' &&
          !selected && (
            <Forms
              onOpen={(id) =>
                setSelected(id)
              }
            />
          )}

        {/* FORM DETAILS */}

        {page === 'forms' &&
          selected && (
            <FormDetails
              id={selected}
              onBack={() =>
                setSelected(null)
              }
            />
          )}

        {/* CREATE FORM */}

        {page === 'create' && (
          <CreateForm
            onCreated={(id) => {
              setSelected(id);
              setPage('forms');
            }}
          />
        )}

      </main>

    </div>
  );
}

/* =========================================================
   PUBLIC FORM
   ========================================================= */

function PublicForm({ id }) {
  const [form, setForm] = useState(null);

  const [answers, setAnswers] = useState({});

  const [done, setDone] = useState(false);

  const [error, setError] = useState('');

  const [submitting, setSubmitting] =
    useState(false);

  useEffect(() => {
    api(`/forms/public/${id}`)
      .then(setForm)
      .catch((error) =>
        setError(error.message)
      );
  }, [id]);

  function setAnswer(fieldId, value) {
    setAnswers((current) => ({
      ...current,
      [fieldId]: value,
    }));
  }

  async function submit(event) {
    event.preventDefault();

    setError('');
    setSubmitting(true);

    try {
      await api(
        `/responses/forms/${id}/submit`,
        {
          method: 'POST',

          body: JSON.stringify({
            answers: form.fields.map(
              (field) => ({
                field_id: field.id,

                value:
                  answers[field.id] ?? '',
              })
            ),
          }),
        }
      );

      setDone(true);
    } catch (error) {
      setError(error.message);
    } finally {
      setSubmitting(false);
    }
  }

  /* ERROR */

  if (error && !form) {
    return (
      <div className="auth">

        <div className="card auth-card">

          <h1>
            Unable to load form
          </h1>

          <div className="error">
            {error}
          </div>

        </div>

      </div>
    );
  }

  /* LOADING */

  if (!form) {
    return (
      <div className="auth">

        <div className="card auth-card">

          <h1>
            Loading form...
          </h1>

          <p className="muted">
            Please wait while the form loads.
          </p>

        </div>

      </div>
    );
  }

  /* SUCCESS */

  if (done) {
    return (
      <div className="auth">

        <div className="card auth-card">

          <h1>
            Thank you! 🎉
          </h1>

          <p className="muted">
            Your response was submitted
            successfully.
          </p>

          <button
            onClick={() => {
              setAnswers({});
              setDone(false);
            }}
          >
            Submit another response
          </button>

        </div>

      </div>
    );
  }

  /* FORM */

  return (
    <div className="auth">

      <div className="card public-card">

        <h1>
          {form.title}
        </h1>

        {form.description && (
          <p className="muted">
            {form.description}
          </p>
        )}

        <form onSubmit={submit}>

          {form.fields.map(
            (field) => (
              <div
                className="public-field"
                key={field.id}
              >

                <label>
                  <b>
                    {field.label}
                  </b>

                  {field.is_required &&
                    ' *'}
                </label>

                {/* TEXTAREA */}

                {field.field_type ===
                'textarea' ? (
                  <textarea
                    placeholder={
                      field.placeholder || ''
                    }
                    required={
                      field.is_required
                    }
                    onChange={(event) =>
                      setAnswer(
                        field.id,
                        event.target.value
                      )
                    }
                  />
                ) : field.field_type ===
                  'dropdown' ? (

                  /* DROPDOWN */

                  <select
                    required={
                      field.is_required
                    }
                    defaultValue=""
                    onChange={(event) =>
                      setAnswer(
                        field.id,
                        event.target.value
                      )
                    }
                  >

                    <option value="">
                      Select...
                    </option>

                    {field.options?.map(
                      (option) => (
                        <option
                          key={option.id}
                          value={
                            option.value
                          }
                        >
                          {option.label}
                        </option>
                      )
                    )}

                  </select>

                ) : field.field_type ===
                  'radio' ? (

                  /* RADIO */

                  <div className="choice">

                    {field.options?.map(
                      (option) => (
                        <label
                          key={option.id}
                        >

                          <input
                            type="radio"
                            name={`field-${field.id}`}
                            value={
                              option.value
                            }
                            required={
                              field.is_required
                            }
                            onChange={(
                              event
                            ) =>
                              setAnswer(
                                field.id,
                                event.target.value
                              )
                            }
                          />

                          {option.label}

                        </label>
                      )
                    )}

                  </div>

                ) : field.field_type ===
                  'checkbox' ? (

                  /* CHECKBOX */

                  <div className="choice">

                    {field.options?.map(
                      (option) => {

                        const current =
                          answers[
                            field.id
                          ] || [];

                        const checked =
                          current.includes(
                            option.value
                          );

                        return (
                          <label
                            key={option.id}
                          >

                            <input
                              type="checkbox"
                              value={
                                option.value
                              }
                              checked={
                                checked
                              }
                              onChange={(
                                event
                              ) => {

                                const values =
                                  event
                                    .target
                                    .checked
                                    ? [
                                        ...current,
                                        option.value,
                                      ]
                                    : current.filter(
                                        (
                                          value
                                        ) =>
                                          value !==
                                          option.value
                                      );

                                setAnswer(
                                  field.id,
                                  values
                                );
                              }}
                            />

                            {option.label}

                          </label>
                        );
                      }
                    )}

                  </div>

                ) : (

                  /* NORMAL INPUT */

                  <input
                    type={
                      field.field_type ===
                      'number'
                        ? 'number'
                        : field.field_type ===
                          'email'
                        ? 'email'
                        : field.field_type ===
                          'date'
                        ? 'date'
                        : field.field_type ===
                          'file'
                        ? 'file'
                        : 'text'
                    }
                    placeholder={
                      field.placeholder || ''
                    }
                    required={
                      field.is_required
                    }
                    onChange={(event) =>
                      setAnswer(
                        field.id,
                        field.field_type ===
                          'file'
                          ? event.target.files?.[0]?.name ||
                            ''
                          : event.target.value
                      )
                    }
                  />

                )}

              </div>
            )
          )}

          <button
            type="submit"
            disabled={submitting}
          >
            {submitting
              ? 'Submitting...'
              : 'Submit response'}
          </button>

          {error && (
            <div className="error">
              {error}
            </div>
          )}

        </form>

      </div>

    </div>
  );
}

/* =========================================================
   DASHBOARD
   ========================================================= */

function Dashboard() {
  const [dashboard, setDashboard] =
    useState(null);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState('');

  useEffect(() => {
    setLoading(true);

    api('/dashboard')
      .then(setDashboard)
      .catch((error) =>
        setError(error.message)
      )
      .finally(() =>
        setLoading(false)
      );
  }, []);

  if (loading) {
    return (
      <div className="card">
        <p className="muted">
          Loading dashboard...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card">

        <h3>
          Dashboard unavailable
        </h3>

        <div className="error">
          {error}
        </div>

      </div>
    );
  }

  const summary =
    dashboard?.summary || {};

  return (
    <div className="grid">

      {/* TOTAL FORMS */}

      <div className="stat">

        <span>
          Total Forms
        </span>

        <strong>
          {summary.total_forms ?? 0}
        </strong>

      </div>

      {/* ACTIVE FORMS */}

      <div className="stat">

        <span>
          Active Forms
        </span>

        <strong>
          {summary.active_forms ?? 0}
        </strong>

      </div>

      {/* RESPONSES */}

      <div className="stat">

        <span>
          Total Responses
        </span>

        <strong>
          {summary.total_responses ?? 0}
        </strong>

      </div>

      {/* POPULAR FORMS */}

      <div className="card wide">

        <h3>
          Popular Forms
        </h3>

        <p className="muted">
          Forms receiving the most responses
        </p>

        <div style={{ marginTop: '15px' }}>

          {dashboard?.top_forms?.length ? (

            dashboard.top_forms.map(
              (form) => (
                <div
                  className="row"
                  key={form.form_id}
                >

                  <span>
                    {form.title}
                  </span>

                  <b>
                    {form.response_count}
                  </b>

                </div>
              )
            )

          ) : (

            <p className="muted">
              Create and publish a form
              to see activity.
            </p>

          )}

        </div>

      </div>

    </div>
  );
}

/* =========================================================
   FORMS LIST
   ========================================================= */

function Forms({ onOpen }) {
  const [forms, setForms] =
    useState([]);

  const [search, setSearch] =
    useState('');

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState('');

  async function load() {
    setLoading(true);
    setError('');

    try {
      const result = await api(
        `/forms?search=${encodeURIComponent(
          search
        )}`
      );

      setForms(
        Array.isArray(result)
          ? result
          : result?.items || []
      );
    } catch (error) {
      setError(error.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    const timer = setTimeout(() => {
      load();
    }, 250);

    return () =>
      clearTimeout(timer);
  }, [search]);

  return (
    <div className="card">

      {/* TOOLBAR */}

      <div className="toolbar">

        <input
          placeholder="Search forms..."
          value={search}
          onChange={(event) =>
            setSearch(
              event.target.value
            )
          }
        />

        <button
          className="secondary"
          onClick={load}
        >
          Refresh
        </button>

      </div>

      {/* ERROR */}

      {error && (
        <div className="error">
          {error}
        </div>
      )}

      {/* LOADING */}

      {loading ? (

        <div className="loading">
          Loading forms...
        </div>

      ) : forms.length ? (

        <div className="list">

          {forms.map(
            (form) => (
              <div
                className="form-row"
                key={form.id}
              >

                <div>

                  <h3>
                    {form.title}
                  </h3>

                  <p>
                    {form.description ||
                      'No description available'}
                  </p>

                </div>

                <div className="badges">

                  <span>
                    {form.is_active
                      ? 'Active'
                      : 'Disabled'}
                  </span>

                  <span>
                    {form.is_published
                      ? 'Published'
                      : 'Draft'}
                  </span>

                  <span>
                    {form.response_count ?? 0}{' '}
                    responses
                  </span>

                  <button
                    onClick={() =>
                      onOpen(form.id)
                    }
                  >
                    Open
                  </button>

                </div>

              </div>
            )
          )}

        </div>

      ) : (

        <div className="loading">

          <h3>
            No forms found
          </h3>

          <p className="muted">
            Create your first form to get started.
          </p>

        </div>

      )}

    </div>
  );
}

/* =========================================================
   CREATE FORM
   ========================================================= */

const emptyField = () => ({
  label: '',
  field_type: 'text',
  placeholder: '',
  help_text: '',
  is_required: false,
  order_index: 0,
  options: [],
});

function CreateForm({ onCreated }) {
  const [title, setTitle] =
    useState('');

  const [description, setDescription] =
    useState('');

  const [published, setPublished] =
    useState(true);

  const [fields, setFields] =
    useState([
      emptyField(),
    ]);

  const [error, setError] =
    useState('');

  const [loading, setLoading] =
    useState(false);

  function updateField(
    index,
    key,
    value
  ) {
    setFields((current) =>
      current.map(
        (field, fieldIndex) =>
          fieldIndex === index
            ? {
                ...field,
                [key]: value,
              }
            : field
      )
    );
  }

  function addField() {
    setFields((current) => [
      ...current,

      {
        ...emptyField(),

        order_index:
          current.length,
      },
    ]);
  }

  function removeField(index) {
    setFields((current) =>
      current
        .filter(
          (_, fieldIndex) =>
            fieldIndex !== index
        )
        .map(
          (
            field,
            fieldIndex
          ) => ({
            ...field,

            order_index:
              fieldIndex,
          })
        )
    );
  }

  function updateOptions(
    index,
    value
  ) {
    const options =
      value
        .split(',')
        .map(
          (
            item,
            optionIndex
          ) => ({
            label: item.trim(),

            value: item
              .trim()
              .toLowerCase()
              .replace(
                /\s+/g,
                '-'
              ),

            order_index:
              optionIndex,
          })
        )
        .filter(
          (option) =>
            option.label
        );

    updateField(
      index,
      'options',
      options
    );
  }

  async function submit(event) {
    event.preventDefault();

    setError('');

    if (!title.trim()) {
      setError(
        'Please enter a form title.'
      );
      return;
    }

    const validFields =
      fields.filter(
        (field) =>
          field.label.trim()
      );

    if (!validFields.length) {
      setError(
        'Please add at least one field.'
      );
      return;
    }

    setLoading(true);

    try {
      const form =
        await api('/forms', {
          method: 'POST',

          body: JSON.stringify({
            title:
              title.trim(),

            description:
              description.trim(),

            is_published:
              published,

            is_active:
              true,

            allow_public_submission:
              true,

            allow_response_editing:
              true,

            fields:
              validFields.map(
                (
                  field,
                  index
                ) => ({
                  ...field,

                  order_index:
                    index,

                  options:
                    field.options?.map(
                      (
                        option,
                        optionIndex
                      ) => ({
                        ...option,

                        order_index:
                          optionIndex,
                      })
                    ),
                })
              ),
          }),
        });

      onCreated(form.id);

    } catch (error) {
      setError(error.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">

      <form
        onSubmit={submit}
      >

        {/* FORM TITLE */}

        <input
          className="big"
          placeholder="Form title"
          value={title}
          onChange={(event) =>
            setTitle(
              event.target.value
            )
          }
          required
        />

        {/* DESCRIPTION */}

        <textarea
          placeholder="Describe what this form is for..."
          value={description}
          onChange={(event) =>
            setDescription(
              event.target.value
            )
          }
        />

        {/* PUBLISH */}

        <label className="check">

          <input
            type="checkbox"
            checked={published}
            onChange={(event) =>
              setPublished(
                event.target.checked
              )
            }
          />

          Publish immediately

        </label>

        <h3>
          Form Fields
        </h3>

        <p
          className="muted"
          style={{
            marginBottom:
              '18px',
          }}
        >
          Add and configure the fields
          users will fill in.
        </p>

        {/* FIELDS */}

        {fields.map(
          (field, index) => (
            <div
              className="field-editor"
              key={index}
            >

              <div className="field-head">

                <b>
                  Field {index + 1}
                </b>

                {fields.length > 1 && (
                  <button
                    type="button"
                    className="danger small"
                    onClick={() =>
                      removeField(
                        index
                      )
                    }
                  >
                    Remove
                  </button>
                )}

              </div>

              {/* LABEL */}

              <input
                placeholder="Question / field label"
                value={field.label}
                onChange={(event) =>
                  updateField(
                    index,
                    'label',
                    event.target.value
                  )
                }
                required
              />

              {/* TYPE */}

              <select
                value={
                  field.field_type
                }
                onChange={(event) =>
                  updateField(
                    index,
                    'field_type',
                    event.target.value
                  )
                }
              >

                {[
                  'text',
                  'textarea',
                  'number',
                  'email',
                  'date',
                  'dropdown',
                  'checkbox',
                  'radio',
                  'file',
                  'rating',
                ].map(
                  (type) => (
                    <option
                      key={type}
                      value={type}
                    >
                      {type
                        .charAt(0)
                        .toUpperCase() +
                        type.slice(1)}
                    </option>
                  )
                )}

              </select>

              {/* PLACEHOLDER */}

              <input
                placeholder="Placeholder text"
                value={
                  field.placeholder
                }
                onChange={(event) =>
                  updateField(
                    index,
                    'placeholder',
                    event.target.value
                  )
                }
              />

              {/* REQUIRED */}

              <label className="check">

                <input
                  type="checkbox"
                  checked={
                    field.is_required
                  }
                  onChange={(event) =>
                    updateField(
                      index,
                      'is_required',
                      event.target.checked
                    )
                  }
                />

                Required

              </label>

              {/* OPTIONS */}

              {[
                'dropdown',
                'checkbox',
                'radio',
              ].includes(
                field.field_type
              ) && (
                <input
                  placeholder="Options: Red, Green, Blue"
                  value={
                    field.options
                      ?.map(
                        (option) =>
                          option.label
                      )
                      .join(', ') ||
                    ''
                  }
                  onChange={(event) =>
                    updateOptions(
                      index,
                      event.target.value
                    )
                  }
                />
              )}

            </div>
          )
        )}

        {/* ADD FIELD */}

        <button
          type="button"
          className="secondary"
          onClick={addField}
        >
          + Add field
        </button>

        {/* CREATE */}

        <button
          type="submit"
          disabled={loading}
          style={{
            marginLeft:
              '8px',
          }}
        >
          {loading
            ? 'Creating...'
            : 'Create form'}
        </button>

        {/* ERROR */}

        {error && (
          <div className="error">
            {error}
          </div>
        )}

      </form>

    </div>
  );
}

/* =========================================================
   FORM DETAILS
   ========================================================= */

function FormDetails({
  id,
  onBack,
}) {
  const [form, setForm] =
    useState(null);

  const [responses, setResponses] =
    useState([]);

  const [error, setError] =
    useState('');

  const [loading, setLoading] =
    useState(true);

  const [actionLoading, setActionLoading] =
    useState(false);

  async function load() {
    setLoading(true);

    try {
      const formData =
        await api(
          `/forms/${id}`
        );

      const responseData =
        await api(
          `/responses/forms/${id}/responses`
        );

      setForm(formData);

      setResponses(
        Array.isArray(
          responseData
        )
          ? responseData
          : responseData?.items ||
            []
      );

      setError('');

    } catch (error) {
      setError(
        error.message
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, [id]);

  async function toggle() {
    setActionLoading(true);

    try {
      await api(
        `/forms/${id}/toggle-active`,
        {
          method: 'PATCH',
        }
      );

      await load();

    } catch (error) {
      setError(
        error.message
      );
    } finally {
      setActionLoading(false);
    }
  }

  async function remove() {
    const confirmed =
      window.confirm(
        'Are you sure you want to delete this form? This action cannot be undone.'
      );

    if (!confirmed) {
      return;
    }

    setActionLoading(true);

    try {
      await api(
        `/forms/${id}`,
        {
          method: 'DELETE',
        }
      );

      onBack();

    } catch (error) {
      setError(
        error.message
      );
    } finally {
      setActionLoading(false);
    }
  }

  function openPublicForm() {
    const url =
      `${window.location.origin}/?public=${form.id}`;

    window.open(
      url,
      '_blank',
      'noopener,noreferrer'
    );
  }

  if (loading) {
    return (
      <div className="card">

        <p className="muted">
          Loading form details...
        </p>

      </div>
    );
  }

  if (error && !form) {
    return (
      <div className="card">

        <h3>
          Unable to load form
        </h3>

        <div className="error">
          {error}
        </div>

        <button
          className="secondary"
          onClick={onBack}
        >
          ← Back to Forms
        </button>

      </div>
    );
  }

  if (!form) {
    return null;
  }

  return (
    <div className="stack">

      {/* BACK */}

      <button
        className="secondary small"
        onClick={onBack}
      >
        ← Back to Forms
      </button>

      {/* FORM INFORMATION */}

      <div className="card">

        <div className="toolbar">

          <div>

            <h3>
              {form.title}
            </h3>

            <p className="muted">
              {form.description ||
                'No description available'}
            </p>

          </div>

          <div
            style={{
              display: 'flex',
              gap: '8px',
              flexWrap: 'wrap',
            }}
          >

            <button
              onClick={toggle}
              disabled={actionLoading}
            >
              {form.is_active
                ? 'Disable'
                : 'Enable'}
            </button>

            <button
              className="secondary"
              onClick={
                openPublicForm
              }
            >
              Open Public Form
            </button>

            <button
              className="danger"
              onClick={remove}
              disabled={actionLoading}
            >
              Delete
            </button>

          </div>

        </div>

        {/* BADGES */}

        <div className="badges">

          <span>
            ID: {form.id}
          </span>

          <span>
            {form.is_active
              ? 'Active'
              : 'Disabled'}
          </span>

          <span>
            {form.is_published
              ? 'Published'
              : 'Draft'}
          </span>

          <span>
            {form.fields?.length || 0}{' '}
            fields
          </span>

          <span>
            {responses.length}{' '}
            responses
          </span>

        </div>

        {/* ERROR */}

        {error && (
          <div className="error">
            {error}
          </div>
        )}

        {/* FIELDS */}

        <h3
          style={{
            marginTop: '28px',
          }}
        >
          Form Fields
        </h3>

        {form.fields?.length ? (

          form.fields.map(
            (field) => (
              <div
                className="row"
                key={field.id}
              >

                <span>

                  {field.label}

                  <small>
                    {' '}
                    ({field.field_type})
                  </small>

                </span>

                <span>
                  {field.is_required
                    ? 'Required'
                    : 'Optional'}

                  {' · '}

                  ID {field.id}
                </span>

              </div>
            )
          )

        ) : (

          <p className="muted">
            No fields configured.
          </p>

        )}

      </div>

      {/* RESPONSES */}

      <div className="card">

        <h3>
          Responses
        </h3>

        <p className="muted">
          Submitted responses for this form.
        </p>

        <div
          style={{
            marginTop: '12px',
          }}
        >

          {responses.length ? (

            responses.map(
              (response) => (
                <div
                  className="row"
                  key={response.id}
                >

                  <span>

                    <b>
                      Response #
                      {response.id}
                    </b>

                  </span>

                  <span>

                    {response.submitter_name ||
                      'Anonymous'}

                    {' · '}

                    {response.submitted_at
                      ? new Date(
                          response.submitted_at
                        ).toLocaleString()
                      : 'Unknown date'}

                  </span>

                </div>
              )
            )

          ) : (

            <p className="muted">
              No responses yet.
            </p>

          )}

        </div>

      </div>

    </div>
  );
}

/* =========================================================
   APPLICATION START
   ========================================================= */

createRoot(
  document.getElementById('root')
).render(
  <App />
);