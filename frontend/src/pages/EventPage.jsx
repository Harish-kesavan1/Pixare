import { useParams } from "react-router-dom";
import { useState } from "react";
import Navbar from "../components/Navbar";
import SelfieUpload from "../components/SelfieUpload";
import MatchedPhotos from "../components/MatchedPhotos";

function EventPage() {
  const { eventId } = useParams();
  const [matchedPhotos, setMatchedPhotos] = useState([]);

  return (
    <>
      <Navbar />

      <div className="max-w-6xl mx-auto p-6">
        <h1 className="text-2xl font-bold mb-6">
          Find Your Photos
        </h1>

        <SelfieUpload
          eventId={eventId}
          onResult={setMatchedPhotos}
        />

        <MatchedPhotos
          photos={matchedPhotos}
          eventId={eventId}
        />
      </div>
    </>
  );
}

export default EventPage;
