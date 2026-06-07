import { Card, CardContent, Typography } from "@mui/material";
import type { ReactNode } from "react";

type Props = {
  label: string;
  value: string;
  icon: ReactNode;
};

export default function KPICard({ label, value, icon }: Props) {
  return (
    <Card className="kpi-card">
      <CardContent>
        <div className="kpi-top">
          {icon}
          <Typography variant="body2" color="text.secondary">
            {label}
          </Typography>
        </div>
        <Typography variant="h5">{value}</Typography>
      </CardContent>
    </Card>
  );
}

