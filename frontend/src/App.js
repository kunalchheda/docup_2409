import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  Upload, 
  FileText, 
  Download, 
  Mail, 
  MessageSquare, 
  Building2, 
  DollarSign, 
  History, 
  Plus, 
  CheckCircle, 
  AlertCircle, 
  Loader2, 
  X, 
  Newspaper,
  TrendingUp,
  Send,
  Eye
} from 'lucide-react';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const INDUSTRIES = [
  "Agriculture and Agribusiness",
  "Automotive and Transportation", 
  "Aerospace and Defense",
  "Banking and Financial Services",
  "Biotechnology and Pharmaceuticals",
  "Chemical Industry",
  "Construction and Real Estate",
  "Consumer Goods",
  "Education",
  "Energy and Utilities",
  "Entertainment and Media",
  "Fashion and Apparel",
  "Healthcare and Wellness",
  "Hospitality and Tourism",
  "Industrial Manufacturing",
  "Information Technology and Software",
  "Legal and Professional Services",
  "Luxury Goods and Services",
  "Manufacturing and Industrial Equipment",
  "Media and Telecommunications",
  "Mining and Natural Resources",
  "Nonprofit and Social Enterprises",
  "Retail",
  "Science and Research",
  "Technology and Electronics",
  "Transportation and Logistics",
  "Retail and Consumer Services",
  "Sustainability and Green Energy",
  "Security and Safety",
  "Technology and Innovation"
];

// Modal Components
const Modal = ({ isOpen, onClose, children, size = 'medium', title }) => {
  if (!isOpen) return null;

  const sizeClasses = {
    small: 'w-[30%] h-[25%]',
    medium: 'w-[60%] h-[70%]',
    large: 'w-[70%] h-[70%]'
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div 
        className={`modal-content ${sizeClasses[size]}`}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-header">
          <h3 className="modal-title">{title}</h3>
          <button onClick={onClose} className="modal-close-btn">
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="modal-body">
          {children}
        </div>
      </div>
    </div>
  );
};

