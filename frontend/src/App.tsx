import DashboardIcon from "@mui/icons-material/Dashboard";
import GraphicEqIcon from "@mui/icons-material/GraphicEq";
import PaidIcon from "@mui/icons-material/Paid";
import QueryStatsIcon from "@mui/icons-material/QueryStats";
import ReceiptLongIcon from "@mui/icons-material/ReceiptLong";
import { CssBaseline, ThemeProvider, createTheme } from "@mui/material";
import { useState } from "react";
import ProviderFilterBar from "./components/Filters/ProviderFilterBar";
import { useApi } from "./hooks/useApi";
import Costs from "./pages/Costs";
import Latency from "./pages/Latency";
import Overview from "./pages/Overview";
import ProviderBenchmarking from "./pages/ProviderBenchmarking";
import Requests from "./pages/Requests";
import { fetchProviders } from "./services/api";
import type { ProviderFilters } from "./types/api";

const theme = createTheme({
  palette: {
    mode: "light",
    primary: { main: "#1565c0" },
    background: { default: "#f6f7f9" }
  },
  shape: { borderRadius: 6 },
  typography: {
    fontFamily: '"Inter", "Roboto", "Arial", sans-serif'
  }
});

const tabs = [
  { id: "overview", label: "Overview", icon: <DashboardIcon fontSize="small" /> },
  { id: "latency", label: "Latency", icon: <GraphicEqIcon fontSize="small" /> },
  { id: "costs", label: "Costs", icon: <PaidIcon fontSize="small" /> },
  { id: "requests", label: "Requests", icon: <ReceiptLongIcon fontSize="small" /> },
  { id: "providers", label: "Providers", icon: <QueryStatsIcon fontSize="small" /> }
];

export default function App() {
  const [active, setActive] = useState("overview");
  const [filters, setFilters] = useState<ProviderFilters>({});
  const { data: providers } = useApi(fetchProviders, { stt: [], llm: [], tts: [] });
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <div className="app-shell">
        <aside className="sidebar">
          <div className="brand">
            <GraphicEqIcon />
            <span>Voice Agent Ops</span>
          </div>
          <nav>
            {tabs.map((tab) => (
              <button
                className={active === tab.id ? "nav-item active" : "nav-item"}
                key={tab.id}
                onClick={() => setActive(tab.id)}
              >
                {tab.icon}
                <span>{tab.label}</span>
              </button>
            ))}
          </nav>
        </aside>
        <main className="content">
          <header className="topbar">
            <div>
              <h1>Voice Agent Operations Dashboard</h1>
              <p>Latency, cost, requests, and provider tradeoffs</p>
            </div>
            <ProviderFilterBar filters={filters} providers={providers} onChange={setFilters} />
          </header>
          {active === "overview" && <Overview filters={filters} />}
          {active === "latency" && <Latency filters={filters} />}
          {active === "costs" && <Costs filters={filters} providers={providers} />}
          {active === "requests" && <Requests filters={filters} />}
          {active === "providers" && <ProviderBenchmarking filters={filters} />}
        </main>
      </div>
    </ThemeProvider>
  );
}
