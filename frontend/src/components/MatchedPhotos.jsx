function MatchedPhotos({ photos, eventId }) {
  if (!photos || photos.length === 0) {
    return (
      <div className="mt-6 rounded-xl border border-dashed border-gray-300 bg-gray-50 p-6 text-center text-sm text-gray-600">
        No matched photos yet. Upload a selfie to find your photos.
      </div>
    );
  }

  return (
    <div className="mt-6">
      <h3 className="text-lg font-semibold mb-3">Matched Photos</h3>

      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
        {photos.map((photo) => (
          <div
            key={photo}
            className="w-full h-40 border rounded-lg overflow-hidden bg-gray-50"
          >
            <img
              src={`http://localhost:5000/events/${eventId}/photos/${encodeURIComponent(photo)}`}
              alt={photo}
              className="w-full h-full object-cover"
              loading="lazy"
            />
          </div>
        ))}
      </div>
    </div>
  );
}

export default MatchedPhotos;
