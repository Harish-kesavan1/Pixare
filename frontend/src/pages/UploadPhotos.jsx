import Navbar from "../components/Navbar";
import { useState } from "react";

function UploadPhotos() {
  const [files, setFiles] = useState([]);

  const handleFileChange = (e) => {
    setFiles([...e.target.files]);
  };

  const handleUpload = () => {
    console.log("Uploading files:", files);
    // Next: send files to backend (ML pipeline)
  };

  return (
    <>
      <Navbar />

      <main className="bg-gray-50 min-h-screen">
        <div className="max-w-4xl mx-auto px-6 py-10">

          <h2 className="text-2xl font-semibold text-gray-800 mb-2">
            Upload Event Photos
          </h2>

          <p className="text-gray-500 text-sm mb-8">
            Upload all photos from the event. Our AI will detect faces and
            automatically distribute photos to individuals.
          </p>

          {/* Upload Box */}
          <div className="bg-white rounded-xl shadow p-10 text-center border-2 border-dashed border-gray-300">
            <input
              type="file"
              multiple
              accept="image/*"
              onChange={handleFileChange}
              className="hidden"
              id="photo-upload"
            />

            <label
              htmlFor="photo-upload"
              className="cursor-pointer flex flex-col items-center"
            >
              <div className="text-5xl mb-4">📤</div>
              <p className="text-gray-700 font-medium">
                Click to upload or drag & drop
              </p>
              <p className="text-sm text-gray-500 mt-1">
                JPG, PNG — unlimited photos
              </p>
            </label>
          </div>

          {/* Selected Files */}
          {files.length > 0 && (
            <div className="mt-8 bg-white rounded-xl shadow p-6">
              <h3 className="font-semibold text-gray-800 mb-4">
                Selected Photos ({files.length})
              </h3>

              <ul className="max-h-48 overflow-y-auto text-sm text-gray-600 space-y-2">
                {files.map((file, index) => (
                  <li key={index} className="truncate">
                    📷 {file.name}
                  </li>
                ))}
              </ul>

              <button
                onClick={handleUpload}
                className="mt-6 w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-medium"
              >
                Upload & Start Processing
              </button>
            </div>
          )}

        </div>
      </main>
    </>
  );
}

export default UploadPhotos;
