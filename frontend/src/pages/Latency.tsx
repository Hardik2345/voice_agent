import { Alert, Paper, Stack, Typography } from "@mui/material";
import { useCallback } from "react";
import LatencyChart from "../components/Charts/LatencyChart";
import RefreshButton from "../components/Filters/RefreshButton";
import { useApi } from "../hooks/useApi";
import { fetchLatency } from "../services/api";
import type { ProviderFilters } from "../types/api";

export default function Latency({ filters }: { filters: ProviderFilters }) {
  const loadLatency = useCallback(() => fetchLatency(filters), [filters]);
  const { data, error, reload } = useApi(loadLatency, { series: [], summaries: {} });
  return (
    <Stack spacing={2}>
      <div className="section-header">
        <Typography variant="h6">Latency</Typography>
        <RefreshButton onClick={reload} />
      </div>
      {error && <Alert severity="error">{error}</Alert>}
      <Paper className="panel">
        <LatencyChart data={data.series} />
      </Paper>
    </Stack>
  );
}
