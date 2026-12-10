import { Route, Routes } from "react-router-dom";
import { BottomNav } from "./components/BottomNav";
import { SplashScreen } from "./components/SplashScreen";
import Home from "./pages/Home";
import Market from "./pages/Market";
import SkinDetail from "./pages/SkinDetail";
import ComingSoon from "./pages/ComingSoon";
import Profile from "./pages/Profile";
import Inventory from "./pages/Inventory";
import Favorites from "./pages/Favorites";
import Admin from "./pages/Admin";
import { AuthProvider } from "./context/AuthContext";

export default function App() {
  return (
    <AuthProvider>
      <SplashScreen />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/market" element={<Market />} />
        <Route path="/skin/:id" element={<SkinDetail />} />
        <Route path="/favorites" element={<Favorites />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/inventory" element={<Inventory />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="*" element={<ComingSoon title="Sahifa topilmadi" />} />
      </Routes>
      <BottomNav />
    </AuthProvider>
  );
}
