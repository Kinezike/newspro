import { useLocation, useNavigate } from "react-router-dom";
import {
  Box,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Typography,
} from "@mui/material";
import RadarIcon from "@mui/icons-material/TrackChanges";
import SectorIcon from "@mui/icons-material/DonutLarge";
import PositionIcon from "@mui/icons-material/AccountBalance";
import SettingsIcon from "@mui/icons-material/Settings";

/** Navigation items with their paths, labels, and icons */
const navItems = [
  { path: "/", label: "轮动雷达", icon: <RadarIcon /> },
  { path: "/sector", label: "板块深挖", icon: <SectorIcon /> },
  { path: "/position", label: "持仓监控", icon: <PositionIcon /> },
  { path: "/settings", label: "设置", icon: <SettingsIcon /> },
];

/**
 * Sidebar navigation component.
 * Displays the app logo and navigation items with active state highlighting.
 */
function Sidebar() {
  const location = useLocation();
  const navigate = useNavigate();

  const isActive = (path: string): boolean => {
    if (path === "/") return location.pathname === "/";
    return location.pathname.startsWith(path);
  };

  return (
    <Box
      sx={{
        display: "flex",
        flexDirection: "column",
        height: "100%",
        py: 2,
        backgroundColor: "rgba(15, 20, 25, 0.95)",
      }}
    >
      {/* Logo area */}
      <Box sx={{ px: 2.5, mb: 3 }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
          <Box
            component="img"
            src="/favicon.svg"
            alt="SectorPulse"
            sx={{ width: 32, height: 32 }}
          />
          <Typography
            variant="h6"
            sx={{
              fontWeight: 700,
              fontSize: "1.1rem",
              background: "linear-gradient(135deg, #3b82f6, #10b981)",
              backgroundClip: "text",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}
          >
            SectorPulse
          </Typography>
        </Box>
        <Typography
          variant="caption"
          sx={{ color: "text.secondary", mt: 0.5, display: "block" }}
        >
          板块轮动决策系统
        </Typography>
      </Box>

      {/* Navigation list */}
      <List sx={{ px: 1, flexGrow: 1 }}>
        {navItems.map((item) => {
          const active = isActive(item.path);
          return (
            <ListItem key={item.path} disablePadding sx={{ mb: 0.5 }}>
              <ListItemButton
                onClick={() => navigate(item.path)}
                sx={{
                  borderRadius: 1.5,
                  py: 1.2,
                  px: 2,
                  backgroundColor: active ? "rgba(59, 130, 246, 0.1)" : "transparent",
                  borderLeft: active ? "3px solid #3b82f6" : "3px solid transparent",
                  "&:hover": {
                    backgroundColor: active
                      ? "rgba(59, 130, 246, 0.15)"
                      : "rgba(51, 65, 85, 0.3)",
                  },
                }}
              >
                <ListItemIcon
                  sx={{
                    minWidth: 36,
                    color: active ? "primary.main" : "text.secondary",
                  }}
                >
                  {item.icon}
                </ListItemIcon>
                <ListItemText
                  primary={item.label}
                  primaryTypographyProps={{
                    fontSize: "0.875rem",
                    fontWeight: active ? 600 : 400,
                    color: active ? "text.primary" : "text.secondary",
                  }}
                />
              </ListItemButton>
            </ListItem>
          );
        })}
      </List>

      {/* Footer version info */}
      <Box sx={{ px: 2.5, pt: 2, borderTop: "1px solid rgba(51, 65, 85, 0.3)" }}>
        <Typography variant="caption" color="text.secondary" sx={{ opacity: 0.6 }}>
          v0.1.0
        </Typography>
      </Box>
    </Box>
  );
}

export default Sidebar;
