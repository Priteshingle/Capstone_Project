import { useEffect, useState } from "react";
import {
  Routes,
  Route,
  Navigate,
  Link,
  useNavigate,
  useLocation
} from "react-router-dom";

import {
  BrainCircuit,
  LayoutDashboard,
  FileText,
  MessageSquare,
  LogOut,
  Upload,
  Trash2,
  Send,
  ShieldCheck,
  UserRound,
  Lock,
  Mail,
  ArrowRight,
  Sparkles,
  Menu,
  X,
  LoaderCircle,
  RefreshCw,
  KeyRound,
  CheckCircle2,
  AlertCircle,
  File,
  Clock,
  Plus
} from "lucide-react";

import { useAuth } from "./AuthContext";
import { authAPI, ragAPI, documentAPI } from "./api";
import ProtectedRoute from "./ProtectedRoute";

function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const user = await login(email, password);

      navigate(user.role === "admin" ? "/admin" : "/dashboard");
    } catch (err) {
      setError(
        err.response?.data?.detail || err.message || "Login failed"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout>
      <div className="auth-card">
        <div className="auth-icon">
          <BrainCircuit size={30} />
        </div>

        <div className="auth-heading">
          <span className="eyebrow">WELCOME BACK</span>
          <h1>Sign in to your workspace</h1>
          <p>Access your company's intelligent knowledge assistant.</p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="field">
            <label>Email address</label>
            <div className="input-wrap">
              <Mail size={18} />
              <input
                type="email"
                placeholder="name@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
          </div>

          <div className="field">
            <label>Password</label>
            <div className="input-wrap">
              <Lock size={18} />
              <input
                type="password"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button className="primary-button full-button" disabled={loading}>
            {loading ? (
              <LoaderCircle className="spin" size={19} />
            ) : (
              <>
                Sign in <ArrowRight size={18} />
              </>
            )}
          </button>
        </form>

        <div className="auth-footer">
          Don't have an account? <Link to="/register">Create account</Link>
        </div>
      </div>
    </AuthLayout>
  );
}

function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await register(email, password);
      navigate("/login", {
        state: { message: "Account created. Please sign in." }
      });
    } catch (err) {
      setError(
        err.response?.data?.detail || "Registration failed"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout>
      <div className="auth-card">
        <div className="auth-icon">
          <UserRound size={28} />
        </div>

        <div className="auth-heading">
          <span className="eyebrow">GET STARTED</span>
          <h1>Create your account</h1>
          <p>Join your company's knowledge workspace.</p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="field">
            <label>Email address</label>
            <div className="input-wrap">
              <Mail size={18} />
              <input
                type="email"
                placeholder="name@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
          </div>

          <div className="field">
            <label>Password</label>
            <div className="input-wrap">
              <Lock size={18} />
              <input
                type="password"
                placeholder="Create a password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button className="primary-button full-button" disabled={loading}>
            {loading ? (
              <LoaderCircle className="spin" size={19} />
            ) : (
              <>
                Create account <ArrowRight size={18} />
              </>
            )}
          </button>
        </form>

        <div className="auth-footer">
          Already registered? <Link to="/login">Sign in</Link>
        </div>
      </div>
    </AuthLayout>
  );
}

function AuthLayout({ children }) {
  return (
    <div className="auth-layout">
      <div className="auth-background">
        <div className="glow glow-one"></div>
        <div className="glow glow-two"></div>
        <div className="auth-brand">
          <div className="brand-mark">
            <BrainCircuit size={25} />
          </div>
          <span>KNOWLEDGE<span className="brand-highlight">AI</span></span>
        </div>

        <div className="auth-presentation">
          <div className="pill">
            <Sparkles size={14} /> YOUR COMPANY KNOWLEDGE HUB
          </div>

          <h2>
            Your knowledge.
            <br />
            <span>One intelligent</span>
            <br />
            workspace.
          </h2>

          <p>
            Discover information across your company's documents
            with an intelligent AI-powered search experience.
          </p>

          <div className="feature-list">
            <div><CheckCircle2 size={17} /> Search company documents</div>
            <div><CheckCircle2 size={17} /> Get answers with citations</div>
            <div><CheckCircle2 size={17} /> Secure role-based access</div>
          </div>
        </div>

        <div className="auth-bottom">
          Intelligent answers from your company knowledge.
        </div>
      </div>

      <div className="auth-form-area">
        {children}
      </div>
    </div>
  );
}

