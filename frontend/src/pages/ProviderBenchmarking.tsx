import { Alert, Paper, Stack, Typography } from "@mui/material";
import { useCallback } from "react";
import RefreshButton from "../components/Filters/RefreshButton";
import { useApi } from "../hooks/useApi";
import { fetchCosts } from "../services/api";
import type { ProviderFilters } from "../types/api";

export default function ProviderBenchmarking({ filters }: { filters: ProviderFilters }) {
  const loadCosts = useCallback(() => fetchCosts(filters, undefined, true), [filters]);
  const { data, error, reload } = useApi(loadCosts, {
    actual_total_usd: 0,
    by_request: [],
    simulation: { stt: {}, llm: {}, tts: {}, bundles: {} },
    selected_simulation: { stt_provider: "deepgram", llm_provider: "gpt4o_mini", tts_provider: "cartesia", cost: 0 }
  });
  const cheapest = Object.entries(data.simulation.bundles).sort((a, b) => a[1] - b[1])[0];
  return (
    <Stack spacing={2}>
      <div className="section-header">
        <Typography variant="h6">Provider Benchmarking</Typography>
        <RefreshButton onClick={reload} />
      </div>
      {error && <Alert severity="error">{error}</Alert>}
      <Paper className="panel">
        <Typography variant="subtitle1">Cost tradeoff leader</Typography>
        <Typography variant="h5">{cheapest ? cheapest[0] : "No usage yet"}</Typography>
        <Typography variant="body2" color="text.secondary">
          {cheapest ? `$${cheapest[1].toFixed(6)} simulated total for stored usage` : "Run a sample request to populate usage metrics."}
        </Typography>
      </Paper>
      <Paper className="panel">
        <Typography variant="subtitle1">Benchmarking model</Typography>
        <Typography variant="body2" color="text.secondary">
          Simulations reuse stored audio duration, token counts, and TTS character counts. They do not invoke alternate providers.
        </Typography>
      </Paper>
    </Stack>
  );
}
