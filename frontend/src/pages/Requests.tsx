import { Alert, Paper, Stack, Typography } from "@mui/material";
import { useCallback } from "react";
import RefreshButton from "../components/Filters/RefreshButton";
import RequestTable from "../components/Tables/RequestTable";
import { useApi } from "../hooks/useApi";
import { fetchRequests } from "../services/api";
import type { ProviderFilters } from "../types/api";

export default function Requests({ filters }: { filters: ProviderFilters }) {
  const loadRequests = useCallback(() => fetchRequests(filters), [filters]);
  const { data, error, reload } = useApi(loadRequests, []);
  return (
    <Stack spacing={2}>
      <div className="section-header">
        <Typography variant="h6">Requests</Typography>
        <RefreshButton onClick={reload} />
      </div>
      {error && <Alert severity="error">{error}</Alert>}
      <Paper className="panel table-panel">
        <RequestTable rows={data} />
      </Paper>
    </Stack>
  );
}
