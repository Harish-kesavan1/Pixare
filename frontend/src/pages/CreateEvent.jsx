import { useState } from "react";

function CreateEvent() {
  const [eventName, setEventName] = useState("");
  const [eventDate, setEventDate] = useState(""); // optional (UI only)
  const [photos, setPhotos] = useState([]);

  const handleFileChange = (e) => {
    const selectedFiles = Array.from(e.target.files);
    setPhotos(selectedFiles);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!eventName || photos.length === 0) {
      alert("Please fill event name and upload photos");
      return;
    }

    const token = localStorage.getItem("token");
    if (!token) {
      alert("You are not logged in");
      return;
    }

    try {
      const formData = new FormData();
      formData.append("eventName", eventName);

      photos.forEach((photo) => {
        formData.append("images", photo);
      });

      const response = await fetch("http://localhost:5000/events/create", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        console.error(data);
        alert(data.error || "Event creation failed");
        return;
      }

      console.log("Event created:", data);
      alert("Event created successfully!");

      // later:
      // navigate(`/event/${data.eventId}`);

    } catch (error) {
      console.error("Create event error:", error);
      alert("Server error");
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 flex justify-center p-6">
      <div className="w-full max-w-3xl bg-white rounded-xl shadow-md p-8">

        <h1 className="text-2xl font-semibold text-gray-800 mb-6">
          Create Event
        </h1>

        <form onSubmit={handleSubmit} className="space-y-6">

          {/* Event Name */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Event Name
            </label>
            <input
              type="text"
              value={eventName}
              onChange={(e) => setEventName(e.target.value)}
              className="w-full border rounded-lg px-4 py-2"
            />
          </div>

          {/* Event Date (UI only) */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Event Date
            </label>
            <input
              type="date"
              value={eventDate}
              onChange={(e) => setEventDate(e.target.value)}
              className="w-full border rounded-lg px-4 py-2"
            />
          </div>

          {/* Upload Photos */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Upload Photos
            </label>
            <input
              type="file"
              multiple
              accept="image/*"
              onChange={handleFileChange}
              className="block w-full text-sm
                         file:bg-blue-600 file:text-white
                         file:px-4 file:py-2
                         file:rounded-md file:border-0"
            />

            {photos.length > 0 && (
              <p className="mt-2 text-sm text-green-600 font-medium">
                {photos.length} photos uploaded
              </p>
            )}
          </div>

          {/* Image Preview */}
          {photos.length > 0 && (
            <div>
              <h2 className="text-sm font-medium text-gray-700 mb-2">
                Preview
              </h2>

              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
                {photos.map((file, index) => (
                  <div
                    key={index}
                    className="w-full h-32 border rounded-lg overflow-hidden bg-gray-50"
                  >
                    <img
                      src={URL.createObjectURL(file)}
                      alt="preview"
                      className="w-full h-full object-cover"
                    />
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-semibold"
          >
            Create Event
          </button>

        </form>
      </div>
    </div>
  );
}

export default CreateEvent;
