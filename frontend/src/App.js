import React, { useState } from "react";
import {
  Container,
  Typography,
  Button,
  Box,
  Grid,
  Card,
  CardContent,
  CircularProgress,
  Paper,
  Divider
} from "@mui/material";

// Icons
import BarChartIcon from "@mui/icons-material/BarChart";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import ContentCopyIcon from "@mui/icons-material/ContentCopy";
import TuneIcon from "@mui/icons-material/Tune";
import ErrorOutlineIcon from "@mui/icons-material/ErrorOutline";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import AssessmentIcon from "@mui/icons-material/Assessment";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";

function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // =========================
  // API CALL
  // =========================
  const runReconciliation = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch("/api/reconcile");

      if (!response.ok) {
        throw new Error(`HTTP Error: ${response.status} ${response.statusText}`);
      }

      const json = await response.json();

      if (json.status === "success") {
        setData(json.data.summary);
      } else {
        throw new Error(json.message || "API returned error");
      }

    } catch (err) {
      console.error("Reconciliation error:", err);
      setError(`Error: ${err.message}. Make sure backend is running on port 5000.`);
    }

    setLoading(false);
  };

  // =========================
  // METRIC CARD COMPONENT (REUSABLE)
  // =========================
  const MetricCard = ({ title, value, icon: Icon, color, bgColor }) => (
    <Card
      sx={{
        background: `linear-gradient(135deg, ${bgColor}15 0%, ${bgColor}05 100%)`,
        border: `1px solid ${bgColor}30`,
        borderRadius: "16px",
        boxShadow: `0 8px 32px ${bgColor}15, inset 0 1px 1px rgba(255,255,255,0.1)`,
        padding: "20px",
        transition: "all 0.3s cubic-bezier(0.4, 0, 0.2, 1)",
        cursor: "pointer",
        position: "relative",
        overflow: "hidden",
        "&::before": {
          content: '""',
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: `linear-gradient(135deg, ${bgColor}10 0%, transparent 100%)`,
          opacity: 0,
          transition: "opacity 0.3s ease",
          pointerEvents: "none"
        },
        "&:hover": {
          transform: "translateY(-8px)",
          boxShadow: `0 16px 40px ${bgColor}25, inset 0 1px 1px rgba(255,255,255,0.1)`,
          border: `1px solid ${bgColor}50`,
          "&::before": {
            opacity: 1
          }
        }
      }}
    >
      <CardContent sx={{ padding: 0 }}>
        <Box display="flex" alignItems="flex-start" justifyContent="space-between">
          <Box flex={1}>
            <Typography
              variant="body2"
              sx={{
                color: "#94a3b8",
                fontSize: "0.875rem",
                fontWeight: 500,
                textTransform: "uppercase",
                letterSpacing: "0.5px",
                marginBottom: "8px"
              }}
            >
              {title}
            </Typography>
            <Typography
              variant="h3"
              sx={{
                color: "white",
                fontSize: "2rem",
                fontWeight: 700,
                letterSpacing: "-0.02em"
              }}
            >
              {value ?? 0}
            </Typography>
          </Box>
          <Box
            sx={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              width: "56px",
              height: "56px",
              borderRadius: "12px",
              background: `${bgColor}15`,
              border: `1.5px solid ${bgColor}40`,
              color: color,
              transition: "all 0.3s ease"
            }}
          >
            <Icon sx={{ fontSize: "28px" }} />
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  // =========================
  // CIRCULAR PROGRESS COMPONENT
  // =========================
  const CircularProgressWithLabel = ({ value }) => (
    <Box sx={{ position: "relative", display: "inline-flex", justifyContent: "center" }}>
      <CircularProgress
        variant="determinate"
        value={Math.min(value * 100, 100)}
        size={180}
        thickness={4}
        sx={{
          color: `hsl(${value * 100}, 70%, 60%)`,
          filter: "drop-shadow(0 0 20px rgba(59, 130, 246, 0.3))"
        }}
      />
      <Box
        sx={{
          top: 0,
          left: 0,
          bottom: 0,
          right: 0,
          position: "absolute",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center"
        }}
      >
        <Typography
          variant="h2"
          sx={{
            fontSize: "3rem",
            fontWeight: 800,
            background: "linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%)",
            backgroundClip: "text",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
            letterSpacing: "-0.02em"
          }}
        >
          {(value * 100).toFixed(1)}%
        </Typography>
        <Typography sx={{ color: "#64748b", fontSize: "0.875rem", marginTop: "4px" }}>
          Match Rate
        </Typography>
      </Box>
    </Box>
  );

  // =========================
  // RENDER
  // =========================
  return (
    <Box
      sx={{
        background: "linear-gradient(180deg, #0f172a 0%, #1a1f35 50%, #0f172a 100%)",
        minHeight: "100vh",
        display: "flex",
        flexDirection: "column",
        position: "relative",
        overflow: "hidden",
        "&::before": {
          content: '""',
          position: "absolute",
          top: "-50%",
          right: "-20%",
          width: "600px",
          height: "600px",
          background: "radial-gradient(circle, rgba(59, 130, 246, 0.08) 0%, transparent 70%)",
          borderRadius: "50%",
          pointerEvents: "none",
          zIndex: 0
        },
        "&::after": {
          content: '""',
          position: "absolute",
          bottom: "-50%",
          left: "-20%",
          width: "600px",
          height: "600px",
          background: "radial-gradient(circle, rgba(139, 92, 246, 0.08) 0%, transparent 70%)",
          borderRadius: "50%",
          pointerEvents: "none",
          zIndex: 0
        }
      }}
    >
      {/* MAIN CONTENT WRAPPER */}
      <Box
        sx={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          alignItems: "center",
          position: "relative",
          zIndex: 1,
          padding: { xs: "20px", sm: "32px", md: "48px" }
        }}
      >
        <Container maxWidth="lg" sx={{ width: "100%" }}>
          {/* HEADER */}
          <Box
            sx={{
              marginBottom: "48px",
              animation: "fadeInDown 0.6s ease",
              textAlign: "center"
            }}
          >
            <Box display="flex" alignItems="center" justifyContent="center" gap={3} marginBottom={3}>
              <Box
                sx={{
                  width: "56px",
                  height: "56px",
                  borderRadius: "14px",
                  background: "linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  boxShadow: "0 8px 24px rgba(59, 130, 246, 0.3)",
                  transition: "transform 0.3s ease"
                }}
              >
                <AssessmentIcon sx={{ fontSize: 28, color: "white" }} />
              </Box>
              <Box>
                <Typography
                  variant="h3"
                  sx={{
                    fontSize: "2.5rem",
                    fontWeight: 800,
                    color: "white",
                    background: "linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%)",
                    backgroundClip: "text",
                    WebkitBackgroundClip: "text",
                    WebkitTextFillColor: "transparent",
                    letterSpacing: "-0.02em"
                  }}
                >
                  ReconAI
                </Typography>
                <Typography variant="body1" sx={{ color: "#64748b", marginTop: "4px" }}>
                  Financial Reconciliation Engine
                </Typography>
              </Box>
            </Box>
            <Divider sx={{ background: "linear-gradient(90deg, transparent, #334155, transparent)", margin: "24px 0" }} />
          </Box>

          {/* ACTION BUTTON */}
          <Box display="flex" justifyContent="center" marginBottom={6}>
            <Button
              variant="contained"
              startIcon={loading ? <CircularProgress size={20} sx={{ color: "white" }} /> : <PlayArrowIcon />}
              onClick={runReconciliation}
              disabled={loading}
              sx={{
                background: loading
                  ? "linear-gradient(135deg, #1e40af 0%, #5b21b6 100%)"
                  : "linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%)",
                padding: "12px 28px",
                borderRadius: "50px",
                textTransform: "none",
                fontSize: "1rem",
                fontWeight: 600,
                boxShadow: "0 8px 20px rgba(59, 130, 246, 0.3)",
                border: "1px solid rgba(255, 255, 255, 0.1)",
                transition: "all 0.3s cubic-bezier(0.4, 0, 0.2, 1)",
                cursor: loading ? "default" : "pointer",
                "&:hover": loading
                  ? {}
                  : {
                    transform: "translateY(-2px)",
                    boxShadow: "0 12px 28px rgba(59, 130, 246, 0.4)",
                    border: "1px solid rgba(255, 255, 255, 0.2)"
                  }
              }}
            >
              {loading ? "Running Reconciliation..." : "Run Reconciliation"}
            </Button>
          </Box>

          {/* LOADING STATE */}
          {loading && (
            <Box
              sx={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                minHeight: "300px",
                animation: "fadeIn 0.3s ease"
              }}
            >
              <CircularProgress
                size={60}
                thickness={4}
                sx={{
                  color: "url(#gradient)",
                  marginBottom: 3
                }}
              />
              <Typography sx={{ color: "#94a3b8", fontSize: "1rem" }}>
                Processing your reconciliation...
              </Typography>
            </Box>
          )}

          {/* ERROR STATE */}
          {error && !loading && (
            <Paper
              sx={{
                background: "linear-gradient(135deg, #7f1d1d15 0%, #7f1d1d05 100%)",
                border: "1px solid #dc262650",
                borderRadius: "16px",
                padding: "20px",
                marginBottom: 4,
                display: "flex",
                alignItems: "center",
                gap: 2,
                animation: "fadeIn 0.3s ease",
                maxWidth: "600px",
                margin: "0 auto 2rem"
              }}
            >
              <ErrorOutlineIcon sx={{ color: "#ef4444", fontSize: 28, flexShrink: 0 }} />
              <Typography sx={{ color: "#fca5a5", fontSize: "0.95rem" }}>
                {error}
              </Typography>
            </Paper>
          )}

          {/* RESULTS GRID */}
          {data && !loading && (
            <Box sx={{ animation: "fadeIn 0.5s ease", width: "100%" }}>
              {/* MAIN METRICS GRID */}
              <Grid container spacing={3} marginBottom={6}>
                <Grid item xs={12} sm={6} md={4}>
                  <MetricCard
                    title="Total Transactions"
                    value={data.total_transactions}
                    icon={BarChartIcon}
                    color="#3b82f6"
                    bgColor="#3b82f6"
                  />
                </Grid>

                <Grid item xs={12} sm={6} md={4}>
                  <MetricCard
                    title="Matched"
                    value={data.matched}
                    icon={CheckCircleIcon}
                    color="#22c55e"
                    bgColor="#22c55e"
                  />
                </Grid>

                <Grid item xs={12} sm={6} md={4}>
                  <MetricCard
                    title="Match Rate"
                    value={`${(data.match_rate * 100).toFixed(1)}%`}
                    icon={TrendingUpIcon}
                    color="#10b981"
                    bgColor="#10b981"
                  />
                </Grid>

                {/* SECONDARY METRICS */}
                <Grid item xs={12} sm={6} md={4}>
                  <MetricCard
                    title="Delayed Settlements"
                    value={data.delayed}
                    icon={WarningAmberIcon}
                    color="#facc15"
                    bgColor="#facc15"
                  />
                </Grid>

                <Grid item xs={12} sm={6} md={4}>
                  <MetricCard
                    title="Duplicates"
                    value={data.duplicates}
                    icon={ContentCopyIcon}
                    color="#f97316"
                    bgColor="#f97316"
                  />
                </Grid>

                <Grid item xs={12} sm={6} md={4}>
                  <MetricCard
                    title="Rounding Issues"
                    value={data.rounding_issues}
                    icon={TuneIcon}
                    color="#8b5cf6"
                    bgColor="#8b5cf6"
                  />
                </Grid>

                <Grid item xs={12} sm={6} md={4}>
                  <MetricCard
                    title="Invalid Refunds"
                    value={data.invalid_refunds}
                    icon={ErrorOutlineIcon}
                    color="#ef4444"
                    bgColor="#ef4444"
                  />
                </Grid>

                <Grid item xs={12} sm={6} md={4}>
                  <MetricCard
                    title="Missing Settlements"
                    value={data.missing || 0}
                    icon={WarningAmberIcon}
                    color="#ec4899"
                    bgColor="#ec4899"
                  />
                </Grid>
              </Grid>

              {/* MATCH RATE HIGHLIGHT CARD */}
              <Card
                sx={{
                  background: "linear-gradient(135deg, #3b82f61a 0%, #8b5cf61a 100%)",
                  border: "1px solid rgba(59, 130, 246, 0.3)",
                  borderRadius: "20px",
                  padding: "48px",
                  boxShadow: "0 16px 40px rgba(59, 130, 246, 0.15), inset 0 1px 1px rgba(255,255,255,0.1)",
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  justifyContent: "center",
                  gap: 3,
                  transition: "all 0.3s ease",
                  maxWidth: "600px",
                  margin: "0 auto",
                  "&:hover": {
                    transform: "translateY(-4px)",
                    boxShadow: "0 24px 48px rgba(59, 130, 246, 0.25), inset 0 1px 1px rgba(255,255,255,0.1)"
                  }
                }}
              >
                <Typography
                  sx={{
                    fontSize: "1.25rem",
                    fontWeight: 600,
                    color: "#94a3b8",
                    textTransform: "uppercase",
                    letterSpacing: "0.1em"
                  }}
                >
                  Reconciliation Summary
                </Typography>

                <CircularProgressWithLabel value={data.match_rate} />

                <Box sx={{ textAlign: "center", marginTop: 2 }}>
                  <Typography
                    sx={{
                      color: "#cbd5e1",
                      fontSize: "1rem",
                      lineHeight: "1.6"
                    }}
                  >
                    {data.matched} out of {data.total_transactions} transactions successfully matched
                  </Typography>
                </Box>
              </Card>
            </Box>
          )}
        </Container>
      </Box>

      {/* FOOTER */}
      <Box
        sx={{
          borderTop: "1px solid rgba(255, 255, 255, 0.05)",
          background: "linear-gradient(180deg, transparent 0%, rgba(15, 23, 42, 0.6) 100%)",
          backdropFilter: "blur(10px)",
          padding: { xs: "24px 16px", sm: "32px 24px" },
          textAlign: "center",
          position: "relative",
          zIndex: 1
        }}
      >
        <Container maxWidth="lg">
          <Box>
            <Typography
              sx={{
                fontSize: "0.95rem",
                fontWeight: 500,
                color: "#cbd5e1",
                marginBottom: "4px"
              }}
            >
              © 2026 ReconAI. All rights reserved.
            </Typography>
            <Typography
              sx={{
                fontSize: "0.85rem",
                color: "#64748b",
                fontWeight: 400
              }}
            >
              Built with Flask & React
            </Typography>
          </Box>
        </Container>
      </Box>

      {/* GLOBAL ANIMATIONS */}
      <style>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        @keyframes fadeInDown {
          from {
            opacity: 0;
            transform: translateY(-20px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        * {
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Inter", "Poppins", sans-serif;
        }

        body {
          margin: 0;
          padding: 0;
          background: #0f172a;
        }
      `}</style>
    </Box>
  );
}

export default App;