const FeedbackModal = ({ isOpen, onClose, currentOutput, sid, selectedEci }) => {
  const [feedback, setFeedback] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmitFeedback = async () => {
    if (!feedback.trim()) return;

    setLoading(true);
    try {
      const response = await axios.post(`${API}/submit_feedback`, {
        sid: sid,
        eci: selectedEci,
        output_id: currentOutput.id,
        feedback_text: feedback.trim()
      });
      
      setFeedback('');
      alert('Feedback submitted successfully!');
      onClose();
    } catch (error) {
      console.error('Error submitting feedback:', error);
      alert('Error submitting feedback. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="large" title="Provide Feedback">
      <div className="feedback-modal-content">
        <div className="overview-display">
          <h4 className="text-lg font-semibold text-primary mb-3">Generated Overview</h4>
          <div className="overview-content">
            {currentOutput?.outputs?.company && (
              <div className="overview-section">
                <h5 className="overview-section-title">
                  <Building2 className="h-4 w-4" />
                  Company Overview
                </h5>
                <div className="overview-text">
                  {currentOutput.outputs.company}
                </div>
              </div>
            )}
            {currentOutput?.outputs?.financial && (
              <div className="overview-section">
                <h5 className="overview-section-title">
                  <DollarSign className="h-4 w-4" />
                  Financial Overview
                </h5>
                <div className="overview-text">
                  {currentOutput.outputs.financial}
                </div>
              </div>
            )}
          </div>
        </div>
        
        <div className="feedback-input-section">
          <h4 className="text-lg font-semibold text-primary mb-3">Your Feedback</h4>
          <textarea
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            placeholder="Please provide your thoughts, suggestions, or corrections regarding the generated overview..."
            className="feedback-textarea"
            rows={6}
          />
          <div className="feedback-actions">
            <button
              onClick={onClose}
              className="btn-secondary"
              disabled={loading}
            >
              Cancel
            </button>
            <button
              onClick={handleSubmitFeedback}
              disabled={loading || !feedback.trim()}
              className="btn-primary"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <MessageSquare className="h-4 w-4" />}
              {loading ? 'Submitting...' : 'Submit Feedback'}
            </button>
          </div>
        </div>
      </div>
    </Modal>
  );
};

const EmailModal = ({ isOpen, onClose, currentOutput, sid, selectedEci }) => {
  const [emailTo, setEmailTo] = useState('');
  const [loading, setLoading] = useState(false);
  const [isValidEmail, setIsValidEmail] = useState(false);

  const validateEmail = (email) => {
    const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return emailRegex.test(email);
  };

  useEffect(() => {
    setIsValidEmail(validateEmail(emailTo));
  }, [emailTo]);

  const handleSendEmail = async () => {
    if (!isValidEmail) return;

    setLoading(true);
    try {
      const response = await axios.post(`${API}/send_email`, {
        sid: sid,
        eci: selectedEci,
        output_id: currentOutput.id,
        recipient_email: emailTo.trim()
      });
      
      alert('Email sent successfully (mock implementation)!');
      setEmailTo('');
      onClose();
    } catch (error) {
      console.error('Error sending email:', error);
      alert('Error sending email. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="small" title="Send via Email">
      <div className="email-modal-content">
        <div className="mb-4">
          <label className="block text-sm font-medium text-secondary mb-2">
            Email Address
          </label>
          <input
            type="email"
            value={emailTo}
            onChange={(e) => setEmailTo(e.target.value)}
            placeholder="Enter recipient email address"
            className={`input-field w-full ${!isValidEmail && emailTo ? 'border-red-300' : ''}`}
          />
          {emailTo && !isValidEmail && (
            <p className="text-red-500 text-xs mt-1">Please enter a valid email address</p>
          )}
        </div>
        
        <div className="email-actions">
          <button
            onClick={onClose}
            className="btn-secondary"
            disabled={loading}
          >
            Cancel
          </button>
          <button
            onClick={handleSendEmail}
            disabled={loading || !isValidEmail || !emailTo.trim()}
            className="btn-primary"
          >
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
            {loading ? 'Sending...' : 'Send Email'}
          </button>
        </div>
      </div>
    </Modal>
  );
};

const DatasourceModal = ({ isOpen, onClose, datasourceType, sid, selectedEci, outputId, title }) => {
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (isOpen && outputId) {
      loadDatasourceContent();
    }
  }, [isOpen, outputId, datasourceType]);

  const loadDatasourceContent = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await axios.get(`${API}/get_datasources/${datasourceType}`, {
        params: {
          sid: sid,
          eci: selectedEci,
          output_id: outputId
        }
      });
      setContent(response.data);
    } catch (error) {
      console.error('Error loading datasource:', error);
      if (error.response?.status === 404) {
        setError('Datasource not available for this output. Please ensure this source was selected during generation.');
      } else {
        setError('Error loading datasource content. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="large" title={title}>
      <div className="datasource-modal-content">
        {loading && (
          <div className="flex items-center justify-center py-8">
            <Loader2 className="h-8 w-8 animate-spin text-interactive" />
            <span className="ml-2 text-secondary">Loading datasource content...</span>
          </div>
        )}
        
        {error && (
          <div className="error-message">
            <AlertCircle className="h-5 w-5 text-red-500" />
            <span>{error}</span>
          </div>
        )}
        
        {content && !loading && (
          <div className="datasource-content" dangerouslySetInnerHTML={{ __html: content }} />
        )}
      </div>
    </Modal>
  );
};

function App() {
  const [sid, setSid] = useState('');
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [existingEcis, setExistingEcis] = useState([]);
  const [selectedEci, setSelectedEci] = useState('');
  const [newEci, setNewEci] = useState('');
  const [clientName, setClientName] = useState('');
  const [industry, setIndustry] = useState('');
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [currentOutput, setCurrentOutput] = useState(null);
  const [outputs, setOutputs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [generationSources, setGenerationSources] = useState(['documents']);
  const [generationTypes, setGenerationTypes] = useState(['company', 'financial']);
  const [showHistory, setShowHistory] = useState(false);

  // Modal states
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showEmailModal, setShowEmailModal] = useState(false);
  const [showNewsModal, setShowNewsModal] = useState(false);
  const [showEarningsModal, setShowEarningsModal] = useState(false);

  // Initialize SID
  const handleSidInit = async () => {
    if (!sid.trim()) return;
    
    setLoading(true);
    try {
      const response = await axios.post(`${API}/sid/init`, { sid: sid.trim() });
      setIsAuthenticated(true);
      setExistingEcis(response.data.existing_ecis);
      
      // If there are existing ECIs and one has a latest output, show it
      const eciWithOutput = response.data.existing_ecis.find(eci => eci.latest_output);
      if (eciWithOutput) {
        setSelectedEci(eciWithOutput.eci);
        setCurrentOutput(eciWithOutput.latest_output);
        await loadEciData(eciWithOutput.eci);
      }
    } catch (error) {
      console.error('Error initializing SID:', error);
      alert('Error initializing SID. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Load ECI data
  const loadEciData = async (eci) => {
    try {
      const [filesResponse, outputsResponse] = await Promise.all([
        axios.get(`${API}/sid/${sid}/eci/${eci}/files`),
        axios.get(`${API}/sid/${sid}/eci/${eci}/outputs`)
      ]);
      
      setUploadedFiles(filesResponse.data.files);
      setOutputs(outputsResponse.data.outputs);
      
      // Load latest output if available
      if (outputsResponse.data.outputs.length > 0) {
        const latestOutput = outputsResponse.data.outputs[outputsResponse.data.outputs.length - 1];
        const outputDetail = await axios.get(`${API}/sid/${sid}/eci/${eci}/outputs/${latestOutput.id}`);
        setCurrentOutput(outputDetail.data);
      }
    } catch (error) {
      console.error('Error loading ECI data:', error);
    }
  };

  // Handle ECI selection
  const handleEciSelect = async (eci) => {
    setSelectedEci(eci);
    setCurrentOutput(null);
    await loadEciData(eci);
  };

  // Create new ECI
  const handleCreateEci = async () => {
    if (!newEci || !clientName || !industry) {
      alert('Please fill in all fields for the new ECI');
      return;
    }

    setLoading(true);
    try {
      await axios.post(`${API}/sid/${sid}/eci`, {
        eci: newEci,
        client_name: clientName,
        industry: industry
      });
      
      setSelectedEci(newEci);
      setExistingEcis([...existingEcis, { eci: newEci, client_name: clientName, industry }]);
      setNewEci('');
      setClientName('');
      setIndustry('');
      setCurrentOutput(null);
      setUploadedFiles([]);
      setOutputs([]);
    } catch (error) {
      console.error('Error creating ECI:', error);
      alert('Error creating ECI. Please check if ECI already exists.');
    } finally {
      setLoading(false);
    }
  };

  // Handle file upload
  const handleFileUpload = async () => {
    if (!selectedFiles.length || !selectedEci) return;

    setLoading(true);
    try {
      const formData = new FormData();
      selectedFiles.forEach((file) => {
        formData.append('files', file);
      });

      const response = await axios.post(`${API}/sid/${sid}/eci/${selectedEci}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      setUploadedFiles([...uploadedFiles, ...response.data.uploaded_files]);
      setSelectedFiles([]);
      
      // Reset file input
      const fileInput = document.getElementById('file-input');
      if (fileInput) fileInput.value = '';
    } catch (error) {
      console.error('Error uploading files:', error);
      alert('Error uploading files. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Generate summary
  const handleGenerateSummary = async () => {
    if (!selectedEci || !uploadedFiles.length) {
      alert('Please select an ECI and upload files first');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/sid/${sid}/eci/${selectedEci}/generate`, {
        sources: generationSources,
        types: generationTypes
      });

      setCurrentOutput(response.data);
      await loadEciData(selectedEci);
    } catch (error) {
      console.error('Error generating summary:', error);
      alert('Error generating summary. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Load historical output
  const loadHistoricalOutput = async (outputId) => {
    try {
      const response = await axios.get(`${API}/sid/${sid}/eci/${selectedEci}/outputs/${outputId}`);
      setCurrentOutput(response.data);
    } catch (error) {
      console.error('Error loading output:', error);
      alert('Error loading selected output.');
    }
  };

  // Get current client info
  const getCurrentClient = () => {
    return existingEcis.find(eci => eci.eci === selectedEci);
  };

  // Check if datasource buttons should be shown
  const shouldShowDatasourceButtons = () => {
    return currentOutput && currentOutput.sources && (
      currentOutput.sources.includes('news') || 
      currentOutput.sources.includes('earnings_calls')
    );
  };

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 flex items-center justify-center p-4">
        <div className="glassmorphic-card w-full max-w-md p-8 text-center">
          <h1 className="text-2xl font-bold text-primary mb-6">CRAIG Doc-Uploader POC</h1>
          <div className="space-y-4">
            <input
              type="text"
              placeholder="Enter your SID"
              value={sid}
              onChange={(e) => setSid(e.target.value)}
              className="input-field w-full"
              onKeyPress={(e) => e.key === 'Enter' && handleSidInit()}
            />
            <button
              onClick={handleSidInit}
              disabled={loading || !sid.trim()}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Building2 className="h-4 w-4" />}
              {loading ? 'Initializing...' : 'Initialize SID'}
            </button>
          </div>
        </div>
      </div>
    );
  }

  const currentClient = getCurrentClient();

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <div className="glassmorphic-card mx-4 mt-4 p-4">
        <div className="flex justify-between items-center">
          <h1 className="text-2xl font-bold text-primary">CRAIG Doc-Uploader POC</h1>
          <div className="text-sm text-secondary">
            SID: <span className="font-semibold text-primary">{sid}</span>
          </div>
        </div>
      </div>

      <div className="flex gap-4 p-4 h-[calc(100vh-120px)]">
        {/* Left Sidebar */}
        <div className="w-80 space-y-4">
          {/* ECI Selection */}
          <div className="glassmorphic-card p-4">
            <h2 className="text-lg font-semibold text-primary mb-4">Client Management</h2>
            
            {existingEcis.length > 0 && (
              <div className="mb-4">
                <label className="block text-sm font-medium text-secondary mb-2">Existing ECIs</label>
                <select
                  value={selectedEci}
                  onChange={(e) => handleEciSelect(e.target.value)}
                  className="input-field w-full"
                >
                  <option value="">Select an ECI</option>
                  {existingEcis.map((eci) => (
                    <option key={eci.eci} value={eci.eci}>
                      {eci.eci} - {eci.client_name}
                    </option>
                  ))}
                </select>
              </div>
            )}

            <div className="space-y-3">
              <input
                type="text"
                placeholder="New ECI (10 digits)"
                value={newEci}
                onChange={(e) => setNewEci(e.target.value)}
                className="input-field w-full"
                maxLength={10}
              />
              <input
                type="text"
                placeholder="Client Name"
                value={clientName}
                onChange={(e) => setClientName(e.target.value)}
                className="input-field w-full"
              />
              <select
                value={industry}
                onChange={(e) => setIndustry(e.target.value)}
                className="input-field w-full"
              >
                <option value="">Select Industry</option>
                {INDUSTRIES.map((ind) => (
                  <option key={ind} value={ind}>{ind}</option>
                ))}
              </select>
              <button
                onClick={handleCreateEci}
                disabled={loading || !newEci || !clientName || !industry}
                className="btn-primary w-full flex items-center justify-center gap-2"
              >
                <Plus className="h-4 w-4" />
                Create ECI
              </button>
            </div>
          </div>

          {/* Uploaded Files */}
          {selectedEci && (
            <div className="glassmorphic-card p-4">
              <h3 className="text-lg font-semibold text-primary mb-4">Uploaded Files</h3>
              <div className="space-y-2 max-h-48 overflow-y-auto">
                {uploadedFiles.length === 0 ? (
                  <p className="text-sm text-secondary">No files uploaded yet</p>
                ) : (
                  uploadedFiles.map((file) => (
                    <div key={file.id} className="flex items-center gap-2 p-2 bg-white/20 rounded-lg">
                      <FileText className="h-4 w-4 text-interactive" />
                      <span className="text-sm text-primary truncate" title={file.original_name}>
                        {file.original_name}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {/* History */}
          {selectedEci && outputs.length > 0 && (
            <div className="glassmorphic-card p-4">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-primary">Output History</h3>
                <button
                  onClick={() => setShowHistory(!showHistory)}
                  className="text-interactive hover:text-interactive/80"
                >
                  <History className="h-4 w-4" />
                </button>
              </div>
              {showHistory && (
                <div className="space-y-2 max-h-40 overflow-y-auto">
                  {outputs.map((output) => (
                    <div
                      key={output.id}
                      className="p-2 bg-white/20 rounded-lg cursor-pointer hover:bg-white/30 transition-colors history-item"
                      onClick={() => loadHistoricalOutput(output.id)}
                    >
                      <div className="text-sm text-primary font-medium">
                        {new Date(output.timestamp).toLocaleDateString()}
                      </div>
                      <div className="text-xs text-secondary">
                        {output.types.join(', ')} overview
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Main Content */}
        <div className="flex-1 space-y-4">
          {selectedEci && currentClient && (
            <>
              {/* Client Header */}
              <div className="glassmorphic-card p-4 client-header">
                <div className="flex justify-between items-start">
                  <div>
                    <h1 className="text-2xl font-bold text-primary">
                      {currentClient.client_name}
                    </h1>
                    <p className="text-sm text-secondary">ECI: {selectedEci}</p>
                  </div>
                  <div className="text-right">
                    <h3 className="text-lg font-medium text-primary">{currentClient.industry}</h3>
                  </div>
                </div>
              </div>

              {/* Generated Summaries */}
              {currentOutput && (
                <div className="glassmorphic-card p-6">
                  <div className="grid md:grid-cols-2 gap-6">
                    {/* Company Overview */}
                    {currentOutput.outputs?.company && (
                      <div className="space-y-4">
                        <div className="flex items-center gap-2">
                          <Building2 className="h-5 w-5 text-interactive" />
                          <h2 className="text-xl font-semibold text-primary">Company Overview</h2>
                        </div>
                        <div className="summary-section p-4 rounded-lg">
                          <div className="whitespace-pre-wrap text-sm text-secondary max-h-96 overflow-y-auto">
                            {currentOutput.outputs.company}
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Financial Overview */}
                    {currentOutput.outputs?.financial && (
                      <div className="space-y-4">
                        <div className="flex items-center gap-2">
                          <DollarSign className="h-5 w-5 text-interactive" />
                          <h2 className="text-xl font-semibold text-primary">Financial Overview</h2>
                        </div>
                        <div className="summary-section p-4 rounded-lg">
                          <div className="whitespace-pre-wrap text-sm text-secondary max-h-96 overflow-y-auto">
                            {currentOutput.outputs.financial}
                          </div>
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Datasource Buttons */}
                  {shouldShowDatasourceButtons() && (
                    <div className="mt-6 pt-6 border-t border-divider">
                      <h3 className="text-lg font-semibold text-primary mb-4">Additional Sources</h3>
                      <div className="flex gap-4">
                        {currentOutput.sources.includes('news') && (
                          <button
                            onClick={() => setShowNewsModal(true)}
                            className="btn-secondary flex items-center gap-2"
                          >
                            <Newspaper className="h-4 w-4" />
                            Show News Datasources
                          </button>
                        )}
                        {currentOutput.sources.includes('earnings_calls') && (
                          <button
                            onClick={() => setShowEarningsModal(true)}
                            className="btn-secondary flex items-center gap-2"
                          >
                            <TrendingUp className="h-4 w-4" />
                            Show Earnings Call Transcripts
                          </button>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Action Buttons */}
                  <div className="mt-6 pt-6 border-t border-divider">
                    <div className="flex gap-4">
                      <button
                        onClick={() => setShowFeedbackModal(true)}
                        className="btn-primary flex items-center gap-2"
                      >
                        <MessageSquare className="h-4 w-4" />
                        Provide Feedback
                      </button>
                      <button
                        onClick={() => setShowEmailModal(true)}
                        className="btn-secondary flex items-center gap-2"
                      >
                        <Mail className="h-4 w-4" />
                        Send via Email
                      </button>
                    </div>
                  </div>
                </div>
              )}

              {/* File Upload Section */}
              <div className="glassmorphic-card p-6">
                <h2 className="text-xl font-semibold text-primary mb-4">Document Upload</h2>
                
                <div className="space-y-4">
                  <div>
                    <input
                      id="file-input"
                      type="file"
                      multiple
                      accept=".pdf,.txt,.docx,.pptx,.msg,.html,.xlsx,.csv"
                      onChange={(e) => setSelectedFiles(Array.from(e.target.files))}
                      className="hidden"
                    />
                    <label
                      htmlFor="file-input"
                      className="flex items-center justify-center gap-2 p-6 border-2 border-dashed border-interactive/30 rounded-lg cursor-pointer hover:border-interactive/50 transition-colors bg-white/10 file-upload-area"
                    >
                      <Upload className="h-6 w-6 text-interactive" />
                      <span className="text-primary">
                        Click to select files or drag and drop
                      </span>
                    </label>
                  </div>

                  {selectedFiles.length > 0 && (
                    <div className="space-y-2">
                      <h4 className="font-medium text-primary">Selected Files:</h4>
                      {selectedFiles.map((file, index) => (
                        <div key={index} className="flex items-center gap-2 p-2 bg-white/20 rounded-lg">
                          <FileText className="h-4 w-4 text-interactive" />
                          <span className="text-sm text-primary">{file.name}</span>
                        </div>
                      ))}
                      <button
                        onClick={handleFileUpload}
                        disabled={loading}
                        className="btn-primary flex items-center gap-2"
                      >
                        {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
                        {loading ? 'Uploading...' : 'Upload Files'}
                      </button>
                    </div>
                  )}
                </div>

                {/* Generation Options */}
                {uploadedFiles.length > 0 && (
                  <div className="mt-6 pt-6 border-t border-divider">
                    <h3 className="text-lg font-semibold text-primary mb-4">Generate Summary</h3>
                    
                    <div className="grid md:grid-cols-2 gap-4 mb-4">
                      <div>
                        <h4 className="font-medium text-primary mb-2">Sources</h4>
                        <div className="space-y-2">
                          <label className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              checked={generationSources.includes('documents')}
                              onChange={(e) => {
                                if (e.target.checked) {
                                  setGenerationSources([...generationSources, 'documents']);
                                } else {
                                  setGenerationSources(generationSources.filter(s => s !== 'documents'));
                                }
                              }}
                              className="checkbox"
                            />
                            <span className="text-sm text-primary">From Uploaded Documents</span>
                          </label>
                          <label className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              checked={generationSources.includes('news')}
                              onChange={(e) => {
                                if (e.target.checked) {
                                  setGenerationSources([...generationSources, 'news']);
                                } else {
                                  setGenerationSources(generationSources.filter(s => s !== 'news'));
                                }
                              }}
                              className="checkbox"
                            />
                            <span className="text-sm text-primary">Include News</span>
                          </label>
                          <label className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              checked={generationSources.includes('earnings_calls')}
                              onChange={(e) => {
                                if (e.target.checked) {
                                  setGenerationSources([...generationSources, 'earnings_calls']);
                                } else {
                                  setGenerationSources(generationSources.filter(s => s !== 'earnings_calls'));
                                }
                              }}
                              className="checkbox"
                            />
                            <span className="text-sm text-primary">Include Earnings Call Transcripts</span>
                          </label>
                        </div>
                      </div>

                      <div>
                        <h4 className="font-medium text-primary mb-2">Output Types</h4>
                        <div className="space-y-2">
                          <label className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              checked={generationTypes.includes('company')}
                              onChange={(e) => {
                                if (e.target.checked) {
                                  setGenerationTypes([...generationTypes, 'company']);
                                } else {
                                  setGenerationTypes(generationTypes.filter(t => t !== 'company'));
                                }
                              }}
                              className="checkbox"
                            />
                            <span className="text-sm text-primary">Company Overview</span>
                          </label>
                          <label className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              checked={generationTypes.includes('financial')}
                              onChange={(e) => {
                                if (e.target.checked) {
                                  setGenerationTypes([...generationTypes, 'financial']);
                                } else {
                                  setGenerationTypes(generationTypes.filter(t => t !== 'financial'));
                                }
                              }}
                              className="checkbox"
                            />
                            <span className="text-sm text-primary">Financial Overview</span>
                          </label>
                        </div>
                      </div>
                    </div>

                    <button
                      onClick={handleGenerateSummary}
                      disabled={loading || !generationTypes.length || !generationSources.length}
                      className="btn-primary flex items-center gap-2"
                    >
                      {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileText className="h-4 w-4" />}
                      {loading ? 'Generating...' : 'Generate Summary'}
                    </button>
                  </div>
                )}
              </div>
            </>
          )}

          {!selectedEci && (
            <div className="glassmorphic-card p-8 text-center">
              <Building2 className="h-16 w-16 text-interactive mx-auto mb-4" />
              <h2 className="text-xl font-semibold text-primary mb-2">Welcome to CRAIG Doc-Uploader</h2>
              <p className="text-secondary">Please select an existing ECI or create a new one to get started.</p>
            </div>
          )}
        </div>
      </div>

      {/* Modals */}
      <FeedbackModal
        isOpen={showFeedbackModal}
        onClose={() => setShowFeedbackModal(false)}
        currentOutput={currentOutput}
        sid={sid}
        selectedEci={selectedEci}
      />

      <EmailModal
        isOpen={showEmailModal}
        onClose={() => setShowEmailModal(false)}
        currentOutput={currentOutput}
        sid={sid}
        selectedEci={selectedEci}
      />

      <DatasourceModal
        isOpen={showNewsModal}
        onClose={() => setShowNewsModal(false)}
        datasourceType="news"
        sid={sid}
        selectedEci={selectedEci}
        outputId={currentOutput?.id}
        title="News Datasources"
      />

      <DatasourceModal
        isOpen={showEarningsModal}
        onClose={() => setShowEarningsModal(false)}
        datasourceType="earnings"
        sid={sid}
        selectedEci={selectedEci}
        outputId={currentOutput?.id}
        title="Earnings Call Transcripts"
      />
    </div>
  );
}

export default App;