import { CircularProgress, Box, Typography } from "@mui/material";

interface LoadingSpinnerProps {
  /** Optional message to display below the spinner */
  message?: string;
  /** Size of the spinner (default: 40) */
  size?: number;
  /** Whether to take full height of parent (default: true) */
  fullHeight?: boolean;
}

/**
 * Loading spinner component with optional message.
 * Displays a centered circular progress indicator.
 */
function LoadingSpinner({
  message = "加载中...",
  size = 40,
  fullHeight = true,
}: LoadingSpinnerProps) {
  return (
    <Box
      display="flex"
      flexDirection="column"
      alignItems="center"
      justifyContent="center"
      sx={{ height: fullHeight ? "100%" : "auto", minHeight: 200, gap: 2 }}
    >
      <CircularProgress size={size} sx={{ color: "primary.main" }} />
      {message && (
        <Typography variant="body2" color="text.secondary">
          {message}
        </Typography>
      )}
    </Box>
  );
}

export default LoadingSpinner;
