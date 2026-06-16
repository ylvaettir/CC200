import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MenuPage from './pages/MenuPage';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/cafe/:slug" element={<MenuPage />} />
        <Route path="/cafe/:slug/table/:tableNumber" element={<MenuPage />} />
        <Route path="*" element={<Navigate to="/cafe/demo" />} />
      </Routes>
    </BrowserRouter>
  );
}
