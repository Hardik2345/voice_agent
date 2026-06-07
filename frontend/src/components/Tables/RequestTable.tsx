import { Table, TableBody, TableCell, TableHead, TableRow } from "@mui/material";
import type { RequestRecord } from "../../types/api";

export default function RequestTable({ rows }: { rows: RequestRecord[] }) {
  return (
    <Table size="small">
      <TableHead>
        <TableRow>
          <TableCell>Request</TableCell>
          <TableCell>Transcript</TableCell>
          <TableCell align="right">E2E ms</TableCell>
          <TableCell align="right">Cost</TableCell>
          <TableCell>Providers</TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {rows.map((row) => (
          <TableRow key={row.request_id}>
            <TableCell>{row.request_id.slice(0, 12)}</TableCell>
            <TableCell>{row.transcript}</TableCell>
            <TableCell align="right">{row.latency_metrics.e2e_ms.toFixed(1)}</TableCell>
            <TableCell align="right">${row.cost_metrics.total_usd.toFixed(6)}</TableCell>
            <TableCell>{`${row.stt_provider} / ${row.llm_provider} / ${row.tts_provider}`}</TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}

