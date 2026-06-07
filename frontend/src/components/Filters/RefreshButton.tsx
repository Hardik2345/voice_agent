import RefreshIcon from "@mui/icons-material/Refresh";
import { IconButton, Tooltip } from "@mui/material";

export default function RefreshButton({ onClick }: { onClick: () => void }) {
  return (
    <Tooltip title="Refresh data">
      <IconButton onClick={onClick} aria-label="Refresh data" size="small">
        <RefreshIcon fontSize="small" />
      </IconButton>
    </Tooltip>
  );
}

