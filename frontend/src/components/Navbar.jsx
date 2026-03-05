import { useNavigate } from "react-router-dom";

function Navbar() {
  const navigate = useNavigate();

  const logout = () => {
    localStorage.removeItem("token");
    navigate("/");
  };

  return (
    <header className="bg-white border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
        
        {/* Logo */}
        <div className="flex items-center gap-2">
          <div className="w-9 h-9 bg-blue-600 text-white flex items-center justify-center rounded-lg font-bold">
            FS
          </div>
          <h1 className="text-xl font-semibold text-gray-800">
            FaceShare
          </h1>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-6">
          <span className="text-sm text-gray-600">
            Photographer Dashboard
          </span>
          <button
            onClick={logout}
            className="text-sm font-medium text-red-500 hover:text-red-600"
          >
            Logout
          </button>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
