import { useNavigate } from "react-router-dom";

function EventCard({ event }) {
  const navigate = useNavigate();

  return (
    <div
      onClick={() => navigate(`/event/${event.id}`)}
      className="bg-white p-5 rounded-xl shadow cursor-pointer hover:shadow-md"
    >
      <h3 className="text-lg font-semibold">
        {event.name}
      </h3>

      <p className="text-sm text-gray-500 mt-1">
        {event.date}
      </p>

      <p className="mt-3 text-blue-600 font-medium">
        Find My Photos →
      </p>
    </div>
  );
}

export default EventCard;
