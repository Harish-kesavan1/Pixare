import { useState } from "react";

function SelfieUpload({ eventId, onResult }) {
  const [selfie, setSelfie] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    if (!selfie) {
      alert("Please upload a selfie");
      return;
    }

    const formData = new FormData();
    formData.append("image", selfie);

    const token = localStorage.getItem("token");

    setLoading(true);

    try {
      const res = await fetch(
        `http://localhost:5000/events/${eventId}/find-my-photos`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
          body: formData,
        }
      );

      const data = await res.json();

      if (!res.ok) {
        alert(data.error || "Failed to find photos");
        setLoading(false);
        return;
      }

      onResult(data.matched_photos);
    } catch (err) {
      console.error(err);
      alert("Server error");
    }

    setLoading(false);
  };

  return (
    <div className="bg-white p-6 rounded-xl shadow">
      <h3 className="text-lg font-semibold mb-3">Upload your selfie</h3>

      <input
        type="file"
        accept="image/*"
        onChange={(e) => setSelfie(e.target.files[0])}
        className="mb-4"
      />

      <button
        onClick={handleSubmit}
        disabled={loading}
        className="bg-blue-600 text-white px-4 py-2 rounded"
      >
        {loading ? "Finding..." : "Find My Photos"}
      </button>
    </div>
  );
}

export default SelfieUpload;
