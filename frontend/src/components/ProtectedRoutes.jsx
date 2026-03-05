import { Navigate } from "react-router-dom";

function ProtectedRoutes({ children }) {
  const token = localStorage.getItem("token");

  // ❌ No token → BLOCK
  if (!token) {
    return <Navigate to="/" replace />;
  }

  // ✅ Token exists → ALLOW
  return children;
}

export default ProtectedRoutes;
