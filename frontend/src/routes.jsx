// src/routes.jsx
import App from "./App";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import ProtectedRoutes from "./components/ProtectedRoutes";
import CreateEvent from "./pages/CreateEvent";
import EventPage from "./pages/EventPage";

import { Navigate } from "react-router-dom";

const router = [
  {
    path: "/",
    element: <App />,
    children: [
      // ✅ DEFAULT ROUTE FOR "/"
      { index: true, element: <Navigate to="login" replace /> },

      { path: "login", element: <Login /> },

      {
        path: "dashboard",
        element: (
          <ProtectedRoutes>
            <Dashboard />
          </ProtectedRoutes>
        ),
      },
      {
        path: "create-event",
        element: (
          <ProtectedRoutes>
            <CreateEvent />
          </ProtectedRoutes>
        ),
      },
      {
  path: "event/:eventId",
  element: (
    <ProtectedRoutes>
      <EventPage />
    </ProtectedRoutes>
  ),
}
    ],
  },
];

export default router;