function DashboardLayout({ children, admin = false }) {
  const { user, logout } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();

  const links = admin
    ? [
        { path: "/admin", label: "Overview", icon: LayoutDashboard },
        { path: "/admin/documents", label: "Documents", icon: FileText }
      ]
    : [
        { path: "/dashboard", label: "Ask AI", icon: MessageSquare }
      ];

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="dashboard-layout">
      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
        <div className="sidebar-brand">
          <div className="brand-mark">
            <BrainCircuit size={23} />
          </div>
          <span>KNOWLEDGE<span className="brand-highlight">AI</span></span>
          <button
            className="mobile-close"
            onClick={() => setMobileOpen(false)}
          >
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <nav className="sidebar-nav">
          {links.map((item) => {
            const Icon = item.icon;

            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setMobileOpen(false)}
                className={`nav-link ${
                  location.pathname === item.path ? "active" : ""
                }`}
              >
                <Icon size={19} />
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="sidebar-spacer"></div>

        <div className="sidebar-user">
          <div className="avatar">
            {admin ? <ShieldCheck size={19} /> : <UserRound size={19} />}
          </div>
          <div className="user-info">
            <strong>{admin ? "Administrator" : "Employee"}</strong>
            <span>{user?.role || "user"}</span>
          </div>
          <button className="icon-button" onClick={handleLogout}>
            <LogOut size={18} />
          </button>
        </div>
      </aside>

      {mobileOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <main className="main-area">
        <header className="topbar">
          <button
            className="mobile-menu"
            onClick={() => setMobileOpen(true)}
          >
            <Menu size={22} />
          </button>

          <div className="breadcrumb">
            Workspace <span>/</span> {admin ? "Administration" : "Assistant"}
          </div>

          <div className="topbar-right">
            <span className="status-dot"></span>
            System workspace
          </div>
        </header>

        <div className="page-content">{children}</div>
      </main>
    </div>
  );
}

function EmployeeDashboard() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const suggestions = [
    "What is our company leave policy?",
    "Explain the employee onboarding process.",
    "What are the company security guidelines?"
  ];

  const askQuestion = async (e) => {
    e?.preventDefault();

    if (!question.trim()) return;

    setLoading(true);
    setError("");
    setAnswer(null);

    try {
      const response = await ragAPI.ask(question.trim());
      setAnswer(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to get an answer."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="welcome-row">
        <div>
          <span className="eyebrow">COMPANY KNOWLEDGE ASSISTANT</span>
          <h1>Ask anything about your company.</h1>
          <p>Find answers from your organization's documents.</p>
        </div>
        <div className="welcome-icon">
          <BrainCircuit size={35} />
        </div>
      </div>

      <div className="assistant-container">
        <div className="assistant-intro">
          <div className="assistant-avatar">
            <Sparkles size={23} />
          </div>
          <div>
            <h3>How can I help you today?</h3>
            <p>Ask a question and I'll search your company knowledge base.</p>
          </div>
        </div>

        <form className="question-form" onSubmit={askQuestion}>
          <textarea
            placeholder="Ask a question about your company..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            rows={3}
          />

          <div className="question-actions">
            <span><ShieldCheck size={15} /> Company documents only</span>
            <button
              className="primary-button"
              disabled={loading || !question.trim()}
            >
              {loading ? (
                <LoaderCircle size={18} className="spin" />
              ) : (
                <>
                  Ask question <Send size={16} />
                </>
              )}
            </button>
          </div>
        </form>

        <div className="suggestion-section">
          <span className="suggestion-label">TRY ASKING</span>
          <div className="suggestion-list">
            {suggestions.map((item) => (
              <button
                key={item}
                className="suggestion-chip"
                onClick={() => setQuestion(item)}
              >
                <Sparkles size={14} />
                {item}
              </button>
            ))}
          </div>
        </div>

        {error && <div className="error-message">{error}</div>}

        {loading && (
          <div className="loading-panel">
            <LoaderCircle size={24} className="spin" />
            <span>Searching your company knowledge...</span>
          </div>
        )}

        {answer && (
          <div className="answer-panel">
            <div className="answer-heading">
              <div className="answer-icon">
                <BrainCircuit size={20} />
              </div>
              <div>
                <h3>AI Response</h3>
                <span>Generated from company knowledge</span>
              </div>
            </div>

            <div className="answer-text">
              {answer.answer}
            </div>

            {answer.sources?.length > 0 && (
              <div className="sources-section">
                <h4><FileText size={17} /> Sources</h4>

                <div className="source-list">
                  {answer.sources.map((source, index) => (
                    <div className="source-card" key={index}>
                      <div className="source-number">{index + 1}</div>
                      <div>
                        <strong>
                          {source.source || `Document ${index + 1}`}
                        </strong>
                        <span>
                          {source.page
                            ? `Page ${source.page}`
                            : source.start_time
                              ? `Time: ${source.start_time}`
                              : "Company document"}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="security-note">
        <Lock size={16} />
        Your questions are processed using your organization's shared knowledge base.
      </div>
    </DashboardLayout>
  );
}

function AdminDashboard() {
  const navigate = useNavigate();
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDocuments = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await documentAPI.getAll();
      const data = response.data;

      setDocuments(
        Array.isArray(data) ? data : data.documents || []
      );
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load documents."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  return (
    <DashboardLayout admin>
      <div className="page-heading">
        <div>
          <span className="eyebrow">ADMINISTRATION</span>
          <h1>Admin overview</h1>
          <p>Manage your company's knowledge base.</p>
        </div>

        <button
          className="primary-button"
          onClick={() => navigate("/admin/documents")}
        >
          <Plus size={18} /> Manage documents
        </button>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon purple"><FileText size={22} /></div>
          <span>Total documents</span>
          <strong>{documents.length}</strong>
          <small>Indexed company documents</small>
        </div>

        <div className="stat-card">
          <div className="stat-icon green"><ShieldCheck size={22} /></div>
          <span>Access control</span>
          <strong>Active</strong>
          <small>Role-based access enabled</small>
        </div>

        <div className="stat-card">
          <div className="stat-icon blue"><BrainCircuit size={22} /></div>
          <span>Knowledge system</span>
          <strong>RAG</strong>
          <small>Company knowledge retrieval</small>
        </div>
      </div>

      <div className="section-heading">
        <div>
          <h2>Recent documents</h2>
          <p>Documents available in the company knowledge base.</p>
        </div>

        <button className="text-button" onClick={fetchDocuments}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      <DocumentTable
        documents={documents.slice(0, 5)}
        loading={loading}
        error={error}
        onRefresh={fetchDocuments}
        showActions={false}
      />
    </DashboardLayout>
  );
}

function AdminDocuments() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);

  const fetchDocuments = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await documentAPI.getAll();
      const data = response.data;

      setDocuments(
        Array.isArray(data) ? data : data.documents || []
      );
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load documents."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  const handleUpload = async (e) => {
    e.preventDefault();

    if (!selectedFile) {
      setError("Please select a document first.");
      return;
    }

    setUploading(true);
    setError("");
    setSuccess("");

    try {
      await documentAPI.upload(selectedFile);
      setSuccess("Document uploaded successfully.");
      setSelectedFile(null);
      e.target.reset();
      await fetchDocuments();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Document upload failed."
      );
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (documentId) => {
    if (!window.confirm("Are you sure you want to delete this document?")) {
      return;
    }

    setError("");
    setSuccess("");

    try {
      await documentAPI.delete(documentId);
      setSuccess("Document deleted successfully.");
      await fetchDocuments();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Document deletion failed."
      );
    }
  };

  return (
    <DashboardLayout admin>
      <div className="page-heading">
        <div>
          <span className="eyebrow">KNOWLEDGE MANAGEMENT</span>
          <h1>Documents</h1>
          <p>Upload and manage your company's knowledge sources.</p>
        </div>
      </div>

      <div className="upload-card">
        <div className="upload-heading">
          <div className="upload-icon"><Upload size={22} /></div>
          <div>
            <h3>Upload new document</h3>
            <p>Add a document to your company's shared knowledge base.</p>
          </div>
        </div>

        <form onSubmit={handleUpload}>
          <label className="file-drop">
            <input
              type="file"
              accept=".pdf,.docx,.xlsx"
              onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
            />
            <div className="file-drop-icon"><Upload size={25} /></div>
            <strong>
              {selectedFile ? selectedFile.name : "Choose a document to upload"}
            </strong>
            <span>PDF, DOCX or XLSX</span>
          </label>

          <button
            className="primary-button upload-button"
            disabled={uploading || !selectedFile}
          >
            {uploading ? (
              <LoaderCircle size={18} className="spin" />
            ) : (
              <>
                Upload document <Upload size={17} />
              </>
            )}
          </button>
        </form>
      </div>

      {success && (
        <div className="success-message">
          <CheckCircle2 size={18} /> {success}
        </div>
      )}

      {error && <div className="error-message">{error}</div>}

      <div className="section-heading">
        <div>
          <h2>All documents</h2>
          <p>{documents.length} documents in your knowledge base.</p>
        </div>

        <button className="text-button" onClick={fetchDocuments}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      <DocumentTable
        documents={documents}
        loading={loading}
        error=""
        onDelete={handleDelete}
        showActions
      />
    </DashboardLayout>
  );
}

function DocumentTable({
  documents,
  loading,
  error,
  onDelete,
  showActions
}) {
  if (loading) {
    return (
      <div className="empty-state">
        <LoaderCircle className="spin" size={25} />
        <p>Loading documents...</p>
      </div>
    );
  }

  if (error) {
    return <div className="error-message">{error}</div>;
  }

  if (!documents.length) {
    return (
      <div className="empty-state">
        <File size={30} />
        <h3>No documents found</h3>
        <p>Uploaded company documents will appear here.</p>
      </div>
    );
  }

  return (
    <div className="document-table-wrap">
      <table className="document-table">
        <thead>
          <tr>
            <th>Document</th>
            <th>File type</th>
            <th>Uploaded</th>
            {showActions && <th>Action</th>}
          </tr>
        </thead>

        <tbody>
          {documents.map((doc, index) => {
            const id = doc.document_id || doc._id || doc.id;
            const filename =
              doc.original_filename || doc.filename || doc.name || "Document";

            return (
              <tr key={id || index}>
                <td>
                  <div className="document-name">
                    <div className="document-icon"><FileText size={19} /></div>
                    <span>{filename}</span>
                  </div>
                </td>

                <td>
                  <span className="file-badge">
                    {(doc.file_type || filename.split(".").pop()).toUpperCase()}
                  </span>
                </td>

                <td>
                  <span className="date-cell">
                    <Clock size={14} />
                    {doc.uploaded_at
                      ? new Date(doc.uploaded_at).toLocaleDateString()
                      : "—"}
                  </span>
                </td>

                {showActions && (
                  <td>
                    <button
                      className="delete-button"
                      onClick={() => onDelete(id)}
                      disabled={!id}
                      title="Delete document"
                    >
                      <Trash2 size={17} />
                    </button>
                  </td>
                )}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function ChangePassword() {
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("");
    setError("");

    if (newPassword !== confirmPassword) {
      setError("New passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      await authAPI.changePassword({
        current_password: currentPassword,
        new_password: newPassword
      });

      setMessage("Password changed successfully.");
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to change password."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="password-card">
      <div className="upload-heading">
        <div className="upload-icon"><KeyRound size={22} /></div>
        <div>
          <h3>Change password</h3>
          <p>Update your account password.</p>
        </div>
      </div>

      <form onSubmit={handleSubmit}>
        <div className="field">
          <label>Current password</label>
          <input
            className="plain-input"
            type="password"
            value={currentPassword}
            onChange={(e) => setCurrentPassword(e.target.value)}
            required
          />
        </div>

        <div className="field">
          <label>New password</label>
          <input
            className="plain-input"
            type="password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            required
          />
        </div>

        <div className="field">
          <label>Confirm new password</label>
          <input
            className="plain-input"
            type="password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            required
          />
        </div>

        {message && (
          <div className="success-message">
            <CheckCircle2 size={17} /> {message}
          </div>
        )}

        {error && <div className="error-message">{error}</div>}

        <button className="primary-button" disabled={loading}>
          {loading ? "Updating..." : "Update password"}
        </button>
      </form>
    </div>
  );
}

function AccountPage() {
  return (
    <DashboardLayout>
      <div className="page-heading">
        <div>
          <span className="eyebrow">ACCOUNT SETTINGS</span>
          <h1>Account settings</h1>
          <p>Manage your account security.</p>
        </div>
      </div>

      <ChangePassword />
    </DashboardLayout>
  );
}

function NotFound() {
  return (
    <div className="not-found">
      <h1>404</h1>
      <p>Page not found.</p>
      <Link to="/login" className="primary-button">Go to login</Link>
    </div>
  );
}

export default function App() {
  const { isAuthenticated, isAdmin } = useAuth();

  return (
    <Routes>
      <Route
        path="/"
        element={
          <Navigate
            to={
              isAuthenticated
                ? isAdmin
                  ? "/admin"
                  : "/dashboard"
                : "/login"
            }
            replace
          />
        }
      />

      <Route
        path="/login"
        element={
          isAuthenticated
            ? <Navigate to={isAdmin ? "/admin" : "/dashboard"} replace />
            : <Login />
        }
      />

      <Route
        path="/register"
        element={
          isAuthenticated
            ? <Navigate to={isAdmin ? "/admin" : "/dashboard"} replace />
            : <Register />
        }
      />

      <Route element={<ProtectedRoute />}>
        <Route path="/dashboard" element={<EmployeeDashboard />} />
        <Route path="/account" element={<AccountPage />} />
      </Route>

      <Route element={<ProtectedRoute adminOnly />}>
        <Route path="/admin" element={<AdminDashboard />} />
        <Route path="/admin/documents" element={<AdminDocuments />} />
      </Route>

      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}