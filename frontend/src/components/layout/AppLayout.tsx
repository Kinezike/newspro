import { type ReactNode } from "react";
import { Box } from "@mui/material";
import Sidebar from "./Sidebar";

interface AppLayoutProps {
  /** Main content to render in the content area */
  children: ReactNode;
}

/** Sidebar width in pixels */
const SIDEBAR_WIDTH = 220;

/**
 * Main application layout with left sidebar and right content area.
 * Uses flexbox for responsive layout with fixed-width sidebar.
 */
function AppLayout({ children }: AppLayoutProps) {
  return (
    <Box
      sx={{
        display: "flex",
        height: "100vh",
        width: "100vw",
        overflow: "hidden",
        backgroundColor: "background.default",
      }}
    >
      {/* Left sidebar navigation */}
      <Box
        component="nav"
        sx={{
          width: SIDEBAR_WIDTH,
          flexShrink: 0,
          borderRight: "1px solid rgba(51, 65, 85, 0.5)",
        }}
      >
        <Sidebar />
      </Box>

      {/* Right main content area */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          overflow: "auto",
          height: "100vh",
        }}
      >
        {children}
      </Box>
    </Box>
  );
}

export default AppLayout;
