import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { CyclesPage } from '../features/cycles/CyclesPage';
import { DashboardPage } from '../features/dashboard/DashboardPage';
import { LibraryPage } from '../features/library/LibraryPage';
import { MetricsPage } from '../features/metrics/MetricsPage';
import { SettingsPage } from '../features/settings/SettingsPage';
import { WorkoutPage } from '../features/workout/WorkoutPage';
import { WorkspaceShell } from '../shared/components/WorkspaceShell';
import './app.css';

export default function App() {
  return (
    <BrowserRouter>
      <WorkspaceShell>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/workout" element={<WorkoutPage />} />
          <Route path="/cycles" element={<CyclesPage />} />
          <Route path="/metrics" element={<MetricsPage />} />
          <Route path="/library" element={<LibraryPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </WorkspaceShell>
    </BrowserRouter>
  );
}
