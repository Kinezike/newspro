import { Routes, Route, Navigate } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import RadarPage from "./pages/RadarPage";
import SectorPage from "./pages/SectorPage";
import PositionPage from "./pages/PositionPage";
import SettingsPage from "./pages/SettingsPage";

/**
 * Root application component with route definitions.
 * Routes:
 *   / - 轮动雷达 (Rotation Radar)
 *   /sector - 板块深挖 (Sector Deep Dive)
 *   /position - 持仓监控 (Position Monitor)
 *   /settings - 设置 (Settings)
 */
function App() {
  return (
    <AppLayout>
      <Routes>
        <Route path="/" element={<RadarPage />} />
        <Route path="/sector" element={<SectorPage />} />
        <Route path="/position" element={<PositionPage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AppLayout>
  );
}

export default App;
