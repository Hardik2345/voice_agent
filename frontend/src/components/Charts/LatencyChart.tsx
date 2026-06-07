import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { LatencyPoint } from "../../types/api";

export default function LatencyChart({ data }: { data: LatencyPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={320}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="request_id" hide />
        <YAxis unit="ms" width={68} />
        <Tooltip />
        <Line type="monotone" dataKey="stt_ms" stroke="#1565c0" dot={false} />
        <Line type="monotone" dataKey="llm_ms" stroke="#2e7d32" dot={false} />
        <Line type="monotone" dataKey="tts_ms" stroke="#c62828" dot={false} />
        <Line type="monotone" dataKey="e2e_ms" stroke="#5d4037" strokeWidth={2} dot={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}

