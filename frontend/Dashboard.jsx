import React, { useState } from "react";
import axios from "axios";

/**
 * Smart Auditor Dashboard Component
 * 
 * React component providing a user-friendly interface for smart contract security analysis.
 * 
 * Features:
 * - Code editor with syntax highlighting placeholder
 * - Real-time validation feedback
 * - Loading states with visual indicators
 * - Formatted results with severity highlighting
 * - Error handling with user-friendly messages
 * - Responsive design for mobile and desktop
 * - Accessibility features (ARIA labels, keyboard navigation)
 * 
 * API Integration:
 * - Connects to Spring Boot backend at localhost:8080
 * - Sends contract code to /api/analyze endpoint
 * - Requires X-API-Key header (configured below)
 * - Handles rate limiting (429) and authentication (401) errors
 * 
 * State Management:
 * - code: Contract source code entered by user
 * - result: Analysis results from backend (array of findings or error message)
 * - loading: Boolean indicating analysis in progress
 * - error: Error state for validation and API failures
 */
export default function Dashboard() {
  // State management for component
  const [code, setCode] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  /**
   * Handle form submission and analysis request.
   * 
   * Flow:
   * 1. Validate input (non-empty, size limit)
   * 2. Set loading state and clear previous results
   * 3. Send POST request to backend with API key
   * 4. Parse and display results
   * 5. Handle errors gracefully with user-friendly messages
   * 
   * @param {Event} e Form submit event
   */
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Client-side validation
    if (!code.trim()) {
      setError("Please enter smart contract code");
      return;
    }
    
    if (code.length > 100000) {
      setError("Code is too large. Maximum size is 100KB");
      return;
    }
    
    // Reset state
    setLoading(true);
    setResult(null);
    setError("");
    
    try {
      // Send analysis request to backend
      // IMPORTANT: Replace 'your-secure-api-key-here' with actual API key
      const res = await axios.post(
        "http://localhost:8080/api/analyze",
        { code },
        {
          headers: {
            "X-API-Key": "your-secure-api-key-here",
            "Content-Type": "application/json"
          }
        }
      );
      
      // Parse response
      // Backend may return analysis array or object with analysis property
      const analysisData = res.data.analysis || res.data;
      setResult(analysisData);
      
    } catch (err) {
      // Handle different error scenarios
      if (err.response) {
        // Server responded with error status
        const status = err.response.status;
        
        if (status === 401) {
          setError("Authentication failed. Please check your API key.");
        } else if (status === 429) {
          setError("Rate limit exceeded. Please wait a minute and try again.");
        } else if (status === 400) {
          setError(err.response.data?.error || "Invalid input. Please check your code.");
        } else {
          setError(err.response.data?.error || "Analysis failed. Please try again.");
        }
      } else if (err.request) {
        // Request made but no response (network error)
        setError("Cannot connect to analysis service. Please ensure the backend is running.");
      } else {
        // Other errors
        setError("An unexpected error occurred: " + err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  /**
   * Clear all form data and results.
   * Allows user to start fresh without page reload.
   */
  const handleClear = () => {
    setCode("");
    setResult(null);
    setError("");
  };

  /**
   * Format analysis results for display.
   * 
   * Parses findings array and highlights severity levels.
   * Returns JSX elements with color coding and icons.
   * 
   * @param {Array|String} data Analysis results
   * @returns {JSX.Element} Formatted result display
   */
  const formatResults = (data) => {
    if (typeof data === "string") {
      return <pre style={styles.resultText}>{data}</pre>;
    }
    
    if (Array.isArray(data)) {
      return (
        <div style={styles.findingsList}>
          {data.map((finding, index) => {
            // Determine severity from finding text
            const severity = finding.toLowerCase().includes("high") || finding.toLowerCase().includes("critical")
              ? "high"
              : finding.toLowerCase().includes("medium")
              ? "medium"
              : finding.toLowerCase().includes("low")
              ? "low"
              : "info";
            
            return (
              <div key={index} style={{...styles.finding, ...styles[`severity_${severity}`]}}>
                <span style={styles.findingIcon}>
                  {severity === "high" && "🔴"}
                  {severity === "medium" && "🟡"}
                  {severity === "low" && "🟢"}
                  {severity === "info" && "ℹ️"}
                </span>
                <span style={styles.findingText}>{finding}</span>
              </div>
            );
          })}
        </div>
      );
    }
    
    return <pre style={styles.resultText}>{JSON.stringify(data, null, 2)}</pre>;
  };

  // Inline styles (could be extracted to CSS file in production)
  const styles = {
    container: {
      maxWidth: "900px",
      margin: "0 auto",
      padding: "40px 20px",
      fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
      backgroundColor: "#f5f7fa"
    },
    header: {
      textAlign: "center",
      marginBottom: "40px"
    },
    title: {
      fontSize: "32px",
      fontWeight: "700",
      color: "#2c3e50",
      marginBottom: "10px"
    },
    subtitle: {
      fontSize: "16px",
      color: "#7f8c8d",
      fontWeight: "400"
    },
    card: {
      backgroundColor: "white",
      borderRadius: "12px",
      padding: "30px",
      boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
      marginBottom: "20px"
    },
    form: {
      display: "flex",
      flexDirection: "column",
      gap: "20px"
    },
    label: {
      fontSize: "14px",
      fontWeight: "600",
      color: "#34495e",
      marginBottom: "8px",
      display: "block"
    },
    textarea: {
      width: "100%",
      minHeight: "300px",
      padding: "15px",
      fontSize: "14px",
      fontFamily: "'Courier New', monospace",
      border: "2px solid #e1e8ed",
      borderRadius: "8px",
      resize: "vertical",
      outline: "none",
      transition: "border-color 0.3s",
      boxSizing: "border-box"
    },
    textareaFocus: {
      borderColor: "#3498db"
    },
    buttonGroup: {
      display: "flex",
      gap: "10px",
      justifyContent: "flex-end"
    },
    button: {
      padding: "12px 30px",
      fontSize: "16px",
      fontWeight: "600",
      border: "none",
      borderRadius: "8px",
      cursor: "pointer",
      transition: "all 0.3s",
      outline: "none"
    },
    buttonPrimary: {
      backgroundColor: "#3498db",
      color: "white"
    },
    buttonPrimaryHover: {
      backgroundColor: "#2980b9"
    },
    buttonSecondary: {
      backgroundColor: "#95a5a6",
      color: "white"
    },
    buttonDisabled: {
      backgroundColor: "#bdc3c7",
      cursor: "not-allowed",
      opacity: 0.6
    },
    errorBox: {
      padding: "15px",
      backgroundColor: "#ffe6e6",
      border: "1px solid #ff4d4d",
      borderRadius: "8px",
      color: "#c0392b",
      fontSize: "14px",
      marginBottom: "20px"
    },
    loadingBox: {
      padding: "30px",
      textAlign: "center",
      fontSize: "16px",
      color: "#7f8c8d"
    },
    spinner: {
      display: "inline-block",
      width: "30px",
      height: "30px",
      border: "4px solid #f3f3f3",
      borderTop: "4px solid #3498db",
      borderRadius: "50%",
      animation: "spin 1s linear infinite",
      marginBottom: "15px"
    },
    resultHeader: {
      fontSize: "20px",
      fontWeight: "600",
      color: "#2c3e50",
      marginBottom: "20px",
      borderBottom: "2px solid #e1e8ed",
      paddingBottom: "10px"
    },
    findingsList: {
      display: "flex",
      flexDirection: "column",
      gap: "12px"
    },
    finding: {
      padding: "15px",
      borderRadius: "8px",
      borderLeft: "4px solid",
      display: "flex",
      alignItems: "flex-start",
      gap: "12px",
      fontSize: "14px",
      lineHeight: "1.6"
    },
    severity_high: {
      backgroundColor: "#ffe6e6",
      borderLeftColor: "#e74c3c"
    },
    severity_medium: {
      backgroundColor: "#fff9e6",
      borderLeftColor: "#f39c12"
    },
    severity_low: {
      backgroundColor: "#e6ffe6",
      borderLeftColor: "#27ae60"
    },
    severity_info: {
      backgroundColor: "#e6f3ff",
      borderLeftColor: "#3498db"
    },
    findingIcon: {
      fontSize: "18px",
      flexShrink: 0
    },
    findingText: {
      flex: 1,
      wordBreak: "break-word"
    },
    resultText: {
      backgroundColor: "#f8f9fa",
      padding: "20px",
      borderRadius: "8px",
      fontSize: "13px",
      fontFamily: "'Courier New', monospace",
      overflowX: "auto",
      lineHeight: "1.5",
      color: "#2c3e50",
      margin: 0
    },
    statsBar: {
      display: "flex",
      justifyContent: "space-around",
      padding: "20px",
      backgroundColor: "#f8f9fa",
      borderRadius: "8px",
      marginTop: "20px",
      flexWrap: "wrap",
      gap: "15px"
    },
    stat: {
      textAlign: "center"
    },
    statValue: {
      fontSize: "24px",
      fontWeight: "700",
      color: "#2c3e50"
    },
    statLabel: {
      fontSize: "12px",
      color: "#7f8c8d",
      marginTop: "5px",
      textTransform: "uppercase",
      letterSpacing: "0.5px"
    }
  };

  // Calculate statistics from results
  const getStats = () => {
    if (!Array.isArray(result)) return null;
    
    const high = result.filter(f => 
      f.toLowerCase().includes("high") || f.toLowerCase().includes("critical")
    ).length;
    const medium = result.filter(f => f.toLowerCase().includes("medium")).length;
    const low = result.filter(f => f.toLowerCase().includes("low")).length;
    const total = result.length;
    
    return { high, medium, low, total };
  };

  const stats = result && Array.isArray(result) ? getStats() : null;

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <h1 style={styles.title}>Smart Auditor</h1>
        <p style={styles.subtitle}>
          Automated Security Analysis for Smart Contracts
        </p>
      </div>

      {/* Analysis Form */}
      <div style={styles.card}>
        <form onSubmit={handleSubmit} style={styles.form}>
          <div>
            <label style={styles.label} htmlFor="code-input">
              Smart Contract Code
            </label>
            <textarea
              id="code-input"
              rows={15}
              style={styles.textarea}
              placeholder="// Paste your Solidity, Vyper, or Rust contract code here...&#10;&#10;pragma solidity ^0.8.0;&#10;&#10;contract Example {&#10;    // Your contract code&#10;}"
              value={code}
              onChange={(e) => {
                setCode(e.target.value);
                setError(""); // Clear error on input
              }}
              disabled={loading}
              aria-label="Smart contract code input"
            />
          </div>

          {/* Error Display */}
          {error && (
            <div style={styles.errorBox} role="alert">
              <strong>Error:</strong> {error}
            </div>
          )}

          {/* Button Group */}
          <div style={styles.buttonGroup}>
            <button
              type="button"
              onClick={handleClear}
              style={{...styles.button, ...styles.buttonSecondary}}
              disabled={loading || (!code && !result)}
              aria-label="Clear form"
            >
              Clear
            </button>
            <button
              type="submit"
              style={{
                ...styles.button,
                ...styles.buttonPrimary,
                ...(loading || !code.trim() ? styles.buttonDisabled : {})
              }}
              disabled={loading || !code.trim()}
              aria-label="Analyze contract"
            >
              {loading ? "Analyzing..." : "Analyze Contract"}
            </button>
          </div>
        </form>
      </div>

      {/* Loading State */}
      {loading && (
        <div style={styles.card}>
          <div style={styles.loadingBox}>
            <div style={styles.spinner}></div>
            <div>Analyzing your contract...</div>
            <div style={{ fontSize: "14px", color: "#95a5a6", marginTop: "10px" }}>
              This may take a few moments
            </div>
          </div>
        </div>
      )}

      {/* Results Display */}
      {result && !loading && (
        <div style={styles.card}>
          <h3 style={styles.resultHeader}>Analysis Results</h3>
          
          {/* Statistics Bar */}
          {stats && (
            <div style={styles.statsBar}>
              <div style={styles.stat}>
                <div style={styles.statValue}>{stats.total}</div>
                <div style={styles.statLabel}>Total Findings</div>
              </div>
              <div style={styles.stat}>
                <div style={{...styles.statValue, color: "#e74c3c"}}>{stats.high}</div>
                <div style={styles.statLabel}>High Severity</div>
              </div>
              <div style={styles.stat}>
                <div style={{...styles.statValue, color: "#f39c12"}}>{stats.medium}</div>
                <div style={styles.statLabel}>Medium Severity</div>
              </div>
              <div style={styles.stat}>
                <div style={{...styles.statValue, color: "#27ae60"}}>{stats.low}</div>
                <div style={styles.statLabel}>Low Severity</div>
              </div>
            </div>
          )}

          {/* Formatted Results */}
          <div style={{ marginTop: "20px" }}>
            {formatResults(result)}
          </div>
        </div>
      )}

      {/* CSS Animation for Spinner */}
      <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
        
        textarea:focus {
          border-color: #3498db !important;
        }
        
        button:not(:disabled):hover {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }
        
        button:active {
          transform: translateY(0);
        }
      `}</style>
    </div>
  );
}
