import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { 
  Upload, FileText, Image as ImageIcon, Table, 
  Zap, Shield, Globe, Award, 
  Home, DollarSign, CheckCircle, AlertCircle, Download
} from 'lucide-react'
import './App.css'

// Dynamic API URL detection
// Priority: 
// 1. Environmental variable (if set in Vite)
// 2. Production URL (Cloud Run)
// 3. Localhost fallback
const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://statrixo-backend-nxqpgatvka-uc.a.run.app';

function App() {
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const fileInputRef = useRef(null)
  const [backendStatus, setBackendStatus] = useState('checking')

  useEffect(() => {
    const checkBackend = async () => {
      try {
        await axios.get(`${API_BASE_URL}/health`, { timeout: 5000 })
        setBackendStatus('online')
      } catch (err) {
        console.warn('Backend connection attempt failed:', err.message)
        setBackendStatus('offline')
      }
    }
    checkBackend()
  }, [])

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setResult(null)
      setError(null)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0])
      setResult(null)
      setError(null)
    }
  }

  const handleUpload = async () => {
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)

    setLoading(true)
    setError(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      setResult(response.data)
    } catch (err) {
      console.error('Upload Error:', err)
      const msg = err.response?.data?.message || err.response?.data?.error || 'Failed to process file. Check if backend is live.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  const triggerFileInput = () => {
    fileInputRef.current.click()
  }

  const downloadJSON = () => {
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(result, null, 2));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", dataStr);
    downloadAnchorNode.setAttribute("download", "statement_data.json");
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  }

  return (
    <div className="app-container">
      <header className="header">
        <div className="logo">
          <div className="logo-icon"><FileText color="white" size={20} /></div>
          <span>Statrixo</span>
        </div>
        <nav className="nav-links">
          <a href="#" className="active"><Home size={16} /> Home</a>
          <a href="#"><DollarSign size={16} /> Pricing</a>
        </nav>
        <button className="btn-primary">Get Started</button>
      </header>

      <main className="main-content">
        {!result ? (
          <>
            <div className="hero-text">
              <div className="badge">
                <Globe size={14} /> AI-Powered • Unlimited Pages • Background Processing
              </div>
              <h1>
                Bank Statement to <br />
                <span className="gradient-text">Structured Data</span>
              </h1>
              <p className="subtitle">
                Upload any size file • Complete file processing • 100% accurate results
              </p>
            </div>

            <div className="upload-container">
              <div 
                className={`upload-box ${file ? 'has-file' : ''}`}
                onDragOver={(e) => e.preventDefault()}
                onDrop={handleDrop}
              >
                <div className="upload-icon-wrapper">
                  <Upload size={32} color="#6366f1" />
                </div>
                <h3>{file ? file.name : 'Drop file here'}</h3>
                
                {!file && (
                  <button className="btn-upload" onClick={triggerFileInput}>
                    <Upload size={16} /> Select File
                  </button>
                )}

                {file && (
                  <div className="file-actions">
                    <button className="btn-upload" onClick={handleUpload} disabled={loading}>
                      {loading ? 'Processing...' : 'Convert Now'}
                    </button>
                    <button className="btn-secondary" onClick={() => setFile(null)}>Change</button>
                  </div>
                )}

                <input 
                  type="file" 
                  ref={fileInputRef} 
                  onChange={handleFileChange} 
                  accept=".pdf" 
                  style={{ display: 'none' }} 
                />

                <div className="supported-formats">
                  <span className="format-badge"><FileText size={12} /> PDF Only</span>
                </div>
                <p className="upload-info">
                  Up to 100MB • Unlimited pages • Password protected files supported
                </p>
                {error && <div className="error-message"><AlertCircle size={16}/> {error}</div>}
              </div>
            </div>

            <div className="stats-row">
              <div className="stat-card">
                <h3>15000+</h3>
                <p>Users</p>
              </div>
              <div className="stat-card">
                <h3>750000+</h3>
                <p>Files</p>
              </div>
              <div className="stat-card">
                <h3 className="text-purple">99.9%</h3>
                <p>Accuracy</p>
              </div>
              <div className="stat-card">
                <h3 className="text-orange">24/7</h3>
                <p>Support</p>
              </div>
            </div>
          </>
        ) : (
          <div className="results-container">
            <div className="results-header">
              <h2><CheckCircle size={24} color="#22c55e" /> Conversion Complete</h2>
              <div className="header-actions">
                <button className="btn-secondary" onClick={downloadJSON}><Download size={16}/> Download JSON</button>
                <button className="btn-primary" onClick={() => setResult(null)}>Convert Another</button>
              </div>
            </div>

            <div className="metadata-summary">
              <div className="meta-item">
                <span className="label">Currency</span>
                <span className="value">{result.metadata?.currency || 'N/A'}</span>
              </div>
              <div className="meta-item">
                <span className="label">Transactions</span>
                <span className="value">{result.transactions?.length || 0}</span>
              </div>
              <div className="meta-item">
                <span className="label">OCR Used</span>
                <span className="value">{result.metadata?.ocr_used ? 'Yes' : 'No'}</span>
              </div>
            </div>

            <div className="transactions-table-wrapper">
              <table className="transactions-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Description</th>
                    <th>Amount</th>
                    <th>Balance</th>
                    <th>Category</th>
                  </tr>
                </thead>
                <tbody>
                  {result.transactions && result.transactions.map((tx, i) => (
                    <tr key={i}>
                      <td>{tx.date}</td>
                      <td className="desc-cell">{tx.description}</td>
                      <td className={tx.amount < 0 ? 'amount-debit' : 'amount-credit'}>
                        {tx.amount?.toFixed(2)}
                      </td>
                      <td>{tx.balance?.toFixed(2) || '-'}</td>
                      <td><span className="cat-badge">{tx.category || 'Uncategorized'}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {!result && (
          <div className="features-grid">
            <div className="feature-card">
              <div className="feature-icon bg-orange"><Zap size={24} color="white" /></div>
              <h4>Lightning Fast</h4>
              <p>Process files in seconds with our advanced AI</p>
            </div>
            <div className="feature-card">
              <div className="feature-icon bg-green"><Shield size={24} color="white" /></div>
              <h4>100% Secure</h4>
              <p>Bank-level encryption for your data</p>
            </div>
            <div className="feature-card">
              <div className="feature-icon bg-blue"><Globe size={24} color="white" /></div>
              <h4>Multi-Currency</h4>
              <p>Support for 100+ currencies worldwide</p>
            </div>
            <div className="feature-card">
              <div className="feature-icon bg-purple"><Award size={24} color="white" /></div>
              <h4>99.9% Accurate</h4>
              <p>Industry-leading extraction accuracy</p>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
