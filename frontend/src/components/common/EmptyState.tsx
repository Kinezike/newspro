import { Box, Typography } from "@mui/material";
import InboxIcon from "@mui/icons-material/InboxOutlined";

interface EmptyStateProps {
  /** Main message to display */
  message?: string;
  /** Optional description below the message */
  description?: string;
  /** Optional icon size (default: 64) */
  iconSize?: number;
}

/**
 * Empty state component displayed when no data is available.
 * Shows an icon with a message and optional description.
 */
function EmptyState({
  message = "暂无数据",
  description,
  iconSize = 64,
}: EmptyStateProps) {
  return (
    <Box
      display="flex"
      flexDirection="column"
      alignItems="center"
      justifyContent="center"
      sx={{ height: "100%", minHeight: 200, gap: 1.5, p: 4 }}
    >
      <InboxIcon sx={{ fontSize: iconSize, color: "text.secondary", opacity: 0.5 }} />
      <Typography variant="body1" color="text.secondary">
        {message}
      </Typography>
      {description && (
        <Typography variant="body2" color="text.secondary" sx={{ opacity: 0.7 }}>
          {description}
        </Typography>
      )}
    </Box>
  );
}

export default EmptyState;
